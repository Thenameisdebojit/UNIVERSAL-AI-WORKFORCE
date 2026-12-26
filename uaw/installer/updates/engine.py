"""Explicitly authorized staged update execution with verified automatic rollback."""
from __future__ import annotations

import json
import os
import shutil
import stat
from pathlib import Path, PurePosixPath
from uuid import uuid4

from uaw.installer.destination_validator import _check_existing_components, validate_destination, is_reparse_point
from uaw.installer.compatibility_checker import AI_ALIASES
from uaw.installer.exceptions import InstallationConflict
from uaw.installer.filesystem import copy_verified, safe_source_path, verify_tree, hash_file
from uaw.installer.integrity_verifier import source_tree
from uaw.installer.models import InstallLimits
from uaw.security.assessment import assess_component
from uaw.security.provenance import safe_source_url

from ..inventory.verification import verify_installation
from .backup import BackupManager
from .models import manifest_hash
from .planner import build_update_plan


def _mkdir(path):
    path = Path(os.path.abspath(path)); current = Path(path.anchor)
    for part in path.parts[1:]:
        current /= part
        try: current.mkdir()
        except FileExistsError: pass
        _check_existing_components(current)
        if not current.is_dir(): raise InstallationConflict(f"update path is not a directory: {current}")


def _verify_promoted_tree(destination, expected):
    root = Path(destination); _check_existing_components(root)
    actual = set()
    for directory, dirs, names in os.walk(root, topdown=True, followlinks=False):
        base = Path(directory)
        for name in list(dirs):
            path = base / name
            if is_reparse_point(path): raise InstallationConflict(f"promoted tree contains a link: {path}")
        for name in names:
            path = base / name
            if is_reparse_point(path) or not stat.S_ISREG(path.lstat().st_mode): raise InstallationConflict(f"promoted tree contains an unsafe file: {path}")
            actual.add(path.relative_to(root).as_posix())
    wanted = {item["path"] for item in expected}
    if actual != wanted: raise InstallationConflict("promoted file set differs from the target registry manifest")
    for item in expected:
        path = root.joinpath(*PurePosixPath(item["path"]).parts)
        size, digest = hash_file(path)
        if size != item["size"] or digest != item["sha256"]: raise InstallationConflict(f"promoted file failed verification: {item['path']}")


