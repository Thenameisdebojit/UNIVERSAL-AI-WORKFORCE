"""Authorized, transactional installation of inert component files."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from registry.integrity import IntegrityError

from uaw.security.assessment import assess_component

from .compatibility_checker import AI_ALIASES
from .conflict_detector import check_conflict
from .destination_validator import validate_destination
from .exceptions import AuthorizationRequired, InstallationBlocked, InstallationConflict, PlanValidationError, TrackingError, TransactionError
from .filesystem import safe_source_path, verify_tree
from .install_manifest import build_install_manifest
from .integrity_verifier import source_tree
from .models import InstallLimits, Transaction
from .planner import create_plan
from uaw.security.scanner import SecurityScanner
from .transaction import FileTransaction
from .inventory.tracking import build_pending_install
from .inventory.repository import InstallationRepository


def _valid_plan_id(plan):
    candidate = dict(plan); supplied = candidate.pop("plan_id", None)
    canonical = json.dumps(candidate, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    expected = "uaw-plan:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return supplied == expected


def _raw_scope_base(root, row, scope, override=None):
    if override is not None: base = Path(override).expanduser()
    elif scope == "user": base = Path.home() / ".uaw" / "components"
    elif scope == "project": base = root / ".uaw" / "components"
    elif scope == "workspace": base = root / ".uaw" / "workspace-components"
    elif scope == "runtime": base = root / ".uaw" / "runtimes" / str(row.get("type", "components"))
    else: raise InstallationBlocked(f"unsupported destination scope: {scope}")
    if not base.is_absolute(): base = Path.cwd() / base
    return base


class InstallationEngine:
    def __init__(self, repository_root, records, *, registry_version=None, limits=None, inventory=None):
        self.root = Path(repository_root).resolve(strict=True)
        self.records = list(records)
        self.by_id = {row.get("id"): row for row in self.records if isinstance(row, dict)}
        self.registry_version = registry_version
        self.limits = limits or InstallLimits()
        self.inventory = inventory

    def install(self, component_id, *, scope="user", destination=None, target_platform=None, conflict_policy="fail_if_exists", dry_run=True, authorized=False, supplied_plan=None, progress=None, category=None, version_constraint=None, include_optional=False, selected_id=None):
        if not dry_run and not authorized: raise AuthorizationRequired("real installation requires explicit --confirm authorization")
        target_os = target_platform if target_platform in {"windows", "linux", "macos"} else None
        target_ai = AI_ALIASES.get(target_platform.casefold()) if isinstance(target_platform, str) else None
        if target_platform and not target_os and not target_ai: raise InstallationBlocked(f"unsupported platform target: {target_platform}")
        transaction = Transaction()
        transaction.transition("VALIDATING")
        try:
            fresh_plan = create_plan(self.records, component_id, self.root, registry_version=self.registry_version, target_platform=target_os, destination=destination, scope=scope, category=category, version_constraint=version_constraint, include_optional=include_optional, selected_id=selected_id)
        except Exception as exc:
            transaction.transition("BLOCKED")
            raise InstallationBlocked(f"installation plan validation failed: {exc}", transaction=transaction) from exc
        if supplied_plan is not None:
            if not isinstance(supplied_plan, dict) or not _valid_plan_id(supplied_plan) or supplied_plan.get("plan_id") != fresh_plan.get("plan_id"):
                transaction.transition("BLOCKED")
                raise PlanValidationError("supplied installation plan is altered, invalid, or stale; a plan does not authorize installation", transaction=transaction)
        if fresh_plan.get("resolution", {}).get("status") != "resolved":
            transaction.transition("BLOCKED")
            raise InstallationBlocked("component resolution did not produce one physical component", transaction=transaction)
        component_rows = {item.get("id"): self.by_id[item.get("id")] for item in fresh_plan.get("components", []) if item.get("id") in self.by_id}
        if not component_rows: transaction.transition("BLOCKED"); raise InstallationBlocked("installation plan contains no validated components", transaction=transaction)
        hard_conflicts = [item for item in fresh_plan.get("conflicts", []) if item.get("category") != "destination_exists"]
        if hard_conflicts:
            transaction.transition("BLOCKED")
            raise InstallationBlocked("installation plan has unresolved conflicts: " + "; ".join(item.get("explanation", item.get("category", "conflict")) for item in hard_conflicts), transaction=transaction)
        assessments, source_data, destinations, actions = {}, {}, {}, {}
        total_files = 0; total_size = 0
        scanner = SecurityScanner(self.root)
        destination_rows = {item.get("component_id"): item for item in fresh_plan.get("destinations", [])}
        try:
            for ident, row in component_rows.items():
                assessment = assess_component(row, self.root, scanner=scanner, target_os=target_os, target_ai_platform=target_ai)
                assessments[ident] = assessment
                security = assessment["security"]
                if not security.get("eligibility", {}).get("inert_file_installation", {}).get("allowed"):
                    raise InstallationBlocked(f"security policy denies inert installation for {ident}")
                if assessment["integrity"].get("valid") is not True:
                    raise InstallationBlocked(f"integrity verification failed for {ident}")
                if target_ai and assessment["compatibility"].get("selected_ai_platform", {}).get("state") == "BLOCKED":
                    raise InstallationBlocked(f"component is explicitly incompatible with {target_ai}: {ident}")
                if ident not in destination_rows: raise PlanValidationError(f"plan has no destination for {ident}")
                planned = destination_rows[ident]
                raw_base = _raw_scope_base(self.root, row, scope, destination if ident == fresh_plan.get("component") else None)
                validate_destination(raw_base, raw_base)
                checked = validate_destination(planned.get("base"), planned.get("path"))
                destinations[ident] = {**planned, **checked}
                try: action = check_conflict(checked["path"], conflict_policy)
                except InstallationConflict:
                    if dry_run: action = "CONFLICT"
                    else: raise
                actions[ident] = action
                if action == "REPLACE" and not dry_run and not authorized: raise AuthorizationRequired("replacement requires explicit --confirm authorization")
                component_root, files, integrity = source_tree(self.root, row)
                total_files += len(files); total_size += sum(item["size"] for item in files)
                if len(files) > self.limits.max_files: raise InstallationBlocked(f"component {ident} exceeds the file-count limit")
                if any(item["size"] > self.limits.max_file_bytes for item in files): raise InstallationBlocked(f"component {ident} contains a file above the per-file size limit")
                source_paths = {item["path"]: safe_source_path(component_root, item["path"]) for item in files}
                source_data[ident] = {"root": component_root, "files": files, "source_paths": source_paths, "integrity": integrity}
            if total_files > self.limits.max_files or total_size > self.limits.max_total_bytes:
                raise InstallationBlocked("installation exceeds the configured aggregate file or size limit")
        except Exception as exc:
            if transaction.state == "VALIDATING": transaction.transition("BLOCKED")
            if isinstance(exc, InstallationBlocked):
                exc.transaction = transaction
                raise
            if isinstance(exc, (IntegrityError, OSError, ValueError, InstallationConflict, AuthorizationRequired, PlanValidationError)):
                raise InstallationBlocked(f"pre-install validation failed: {exc}", transaction=transaction) from exc
            raise
        if dry_run:
            transaction.transition("DRY_RUN")
            return build_install_manifest(transaction=transaction, plan=fresh_plan, records=self.records, source_data=source_data, destinations=destinations, assessments=assessments, conflict_policy=conflict_policy, verification={"passed": False, "files_verified": 0, "dry_run": True, "conflicts": {ident: action for ident, action in actions.items() if action != "INSTALL"}}, installed_files={ident: [{"path": x["path"], "size": x["size"], "source_sha256": x["sha256"]} for x in data["files"]] for ident, data in source_data.items()}, actions=actions, target_platform=target_platform)
        if all(action == "SKIP" for action in actions.values()):
            transaction.transition("SKIPPED")
            return build_install_manifest(transaction=transaction, plan=fresh_plan, records=self.records, source_data=source_data, destinations=destinations, assessments=assessments, conflict_policy=conflict_policy, verification={"passed": True, "files_verified": 0, "skipped": True}, actions=actions, target_platform=target_platform)
        inventory = self.inventory
        pending_install = build_pending_install(transaction.id, plan=fresh_plan, records=self.records, source_data=source_data, destinations=destinations, actions=actions, target_platform=target_platform)
        if inventory is None:
            try:
                inventory = InstallationRepository.default()
            except Exception as exc:
                transaction.transition("FAILED")
                raise TrackingError(f"cannot initialize persistent installation tracking; no files were written: {exc}", transaction=transaction) from exc
        try:
            inventory.begin_install(transaction.id, pending_install)
        except Exception as exc:
            transaction.transition("FAILED")
            raise TrackingError(f"cannot create durable pending installation record; no files were written: {exc}", transaction=transaction) from exc
        file_tx = FileTransaction(transaction, self.limits)
        try:
            transaction.transition("PREPARING")
            transaction.transition("COPYING")
            stages = file_tx.prepare(destinations, source_data, actions, progress=progress)
            transaction.transition("VERIFYING")
            installed_files = {}
            for ident, stage in stages.items(): installed_files[ident] = verify_tree(stage, source_data[ident]["files"])
            transaction.transition("COMMITTING")
            file_tx.commit(destinations, actions, installed_files, source_data)
            inventory.complete_install(transaction.id, pending_install["installations"])
            transaction.transition("INSTALLED")
            return build_install_manifest(transaction=transaction, plan=fresh_plan, records=self.records, source_data=source_data, destinations=destinations, assessments=assessments, conflict_policy=conflict_policy, installed_files=installed_files, verification={"passed": True, "files_verified": sum(len(x) for x in installed_files.values())}, actions=actions, backups=[{"component_id": ident, "path": str(backup)} for ident, backup, _ in file_tx.backups], target_platform=target_platform, installation_ids={item["installation"]["component_id"]: item["installation"]["installation_id"] for item in pending_install["installations"]})
        except Exception as exc:
            try:
                if transaction.state in {"PREPARING", "COPYING", "VERIFYING", "COMMITTING"}:
                    transaction.transition("ROLLING_BACK")
                    rollback_errors = file_tx.rollback(destinations, actions, source_data)
                    transaction.transition("FAILED" if rollback_errors else "ROLLED_BACK")
                else: rollback_errors = []
            except Exception as rollback_exc:
                rollback_errors = [str(rollback_exc)]
                if transaction.state == "ROLLING_BACK": transaction.transition("FAILED")
            tracking_error = None
            try:
                if rollback_errors:
                    pending_install["status"] = "RECOVERY_REQUIRED"
                    pending_install["rollback_errors"] = rollback_errors
                    inventory.update_journal(transaction.id, pending_install)
                    inventory.finish_failed(transaction.id, exc, recovery_status="REQUIRED")
                else:
                    inventory.finish_failed(transaction.id, exc)
            except Exception as tracking_exc:
                tracking_error = str(tracking_exc)
            detail = f"installation failed: {exc}"
            if rollback_errors: detail += "; rollback incomplete: " + "; ".join(rollback_errors)
            if tracking_error: detail += "; persistent transaction reconciliation remains pending: " + tracking_error
            raise TransactionError(detail, transaction=transaction) from exc
