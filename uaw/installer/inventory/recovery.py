"""Non-destructive reconciliation for interrupted inventory transactions."""
from __future__ import annotations

import os
import re
import stat
from pathlib import Path, PurePosixPath

from ..destination_validator import _check_existing_components
from ..filesystem import hash_file, safe_relative
from .verification import verify_installation


def _verify_install_payload(payload):
    results = []
    for value in payload.get("installations", []):
        row = value.get("installation") or {}; destination = Path(row.get("destination_path", ""))
        expected = value.get("files") or []
        if not destination.is_absolute() or not expected: return False, f"invalid destination or empty ownership data for {row.get('component_id')}"
        try:
            if any(part == ".." for part in destination.parts): return False, f"unsafe pending destination: {destination}"
            _check_existing_components(destination)
            if not destination.is_dir(): return False, f"installation destination is missing: {destination}"
            seen = set()
            for item in expected:
                relative = safe_relative(item.get("relative_path", "")).as_posix()
                absolute = Path(item.get("absolute_path", ""))
                expected_absolute = destination.joinpath(*PurePosixPath(relative).parts)
                if not absolute.is_absolute() or os.path.normcase(os.path.abspath(absolute)) != os.path.normcase(os.path.abspath(expected_absolute)):
                    return False, f"pending absolute path does not match its destination: {relative}"
                if not isinstance(item.get("file_size"), int) or item["file_size"] < 0 or not isinstance(item.get("sha256"), str) or not re.fullmatch(r"[0-9a-fA-F]{64}", item["sha256"]):
                    return False, f"pending file ownership data is malformed: {relative}"
                target = destination.joinpath(*PurePosixPath(relative).parts)
                _check_existing_components(target)
                if not target.is_file() or target.is_symlink(): return False, f"installed file is missing or unsafe: {relative}"
                size, digest = hash_file(target)
                if size != item.get("file_size") or digest != item.get("sha256"): return False, f"installed file differs from pending manifest: {relative}"
                seen.add(relative)
            actual = set()
            for directory, dirs, names in os.walk(destination, followlinks=False):
                base = Path(directory)
                for name in dirs:
                    path = base / name
                    if path.is_symlink() or bool(getattr(path, "is_junction", lambda: False)()): return False, f"unsafe link in pending destination: {path}"
                for name in names: actual.add((base / name).relative_to(destination).as_posix())
            if actual != seen: return False, f"pending destination contains unexpected or missing files: {destination}"
        except Exception as exc: return False, f"cannot verify pending installation: {exc}"
        results.append(row.get("installation_id"))
    return bool(results), None if results else "pending installation journal has no installation entries"


