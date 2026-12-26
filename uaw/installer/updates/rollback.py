"""Explicit manual rollback to an independently verified prior backup."""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath
from uuid import uuid4

from uaw.installer.exceptions import InstallationConflict

from ..inventory.verification import verify_installation
from .backup import BackupManager
from .engine import UpdateEngine
from .models import manifest_hash


class RollbackEngine:
    def __init__(self, repository, records, repository_root):
        self.repository = repository; self.records = list(records); self.root = Path(repository_root).resolve(strict=True)
        self.backups = BackupManager(repository)

    def plan(self, installation_id, backup_id=None):
        installation = self.repository.get_installation(installation_id)
        candidates = self.repository.backups(installation_id)
        if backup_id: candidates = [item for item in candidates if item["backup_id"] == backup_id]
        if not installation: return {"installation_id": installation_id, "eligible": False, "reason": "installation not found", "backups": []}
        valid = []
        for backup in candidates:
            check = self.backups.verify(backup)
            valid.append({"backup_id": backup["backup_id"], "version": json.loads(backup["manifest_json"]).get("installation", {}).get("installed_version"), "integrity": check})
        ownership = verify_installation(self.repository, installation_id, persist=False)
        verified = [item for item in valid if item["integrity"].get("valid")]
        eligible = ownership.get("status") == "HEALTHY" and bool(verified)
        reason = None if eligible else "current ownership must be healthy and the selected backup must pass integrity verification"
        return {"installation_id": installation_id, "current_version": installation.get("installed_version"), "current_component_id": installation.get("component_id"), "eligible": eligible, "reason": reason, "backups": valid, "selected_backup_id": verified[0]["backup_id"] if verified else None, "required_authorization": "--confirm"}

    def rollback(self, installation_id, backup_id=None, *, confirm=False):
        plan = self.plan(installation_id, backup_id)
        if not confirm: return {"dry_run": True, "plan": plan, "rolled_back": False}
        plan = self.plan(installation_id, backup_id)
        if not plan.get("eligible"): raise InstallationConflict("rollback is blocked: " + str(plan.get("reason")))
        installation = self.repository.get_installation(installation_id)
        backup = self.repository.backup(plan["selected_backup_id"])
        if not self.backups.verify(backup).get("valid"): raise InstallationConflict("selected backup failed fresh integrity verification")
        lifecycle_id = "uaw-rollback:" + uuid4().hex
        payload = {"lifecycle_id": lifecycle_id, "transaction_id": lifecycle_id, "installation_id": installation_id, "type": "rollback", "status": "PREPARED", "backup_id": backup["backup_id"], "safety_backup_id": None, "new_files": [{"path": item["relative_path"], "size": item["file_size"], "sha256": item["sha256"]} for item in installation["files"]], "progress": []}
        self.repository.begin_lifecycle(lifecycle_id, installation_id, "rollback", payload, old_component_id=installation["component_id"], new_component_id=json.loads(backup["manifest_json"])["installation"]["component_id"], old_version=installation.get("installed_version"), new_version=json.loads(backup["manifest_json"])["installation"].get("installed_version"))
        try:
            current_backup = self.backups.create(lifecycle_id, installation)
            payload["safety_backup_id"] = current_backup["backup_id"]
            self.repository.update_lifecycle(lifecycle_id, status="BACKUP_CREATED", payload=payload)
            result = UpdateEngine(self.repository, self.records, self.root)._restore_backup(backup, installation, {item["path"]: item for item in payload["new_files"]})
            if not result.get("complete"): raise InstallationConflict("manual rollback did not fully restore: " + "; ".join(result.get("errors", [])))
            manifest = json.loads(backup["manifest_json"])
            restored = dict(manifest["installation"])
            restored["installation_id"] = installation_id
            restored["transaction_id"] = lifecycle_id
            files = [{"relative_path": item["relative_path"], "absolute_path": str(Path(restored["destination_path"]).joinpath(*PurePosixPath(item["relative_path"]).parts)), "file_size": item["file_size"], "sha256": item["sha256"]} for item in backup["files"]]
            restored["manifest_hash"] = manifest_hash(restored, files)
            self.repository.commit_lifecycle_installation(lifecycle_id, installation_id, restored, files, status="ROLLED_BACK")
            try: self.repository._journal_path(lifecycle_id).unlink(missing_ok=True)
            except OSError: pass
            return {"dry_run": False, "rolled_back": True, "installation_id": installation_id, "backup_id": backup["backup_id"], "lifecycle_id": lifecycle_id, "restored_version": restored.get("installed_version"), "files_verified": len(files)}
        except Exception as exc:
            payload.update({"status": "RECOVERY_REQUIRED", "error": str(exc)[:1500]})
            try: self.repository.update_lifecycle(lifecycle_id, status="RECOVERY_REQUIRED", payload=payload, error=str(exc), recovery_status="REQUIRED")
            except Exception: pass
            self.repository.update_installation_status(installation_id, "RECOVERY_REQUIRED")
            raise

