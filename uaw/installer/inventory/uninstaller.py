"""Conservative two-stage uninstall of verified UAW-owned files."""
from __future__ import annotations

import os
import stat
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from uuid import uuid4

from ..destination_validator import _check_existing_components
from ..exceptions import DestinationValidationError, InstallationConflict
from ..filesystem import hash_file, safe_relative
from .verification import verify_installation


def _remove_empty_owned_dirs(destination, relative_paths, destination_created):
    candidates = set()
    for relative in relative_paths:
        parent = PurePosixPath(relative).parent
        while parent.parts:
            candidates.add(destination.joinpath(*parent.parts))
            parent = parent.parent
    if destination_created: candidates.add(destination)
    for directory in sorted(candidates, key=lambda path: len(path.parts), reverse=True):
        try:
            _check_existing_components(directory)
            if directory.is_dir() and not any(directory.iterdir()): directory.rmdir()
        except (OSError, RuntimeError, ValueError, DestinationValidationError):
            continue


class Uninstaller:
    def __init__(self, repository):
        self.repository = repository

    def preview(self, installation_id):
        result = verify_installation(self.repository, installation_id)
        installation = self.repository.get_installation(installation_id)
        if installation is None:
            return {**result, "eligible": False, "security_warnings": ["No ownership record was found; no files can be removed."]}
        if installation["installation_status"] == "UNINSTALLED":
            return {**result, "eligible": False, "security_warnings": ["This installation is already recorded as uninstalled."]}
        owner_conflicts = [item for item in result.get("files", []) if item.get("status") == "CONFLICTED"]
        inconsistent = result.get("status") in {"CONFLICTED", "UNVERIFIABLE"}
        eligible = bool(result.get("eligible_for_removal")) and not inconsistent and not owner_conflicts
        preserve = sum(item.get("status") in {"MODIFIED", "MISSING", "UNVERIFIABLE", "CONFLICTED"} for item in result.get("files", [])) + len(result.get("untracked_files", []))
        result.update({"installation": installation, "eligible": eligible, "preserved_count": preserve, "security_warnings": list(result.get("warnings", [])) + (["Modified, missing, shared, or untracked content will be preserved."] if preserve else [])})
        return result

    def uninstall(self, installation_id, *, confirm=False):
        preview = self.preview(installation_id)
        if not confirm:
            return {**preview, "dry_run": True, "removed": [], "transaction_id": None}
        # Rebuild the full ownership decision immediately before any destructive action.
        fresh = self.preview(installation_id)
        installation = fresh.get("installation")
        if installation is None: raise KeyError(installation_id)
        if installation["installation_status"] == "UNINSTALLED":
            return {**fresh, "dry_run": False, "removed": [], "transaction_id": None, "idempotent": True}
        if not fresh.get("eligible"): raise InstallationConflict("uninstall refused: ownership or destination could not be established")
        eligible = list(fresh["eligible_for_removal"])
        if not eligible: raise InstallationConflict("uninstall refused: no intact, uniquely owned files are eligible for removal")
        transaction_id = "uaw-uninstall:" + uuid4().hex
        payload = {"transaction_id": transaction_id, "transaction_type": "uninstall", "installation_id": installation_id, "destination_path": installation["destination_path"], "files": [{**item, "state": "PLANNED"} for item in eligible], "status": "PENDING"}
        self.repository.begin_uninstall(transaction_id, installation_id, payload)
        removed, errors, statuses = [], [], {}
        recovery_pending = False
        quarantine_root = Path(installation["destination_path"]).parent / ".uaw-uninstalling" / transaction_id.split(":", 1)[1]
        try:
            current = quarantine_root.parent.parent
            for part in (".uaw-uninstalling", quarantine_root.name):
                current = current / part
                try: current.mkdir()
                except FileExistsError: pass
                _check_existing_components(current)
            for item in eligible:
                file_id = item["file_id"]; source = Path(item["absolute_path"]); relative = item["relative_path"]
                quarantine = quarantine_root.joinpath(*PurePosixPath(relative).parts)
                payload_item = next(value for value in payload["files"] if value["file_id"] == file_id)
                payload_item["state"] = "REMOVE_INTENT"
                self.repository.update_journal(transaction_id, payload)
                try:
                    _check_existing_components(source)
                    if not source.is_file() or source.is_symlink(): raise InstallationConflict("file changed type before removal")
                    size, digest = hash_file(source)
                    if size != item["file_size"] or digest != item["sha256"]: raise InstallationConflict("file changed after uninstall preflight")
                    if self.repository.shared_file_owners(installation_id, str(source)): raise InstallationConflict("file is shared by another active installation")
                    destination = Path(installation["destination_path"])
                    current = quarantine_root
                    for part in quarantine.relative_to(quarantine_root).parts[:-1]:
                        current = current / part
                        try: current.mkdir()
                        except FileExistsError: pass
                        _check_existing_components(current)
                    if quarantine.exists(): raise InstallationConflict("uninstall quarantine path already exists")
                    os.replace(source, quarantine)
                    q_size, q_digest = hash_file(quarantine)
                    if q_size != item["file_size"] or q_digest != item["sha256"]:
                        if source.exists(): raise InstallationConflict(f"original path was recreated; quarantine content preserved at {quarantine}")
                        os.replace(quarantine, source)
                        raise InstallationConflict("file changed during quarantine and was restored")
                    q_size, q_digest = hash_file(quarantine)
                    if q_size != item["file_size"] or q_digest != item["sha256"]:
                        raise InstallationConflict("quarantined file changed before unlink and was preserved")
                    quarantine.unlink()
                    statuses[file_id] = "REMOVED"
                    removed.append(relative)
                    payload_item["state"] = "REMOVED"
                    self.repository.update_journal(transaction_id, payload)
                except Exception as exc:
                    if quarantine.exists():
                        statuses[file_id] = "UNVERIFIABLE"
                        payload_item["state"] = "REMOVE_INTENT"
                        recovery_pending = True
                    else:
                        statuses[file_id] = "UNVERIFIABLE" if source.is_symlink() else "MODIFIED" if source.exists() else "MISSING"
                        payload_item["state"] = statuses[file_id]
                    payload_item["error"] = str(exc)[:500]
                    errors.append({"path": relative, "error": str(exc)})
                    self.repository.update_journal(transaction_id, payload)
            if recovery_pending:
                raise InstallationConflict("a quarantined file requires transaction recovery; ownership journal retained")
            # Installation directory ownership is not yet recorded per directory.
            # Keep all destination directories; only remove the transaction's own quarantine tree.
            _remove_empty_owned_dirs(quarantine_root, [item["relative_path"] for item in eligible], True)
            preserved_states = {item["status"] for item in fresh.get("files", [])} - {"HEALTHY", "MISSING", "REMOVED"}
            remaining = bool(preserved_states)
            installation_status = "PARTIAL_UNINSTALL" if remaining else "UNINSTALLED"
            payload["status"] = installation_status
            self.repository.complete_uninstall(transaction_id, installation_id, statuses, installation_status, error=json.dumps(errors, ensure_ascii=False) if errors else None)
        except Exception as exc:
            payload["status"] = "RECOVERY_REQUIRED"; payload["error"] = str(exc)[:1000]
            try: self.repository.update_journal(transaction_id, payload)
            except Exception: pass
            raise
        final = self.preview(installation_id)
        final_files = []
        removed_set = set(removed)
        for item in fresh.get("files", []):
            copy = dict(item)
            if copy.get("relative_path") in removed_set: copy["status"] = "REMOVED"
            final_files.append(copy)
        return {**final, "files": final_files, "counts": {**fresh.get("counts", {}), "removed": len(removed), "preserved": fresh.get("preserved_count", 0)}, "preserved_count": fresh.get("preserved_count", 0), "dry_run": False, "removed": removed, "removal_errors": errors, "transaction_id": transaction_id, "eligible": not errors, "security_warnings": fresh.get("security_warnings", [])}