class RecoveryManager:
    def __init__(self, repository):
        self.repository = repository

    def reconcile(self):
        results = []
        seen_journals = set()
        for tx in self.repository.pending_transactions():
            transaction_id = tx["transaction_id"]
            path = self.repository._journal_path(transaction_id)
            seen_journals.add(path.resolve(strict=False))
            if not path.exists():
                self.repository.set_recovery_status(transaction_id, "REQUIRED", error="durable transaction journal is missing")
                results.append({"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": "durable transaction journal is missing"})
                continue
            try: payload = self.repository.read_journal(path)
            except Exception as exc:
                self.repository.set_recovery_status(transaction_id, "REQUIRED", error=str(exc))
                results.append({"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": str(exc)})
                continue
            if payload.get("transaction_id") != transaction_id or payload.get("transaction_type") != tx["transaction_type"]:
                self.repository.set_recovery_status(transaction_id, "REQUIRED", error="journal and database transaction identity disagree")
                results.append({"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": "journal and database transaction identity disagree"})
                continue
            if tx["transaction_type"] == "install":
                valid, reason = _verify_install_payload(payload)
                if valid:
                    try:
                        self.repository.complete_install(transaction_id, payload.get("installations", []))
                        results.append({"transaction_id": transaction_id, "status": "RECONCILED_INSTALLED", "installation_count": len(payload.get("installations", []))})
                    except Exception as exc:
                        self.repository.set_recovery_status(transaction_id, "REQUIRED", error=str(exc))
                        results.append({"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": str(exc)})
                else:
                    self.repository.finish_failed(transaction_id, reason, recovery_status="REQUIRED")
                    results.append({"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": reason})
            else:
                results.append(self._reconcile_uninstall(transaction_id, payload))
        pending_ids = {tx["transaction_id"] for tx in self.repository.pending_transactions()}
        for path in self.repository.journal_files():
            try:
                payload = self.repository.read_journal(path); transaction_id = payload.get("transaction_id")
            except Exception as exc:
                results.append({"journal": str(path), "status": "INVALID_JOURNAL", "reason": str(exc)}); continue
            if transaction_id not in pending_ids and path.resolve(strict=False) not in seen_journals:
                existing = self.repository.transaction(transaction_id) if isinstance(transaction_id, str) else None
                if existing and existing["transaction_status"] == "COMPLETED":
                    try: path.unlink()
                    except OSError: results.append({"journal": str(path), "transaction_id": transaction_id, "status": "COMPLETED_JOURNAL_CLEANUP_PENDING"})
                else:
                    results.append({"journal": str(path), "transaction_id": transaction_id, "status": "JOURNAL_WITHOUT_PENDING_DATABASE_RECORD", "reason": "preserved for manual reconciliation"})
        return results

    def _reconcile_uninstall(self, transaction_id, payload):
        installation_id = payload.get("installation_id")
        installation = self.repository.get_installation(installation_id)
        if not installation:
            self.repository.set_recovery_status(transaction_id, "REQUIRED", error="installation ownership record is missing")
            return {"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": "installation ownership record is missing"}
        ownership_check = verify_installation(self.repository, installation_id, persist=False)
        if ownership_check.get("status") in {"CONFLICTED", "UNVERIFIABLE"}:
            self.repository.set_recovery_status(transaction_id, "REQUIRED", error="uninstall ownership validation failed")
            return {"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": "uninstall ownership validation failed"}
        destination = Path(installation["destination_path"])
        known = {item["file_id"]: item for item in installation.get("files", [])}
        statuses = {}
        issues = []
        for item in payload.get("files", []):
            file_id = item.get("file_id"); source = Path(item.get("absolute_path", "")); quarantine = destination.parent / ".uaw-uninstalling" / transaction_id.split(":", 1)[1] / Path(*PurePosixPath(item.get("relative_path", "")).parts)
            stored = known.get(file_id)
            if not stored or stored.get("relative_path") != item.get("relative_path") or os.path.normcase(os.path.abspath(source)) != os.path.normcase(os.path.abspath(stored.get("absolute_path", ""))) or item.get("sha256") != stored.get("sha256") or item.get("file_size") != stored.get("file_size"):
                issues.append(f"ownership record disagrees with journal for file {file_id}")
                statuses[file_id] = "UNVERIFIABLE"
                continue
            expected_size, expected_hash = item.get("file_size"), item.get("sha256")
            try:
                if item.get("state") == "REMOVE_INTENT" and quarantine.exists():
                    _check_existing_components(quarantine)
                    size, digest = hash_file(quarantine)
                    if size == expected_size and digest == expected_hash:
                        quarantine.unlink(); statuses[file_id] = "REMOVED"; continue
                    if not source.exists(): os.replace(quarantine, source)
                    statuses[file_id] = "UNVERIFIABLE"; issues.append(f"quarantine changed for {item.get('relative_path')}"); continue
                _check_existing_components(source)
                if not source.exists():
                    statuses[file_id] = "REMOVED" if item.get("state") in {"REMOVE_INTENT", "REMOVED"} else "MISSING"
                else:
                    size, digest = hash_file(source)
                    statuses[file_id] = "HEALTHY" if size == expected_size and digest == expected_hash else "MODIFIED"
            except Exception as exc:
                statuses[file_id] = "UNVERIFIABLE"; issues.append(str(exc))
        remaining = any(value not in {"REMOVED", "MISSING"} for value in statuses.values())
        state = "PARTIAL_UNINSTALL" if remaining else "UNINSTALLED"
        try:
            self.repository.complete_uninstall(transaction_id, installation_id, statuses, state, error="; ".join(issues) if issues else None, recovery_status="RECONCILED" if not issues else "REQUIRED")
            return {"transaction_id": transaction_id, "status": "RECOVERED_PARTIAL" if issues else "RECONCILED_UNINSTALLED", "file_statuses": statuses, "issues": issues}
        except Exception as exc:
            self.repository.set_recovery_status(transaction_id, "REQUIRED", error=str(exc))
            return {"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": str(exc)}


def find_orphans(repository):
    pending = repository.pending_transactions()
    journals = []
    pending_ids = {row["transaction_id"] for row in pending}
    for path in repository.journal_files():
        try: payload = repository.read_journal(path); txid = payload.get("transaction_id")
        except Exception as exc: journals.append({"path": str(path), "status": "INVALID_JOURNAL", "reason": str(exc)}); continue
        if txid not in pending_ids: journals.append({"path": str(path), "transaction_id": txid, "status": "JOURNAL_WITHOUT_DATABASE_RECORD"})
    missing_destinations = []
    for row in repository.list_installations():
        if row["installation_status"] == "UNINSTALLED": continue
        check = verify_installation(repository, row["installation_id"], persist=False)
        if check["status"] in {"MISSING", "PARTIAL", "UNVERIFIABLE", "CONFLICTED"}:
            missing_destinations.append({"installation_id": row["installation_id"], "component_id": row["component_id"], "status": check["status"], "destination": row["destination_path"], "warnings": check.get("warnings", [])})
    return {"pending_transactions": [{"transaction_id": row["transaction_id"], "transaction_type": row["transaction_type"], "status": row["transaction_status"], "recovery_status": row["recovery_status"]} for row in pending], "journals_without_pending_database_rows": journals, "tracked_installations_with_issues": missing_destinations, "automatic_cleanup": False, "limitations": ["Unrecorded filesystem trees without a surviving pending journal or inventory ownership record cannot be safely identified automatically."]}
