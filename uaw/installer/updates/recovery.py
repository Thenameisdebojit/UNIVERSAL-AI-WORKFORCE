"""Journal-backed update/rollback recovery. Recovery always prefers restoring a verified backup."""
from __future__ import annotations

import json

from .backup import BackupManager
from .engine import UpdateEngine
from .models import manifest_hash


class UpdateRecovery:
    def __init__(self, repository, records, repository_root):
        self.repository = repository; self.records = list(records); self.root = repository_root
        self.backups = BackupManager(repository)

    def reconcile(self):
        results = []
        seen = set()
        for row in self.repository.pending_lifecycles():
            lifecycle_id = row["lifecycle_id"]
            seen.add(lifecycle_id)
            try:
                path = self.repository._journal_path(lifecycle_id)
                if not path.exists(): raise ValueError("lifecycle journal is missing")
                payload = self.repository.read_journal(path)
                if payload.get("lifecycle_id") != lifecycle_id: raise ValueError("journal identity mismatch")
                backup_id = payload.get("backup_id") if row["lifecycle_type"] == "update" else payload.get("safety_backup_id")
                backup = self.repository.backup(backup_id) if backup_id else None
                if not backup or not self.backups.verify(backup).get("valid"):
                    raise ValueError("verified recovery backup is unavailable")
                installation = self.repository.get_installation(row["installation_id"])
                new_map = {item["path"]: item for item in payload.get("new_files", [])}
                restored = UpdateEngine(self.repository, self.records, self.root)._restore_backup(backup, json.loads(backup["manifest_json"])["installation"], new_map)
                if not restored.get("complete"): raise ValueError("backup restore incomplete: " + "; ".join(restored.get("errors", [])))
                manifest = json.loads(backup["manifest_json"]); old = dict(manifest["installation"])
                old["installation_id"] = row["installation_id"]; old["transaction_id"] = lifecycle_id
                from pathlib import Path, PurePosixPath
                files = [{"relative_path": item["relative_path"], "absolute_path": str(Path(old["destination_path"]).joinpath(*PurePosixPath(item["relative_path"]).parts)), "file_size": item["file_size"], "sha256": item["sha256"]} for item in backup["files"]]
                old["manifest_hash"] = manifest_hash(old, files)
                self.repository.commit_lifecycle_installation(lifecycle_id, row["installation_id"], old, files, status="ROLLED_BACK")
                try: path.unlink(missing_ok=True)
                except OSError: pass
                results.append({"lifecycle_id": lifecycle_id, "status": "ROLLED_BACK_FROM_VERIFIED_BACKUP", "backup_id": backup_id})
            except Exception as exc:
                try: self.repository.update_lifecycle(lifecycle_id, status="RECOVERY_REQUIRED", error=str(exc), recovery_status="REQUIRED")
                except Exception: pass
                try: self.repository.update_installation_status(row["installation_id"], "RECOVERY_REQUIRED")
                except Exception: pass
                results.append({"lifecycle_id": lifecycle_id, "status": "RECOVERY_REQUIRED", "reason": str(exc)})
        for path in self.repository.journal_files():
            try:
                payload = self.repository.read_journal(path)
                lifecycle_id = payload.get("lifecycle_id")
            except Exception as exc:
                results.append({"journal": str(path), "status": "INVALID_JOURNAL", "reason": str(exc)})
                continue
            if lifecycle_id and lifecycle_id not in seen and not self.repository.lifecycle(lifecycle_id):
                results.append({"journal": str(path), "lifecycle_id": lifecycle_id, "status": "JOURNAL_WITHOUT_DATABASE_RECORD", "automatic_repair": False})
            elif lifecycle_id and lifecycle_id not in seen:
                existing = self.repository.lifecycle(lifecycle_id)
                if existing and existing["lifecycle_status"] in {"COMMITTED", "ROLLED_BACK", "FAILED"}:
                    try:
                        path.unlink(missing_ok=True)
                        results.append({"lifecycle_id": lifecycle_id, "status": "TERMINAL_JOURNAL_CLEANED"})
                    except OSError as exc:
                        results.append({"lifecycle_id": lifecycle_id, "status": "TERMINAL_JOURNAL_CLEANUP_PENDING", "reason": str(exc)})
        return results