class UpdateEngine:
    def __init__(self, repository, records, repository_root, *, limits=None):
        self.repository = repository; self.records = list(records); self.root = Path(repository_root).resolve(strict=True)
        self.limits = limits or InstallLimits()
        self.backups = BackupManager(repository)

    def plan(self, installation_id, *, include_optional=False, planned_targets=None):
        return build_update_plan(self.repository, self.records, self.root, installation_id, include_optional=include_optional, planned_targets=planned_targets)

    def update(self, installation_id, *, confirm=False, include_optional=False, coordinated_id=None):
        plan = self.plan(installation_id, include_optional=include_optional)
        if not confirm: return {"dry_run": True, "plan": plan, "updated": False}
        plan = self.plan(installation_id, include_optional=include_optional)
        if not plan.get("eligible"): raise InstallationConflict("update is blocked: " + "; ".join(plan.get("blockers", [])))
        installation = self.repository.get_installation(installation_id)
        ownership = verify_installation(self.repository, installation_id, persist=False)
        if ownership.get("status") != "HEALTHY" or ownership.get("untracked_files"):
            raise InstallationConflict("current installation changed after planning; update refused")
        candidate = next((row for row in self.records if row.get("id") == plan["target_component_id"]), None)
        if candidate is None: raise InstallationConflict("target registry candidate disappeared")
        source_root, source_files, integrity = source_tree(self.root, candidate)
        if not integrity.get("valid"): raise InstallationConflict("target registry integrity failed immediately before update")
        target = installation.get("target_platform")
        target_os = target if target in {"windows", "linux", "macos"} else None
        target_ai = AI_ALIASES.get(target.casefold()) if isinstance(target, str) else None
        assessment = assess_component(candidate, self.root, target_os=target_os, target_ai_platform=target_ai)
        if not assessment["security"]["decisions"]["inert_file_installation"]["allowed"]: raise InstallationConflict("Phase 3.3 security policy blocks the update candidate")
        if assessment["compatibility"].get("operating_system", {}).get("state") == "BLOCKED" or (assessment["compatibility"].get("selected_ai_platform") or {}).get("state") == "BLOCKED": raise InstallationConflict("target candidate is incompatible with the recorded platform")
        new_by_path = {item["path"]: item for item in source_files}
        old_by_path = {item["relative_path"]: item for item in installation["files"]}
        lifecycle_id = "uaw-update:" + uuid4().hex
        stage = Path(installation["destination_path"]).parent / ".uaw-update-staging" / lifecycle_id.split(":", 1)[1]
        payload = {"lifecycle_id": lifecycle_id, "transaction_id": lifecycle_id, "coordinated_transaction": coordinated_id, "installation_id": installation_id, "type": "update", "status": "PREPARED", "backup_id": None, "stage": str(stage), "old_installation": {key: value for key, value in installation.items() if key != "files"}, "old_files": installation["files"], "new_component_id": candidate["id"], "new_files": source_files, "progress": []}
        self.repository.begin_lifecycle(lifecycle_id, installation_id, "update", payload, old_component_id=installation["component_id"], new_component_id=candidate["id"], old_version=installation.get("installed_version"), new_version=candidate.get("version"))
        backup = None
        try:
            backup = self.backups.create(lifecycle_id, installation)
            checked = self.backups.verify(backup)
            if not checked["valid"]: raise InstallationConflict("verified backup could not be independently reopened: " + checked["reason"])
            payload["backup_id"] = backup["backup_id"]
            self.repository.update_lifecycle(lifecycle_id, status="BACKUP_CREATED", payload=payload)
            _mkdir(stage.parent)
            stage.mkdir()
            staged_expected = []
            for item in source_files:
                source = safe_source_path(source_root, item["path"])
                destination = stage.joinpath(*PurePosixPath(item["path"]).parts)
                copy_verified(source, destination, item, limits=self.limits)
                staged_expected.append(item)
            verify_tree(stage, staged_expected)
            payload["status"] = "STAGED"
            self.repository.update_lifecycle(lifecycle_id, status="STAGED", payload=payload)
            validate_destination(Path(installation["destination_path"]).parent, Path(installation["destination_path"]))
            for relative in sorted(set(old_by_path) | set(new_by_path)):
                old, new = old_by_path.get(relative), new_by_path.get(relative)
                target = Path(installation["destination_path"]).joinpath(*PurePosixPath(relative).parts)
                _check_existing_components(target)
                if old:
                    if not target.is_file() or target.is_symlink(): raise InstallationConflict(f"owned file changed before promotion: {relative}")
                    size, digest = hash_file(target)
                    if size != old["file_size"] or digest != old["sha256"]: raise InstallationConflict(f"owned file changed before promotion: {relative}")
                elif target.exists(): raise InstallationConflict(f"new update path is occupied by untracked content: {relative}")
                if old and new and old["sha256"] == new["sha256"] and old["file_size"] == new["size"]: continue
                payload["status"] = "PROMOTING"; payload["current_path"] = relative
                self.repository.update_lifecycle(lifecycle_id, status="PROMOTING", payload=payload)
                if old and (new is None or old["sha256"] != new["sha256"] or old["file_size"] != new["size"]): target.unlink()
                if new:
                    _mkdir(target.parent)
                    staged = stage.joinpath(*PurePosixPath(relative).parts)
                    if staged.exists(): os.replace(staged, target)
                    else: raise InstallationConflict(f"verified staged file is missing: {relative}")
                payload["progress"].append(relative)
                self.repository.update_lifecycle(lifecycle_id, status="PROMOTING", payload=payload)
            _verify_promoted_tree(installation["destination_path"], source_files)
            final_files = []
            for item in source_files:
                target = Path(installation["destination_path"]).joinpath(*PurePosixPath(item["path"]).parts)
                size, digest = hash_file(target)
                if size != item["size"] or digest != item["sha256"]: raise InstallationConflict(f"promoted file failed verification: {item['path']}")
                final_files.append({"relative_path": item["path"], "absolute_path": str(target), "file_size": size, "sha256": digest})
            provenance = candidate.get("provenance") or {}
            updated_row = {**installation, "component_id": candidate["id"], "logical_component_id": candidate.get("logical_id"), "component_name": candidate.get("name") or candidate["id"], "component_category": candidate.get("category"), "installed_version": candidate.get("version"), "source_reference": safe_source_url(provenance.get("source_repository")), "provenance_json": {"verification_status": provenance.get("verification_status"), "original_author": provenance.get("original_author"), "source_commit": provenance.get("source_commit")}, "transaction_id": lifecycle_id}
            updated_row["manifest_hash"] = manifest_hash(updated_row, final_files)
            self.repository.commit_lifecycle_installation(lifecycle_id, installation_id, updated_row, final_files)
            try: self.repository._journal_path(lifecycle_id).unlink(missing_ok=True)
            except OSError: pass
            shutil.rmtree(stage, ignore_errors=True)
            return {"dry_run": False, "updated": True, "installation_id": installation_id, "backup_id": backup["backup_id"], "lifecycle_id": lifecycle_id, "old_version": installation.get("installed_version"), "new_version": candidate.get("version"), "files_verified": len(final_files), "plan": plan}
        except Exception as exc:
            rollback = {"attempted": bool(backup), "complete": False, "errors": []}
            if backup:
                try:
                    rollback = self._restore_backup(backup, installation, new_by_path)
                except Exception as rollback_exc: rollback["errors"].append(str(rollback_exc))
            terminal = "ROLLED_BACK" if rollback.get("complete") else "RECOVERY_REQUIRED"
            payload.update({"status": terminal, "failure": str(exc)[:1500], "automatic_rollback": rollback})
            finalized = False
            if terminal == "ROLLED_BACK":
                try:
                    self.repository.commit_lifecycle_installation(lifecycle_id, installation_id, installation, installation["files"], status="ROLLED_BACK")
                    finalized = True
                except Exception: terminal = "RECOVERY_REQUIRED"
                if finalized:
                    try: self.repository._journal_path(lifecycle_id).unlink(missing_ok=True)
                    except OSError: pass
            if not finalized:
                payload["status"] = terminal
                try: self.repository.update_lifecycle(lifecycle_id, status=terminal, payload=payload, error=str(exc), recovery_status="REQUIRED" if terminal == "RECOVERY_REQUIRED" else "NOT_REQUIRED")
                except Exception: pass
                if terminal == "RECOVERY_REQUIRED":
                    try: self.repository.update_installation_status(installation_id, "RECOVERY_REQUIRED")
                    except Exception: pass
            raise InstallationConflict(f"update failed; {terminal.lower()}; {exc}; rollback={json.dumps(rollback, ensure_ascii=False)}") from exc

    def _restore_backup(self, backup, previous_row, new_files):
        checked = self.backups.verify(backup)
        if not checked["valid"]: return {"attempted": True, "complete": False, "errors": ["backup verification failed: " + checked["reason"]]}
        destination = Path(previous_row["destination_path"])
        old_files = {item["relative_path"]: item for item in backup["files"]}
        current_allowed = {item["path"]: item for item in new_files.values()}
        errors = []
        for relative in sorted(set(old_files) | set(current_allowed)):
            target = destination.joinpath(*PurePosixPath(relative).parts)
            try:
                _check_existing_components(target)
                if target.exists():
                    info = target.lstat()
                    if target.is_symlink() or not stat.S_ISREG(info.st_mode): raise InstallationConflict(f"rollback target is unsafe: {relative}")
                    size, digest = hash_file(target)
                    possible = []
                    if relative in old_files: possible.append((old_files[relative]["file_size"], old_files[relative]["sha256"]))
                    if relative in current_allowed: possible.append((current_allowed[relative]["size"], current_allowed[relative]["sha256"]))
                    if (size, digest) not in possible: raise InstallationConflict(f"rollback found changed content and preserved it: {relative}")
                    target.unlink()
                old = old_files.get(relative)
                if old:
                    backup_path = Path(old["backup_path"])
                    _check_existing_components(backup_path)
                    _mkdir(target.parent)
                    temporary = target.with_name(target.name + ".uaw-restore-" + uuid4().hex)
                    self.backups.restore_file(backup, old, temporary, verified=checked)
                    os.replace(temporary, target)
            except Exception as exc: errors.append(f"{relative}: {exc}")
        complete = not errors
        if complete:
            actual = set()
            for directory, dirs, names in os.walk(destination, topdown=True, followlinks=False):
                base = Path(directory)
                for name in list(dirs):
                    path = base / name
                    if is_reparse_point(path): errors.append(f"unsafe directory link: {path}")
                for name in names: actual.add((base / name).relative_to(destination).as_posix())
            if actual != set(old_files): errors.append("restored tree has untracked or missing files"); complete = False
        return {"attempted": True, "complete": complete, "files_restored": len(old_files) if complete else 0, "errors": errors}

