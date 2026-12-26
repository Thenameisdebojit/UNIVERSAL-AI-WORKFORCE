"""Parameterized inventory and transaction repository with durable pending journals."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import uuid
from pathlib import Path

from ..destination_validator import _check_existing_components
from ..exceptions import DestinationValidationError, InstallationConflict
from .database import InventoryDatabase, utc_now
from .models import ownership_manifest


_IDENTIFIER = re.compile(r"^[A-Za-z0-9:_-]{1,180}$")


class InstallationRepository:
    def __init__(self, database: InventoryDatabase):
        self.database = database
        self.journal_dir = database.path.parent / "pending-transactions"

    @classmethod
    def default(cls):
        return cls(InventoryDatabase())

    def _journal_path(self, transaction_id):
        if not isinstance(transaction_id, str) or not _IDENTIFIER.fullmatch(transaction_id):
            raise ValueError("invalid transaction identifier")
        return self.journal_dir / f"{transaction_id.replace(':', '_')}.json"

    def _write_journal(self, transaction_id, payload, *, update=False):
        _check_existing_components(self.journal_dir)
        self.journal_dir.mkdir(parents=True, exist_ok=True)
        _check_existing_components(self.journal_dir)
        target = self._journal_path(transaction_id)
        if target.exists() and not update: raise InstallationConflict(f"transaction journal already exists: {transaction_id}")
        temporary = target.with_name(target.name + "." + uuid.uuid4().hex + ".tmp")
        data = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
        descriptor = os.open(temporary, flags, 0o600)
        try:
            with os.fdopen(descriptor, "wb", closefd=False) as stream:
                stream.write(data); stream.flush(); os.fsync(stream.fileno())
        finally: os.close(descriptor)
        _check_existing_components(self.journal_dir)
        if target.exists() and not update:
            temporary.unlink(missing_ok=True)
            raise InstallationConflict(f"transaction journal already exists: {transaction_id}")
        os.replace(temporary, target)
        return target

    def _read_journal(self, path):
        _check_existing_components(path)
        if not path.is_file() or path.is_symlink(): raise DestinationValidationError("pending journal is not a regular file")
        try: data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc: raise DestinationValidationError(f"pending transaction journal is invalid: {exc}") from exc
        if not isinstance(data, dict): raise DestinationValidationError("pending transaction journal must be a JSON object")
        return data

    def begin_install(self, transaction_id, payload):
        now = utc_now(); path = self._write_journal(transaction_id, payload)
        try:
            with self.database.transaction() as conn:
                conn.execute("INSERT INTO transactions(transaction_id, transaction_type, transaction_status, component_id, source_destination, target_destination, started_at, recovery_status, payload_json) VALUES (?, 'install', 'PENDING', ?, ?, ?, ?, 'JOURNALED', ?)", (transaction_id, payload.get("component_id"), payload.get("source_root"), payload.get("target_destination"), now, json.dumps(payload, ensure_ascii=False, sort_keys=True)))
                conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "INSTALL_PREPARED", json.dumps({"journal": str(path)}, sort_keys=True), now))
        except Exception:
            # The durable journal is intentionally retained for orphan reconciliation.
            raise

    def update_journal(self, transaction_id, payload):
        path = self._journal_path(transaction_id)
        current = self._read_journal(path)
        if current.get("transaction_id") != transaction_id: raise DestinationValidationError("journal transaction identity mismatch")
        self._write_journal(transaction_id, payload, update=True)

    def complete_install(self, transaction_id, installations):
        now = utc_now()
        with self.database.transaction() as conn:
            pending = conn.execute("SELECT transaction_status FROM transactions WHERE transaction_id=? AND transaction_type='install'", (transaction_id,)).fetchone()
            if not pending or pending["transaction_status"] != "PENDING": raise InstallationConflict("installation transaction is not pending")
            for value in installations:
                row = dict(value["installation"])
                files = [dict(item) for item in value["files"]]
                row["manifest_hash"] = ownership_manifest(row, files)
                conn.execute("""INSERT INTO installations(installation_id,component_id,logical_component_id,component_name,component_category,installed_version,source_reference,provenance_json,destination_path,installation_scope,target_platform,transaction_id,installation_status,manifest_hash,destination_created,installed_at,updated_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?,?,'ACTIVE',?,0,?,?)""", (row["installation_id"], row["component_id"], row.get("logical_component_id"), row["component_name"], row.get("component_category"), row.get("installed_version"), row.get("source_reference"), json.dumps(row.get("provenance_json") or {}, ensure_ascii=False, sort_keys=True), row["destination_path"], row["installation_scope"], row.get("target_platform"), transaction_id, row["manifest_hash"], row.get("installed_at", now), now))
                for item in files:
                    conn.execute("INSERT INTO installed_files(installation_id,relative_path,absolute_path,file_size,sha256,file_status,installed_at) VALUES(?,?,?,?,?,'HEALTHY',?)", (row["installation_id"], item["relative_path"], item["absolute_path"], item["file_size"], item["sha256"], now))
                conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "INSTALLATION_RECORDED", json.dumps({"installation_id": row["installation_id"], "files": len(files)}, sort_keys=True), now))
            conn.execute("UPDATE transactions SET transaction_status='COMPLETED', completed_at=?, recovery_status='NOT_REQUIRED' WHERE transaction_id=?", (now, transaction_id))
            conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "INSTALL_COMPLETE", json.dumps({"installation_count": len(installations)}, sort_keys=True), now))
        try: self._journal_path(transaction_id).unlink(missing_ok=True)
        except OSError: pass

    def finish_failed(self, transaction_id, error, *, recovery_status="NOT_REQUIRED"):
        now = utc_now()
        with self.database.transaction() as conn:
            conn.execute("UPDATE transactions SET transaction_status='FAILED', completed_at=?, error_summary=?, recovery_status=? WHERE transaction_id=? AND transaction_status='PENDING'", (now, str(error)[:2000], recovery_status, transaction_id))
            conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "INSTALL_FAILED", json.dumps({"error": str(error)[:2000]}, sort_keys=True), now))
        if recovery_status == "NOT_REQUIRED":
            try: self._journal_path(transaction_id).unlink(missing_ok=True)
            except OSError: pass

    def begin_uninstall(self, transaction_id, installation_id, payload):
        with self.database.connection() as conn:
            existing = conn.execute("SELECT installation_status FROM installations WHERE installation_id=?", (installation_id,)).fetchone()
        if not existing: raise KeyError(installation_id)
        if existing["installation_status"] == "UNINSTALLED": raise InstallationConflict("installation is already uninstalled")
        now = utc_now(); path = self._write_journal(transaction_id, payload)
        with self.database.transaction() as conn:
            row = conn.execute("SELECT component_id,destination_path FROM installations WHERE installation_id=?", (installation_id,)).fetchone()
            if not row: raise KeyError(installation_id)
            conn.execute("INSERT INTO transactions(transaction_id,transaction_type,transaction_status,component_id,installation_id,source_destination,target_destination,started_at,recovery_status,payload_json) VALUES (?,'uninstall','PENDING',?,?,?,?,?,'JOURNALED',?)", (transaction_id, row["component_id"], installation_id, row["destination_path"], row["destination_path"], now, json.dumps(payload, ensure_ascii=False, sort_keys=True)))
            conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "UNINSTALL_PREPARED", json.dumps({"journal": str(path)}, sort_keys=True), now))

    def complete_uninstall(self, transaction_id, installation_id, file_statuses, installation_status, *, error=None, recovery_status="NOT_REQUIRED"):
        now = utc_now()
        with self.database.transaction() as conn:
            for file_id, status in file_statuses.items():
                conn.execute("UPDATE installed_files SET file_status=? WHERE file_id=? AND installation_id=?", (status, file_id, installation_id))
            conn.execute("UPDATE installations SET installation_status=?,updated_at=? WHERE installation_id=?", (installation_status, now, installation_id))
            conn.execute("UPDATE transactions SET transaction_status=?,completed_at=?,error_summary=?,recovery_status=? WHERE transaction_id=?", ("COMPLETED" if installation_status == "UNINSTALLED" else "PARTIAL", now, error, recovery_status, transaction_id))
            conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "UNINSTALL_COMPLETE" if installation_status == "UNINSTALLED" else "UNINSTALL_PARTIAL", json.dumps({"installation_status": installation_status, "file_statuses": file_statuses, "error": error}, sort_keys=True), now))
        try: self._journal_path(transaction_id).unlink(missing_ok=True)
        except OSError: pass

    def get_installation(self, installation_id):
        with self.database.connection() as conn:
            row = conn.execute("SELECT * FROM installations WHERE installation_id=?", (installation_id,)).fetchone()
            if not row: return None
            result = dict(row)
            result["files"] = [dict(item) for item in conn.execute("SELECT * FROM installed_files WHERE installation_id=? ORDER BY relative_path", (installation_id,)).fetchall()]
            return result

    def list_installations(self, *, category=None, scope=None, platform=None, status=None, search=None):
        clauses, params = [], []
        for column, value in (("component_category", category), ("installation_scope", scope), ("target_platform", platform), ("installation_status", status)):
            if value is not None: clauses.append(f"{column}=?"); params.append(value)
        if search:
            clauses.append("(component_name LIKE ? OR component_id LIKE ? OR logical_component_id LIKE ?)")
            params.extend([f"%{search}%"] * 3)
        sql = "SELECT * FROM installations" + (" WHERE " + " AND ".join(clauses) if clauses else "") + " ORDER BY installed_at DESC, installation_id"
        with self.database.connection() as conn: return [dict(row) for row in conn.execute(sql, params).fetchall()]

    def history(self, *, limit=200):
        with self.database.connection() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM transactions ORDER BY started_at DESC,rowid DESC LIMIT ?", (limit,)).fetchall()]

    def events(self, transaction_id):
        with self.database.connection() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM transaction_events WHERE transaction_id=? ORDER BY event_id", (transaction_id,)).fetchall()]

    def shared_file_owners(self, installation_id, absolute_path):
        with self.database.connection() as conn:
            rows = conn.execute("""SELECT f.installation_id FROM installed_files f JOIN installations i ON i.installation_id=f.installation_id
                WHERE f.absolute_path=? AND f.installation_id<>? AND i.installation_status IN ('ACTIVE','PARTIAL_UNINSTALL','RECOVERY_REQUIRED') AND f.file_status NOT IN ('REMOVED','MISSING')""", (str(absolute_path), installation_id)).fetchall()
            return [row["installation_id"] for row in rows]

    def update_file_statuses(self, installation_id, statuses):
        if not statuses: return
        with self.database.transaction() as conn:
            for file_id, status in statuses.items():
                conn.execute("UPDATE installed_files SET file_status=? WHERE file_id=? AND installation_id=?", (status, file_id, installation_id))

    def update_installation_status(self, installation_id, status):
        with self.database.transaction() as conn:
            conn.execute("UPDATE installations SET installation_status=?,updated_at=? WHERE installation_id=?", (status, utc_now(), installation_id))

    def pending_transactions(self):
        with self.database.connection() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM transactions WHERE transaction_status='PENDING' ORDER BY started_at").fetchall()]

    def set_recovery_status(self, transaction_id, status, *, error=None):
        with self.database.transaction() as conn:
            conn.execute("UPDATE transactions SET recovery_status=?,error_summary=? WHERE transaction_id=?", (status, error, transaction_id))
            conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES (?,?,?,?)", (transaction_id, "RECOVERY_STATUS", json.dumps({"status": status, "error": error}, sort_keys=True), utc_now()))

    def transaction(self, transaction_id):
        with self.database.connection() as conn:
            row = conn.execute("SELECT * FROM transactions WHERE transaction_id=?", (transaction_id,)).fetchone()
            return dict(row) if row else None

    def begin_lifecycle(self, lifecycle_id, installation_id, lifecycle_type, payload, *, old_component_id=None, new_component_id=None, old_version=None, new_version=None):
        if lifecycle_type not in {"update", "rollback"}: raise ValueError("unsupported lifecycle transaction type")
        now = utc_now(); journal = self._write_journal(lifecycle_id, payload)
        with self.database.transaction() as conn:
            conn.execute("INSERT INTO lifecycle_transactions(lifecycle_id,installation_id,lifecycle_type,lifecycle_status,old_component_id,new_component_id,old_version,new_version,started_at,recovery_status,payload_json) VALUES(?,?,?,'PREPARED',?,?,?,?,?,'JOURNALED',?)", (lifecycle_id, installation_id, lifecycle_type, old_component_id, new_component_id, old_version, new_version, now, json.dumps(payload, ensure_ascii=False, sort_keys=True)))

    def update_lifecycle(self, lifecycle_id, *, status, payload=None, error=None, recovery_status=None):
        current = self.lifecycle(lifecycle_id)
        if not current: raise KeyError(lifecycle_id)
        payload = payload or json.loads(current["payload_json"])
        payload["status"] = status
        if error: payload["error"] = str(error)[:2000]
        self.update_journal(lifecycle_id, payload)
        with self.database.transaction() as conn:
            conn.execute("UPDATE lifecycle_transactions SET lifecycle_status=?,error_summary=?,recovery_status=?,payload_json=? WHERE lifecycle_id=?", (status, str(error)[:2000] if error else current["error_summary"], recovery_status or current["recovery_status"], json.dumps(payload, ensure_ascii=False, sort_keys=True), lifecycle_id))

    def create_backup_record(self, backup_id, lifecycle_id, installation_id, backup_path, manifest, manifest_hash, files):
        with self.database.transaction() as conn:
            conn.execute("INSERT INTO backups(backup_id,lifecycle_id,installation_id,backup_path,manifest_json,manifest_hash,verified,created_at) VALUES(?,?,?,?,?,?,1,?)", (backup_id, lifecycle_id, installation_id, str(backup_path), json.dumps(manifest, ensure_ascii=False, sort_keys=True), manifest_hash, utc_now()))
            for item in files:
                conn.execute("INSERT INTO backup_files(backup_id,relative_path,backup_path,file_size,sha256) VALUES(?,?,?,?,?)", (backup_id, item["relative_path"], item["backup_path"], item["file_size"], item["sha256"]))

    def backups(self, installation_id):
        with self.database.connection() as conn:
            rows = [dict(row) for row in conn.execute("SELECT * FROM backups WHERE installation_id=? ORDER BY created_at DESC,backup_id", (installation_id,)).fetchall()]
            for row in rows:
                row["files"] = [dict(item) for item in conn.execute("SELECT * FROM backup_files WHERE backup_id=? ORDER BY relative_path", (row["backup_id"],)).fetchall()]
            return rows

    def backup(self, backup_id):
        with self.database.connection() as conn:
            row = conn.execute("SELECT * FROM backups WHERE backup_id=?", (backup_id,)).fetchone()
            if not row: return None
            result = dict(row)
            result["files"] = [dict(item) for item in conn.execute("SELECT * FROM backup_files WHERE backup_id=? ORDER BY relative_path", (backup_id,)).fetchall()]
            return result

    def lifecycle(self, lifecycle_id):
        with self.database.connection() as conn:
            row = conn.execute("SELECT * FROM lifecycle_transactions WHERE lifecycle_id=?", (lifecycle_id,)).fetchone()
            return dict(row) if row else None

    def lifecycles(self, installation_id=None):
        with self.database.connection() as conn:
            if installation_id is None: rows = conn.execute("SELECT * FROM lifecycle_transactions ORDER BY started_at DESC,lifecycle_id").fetchall()
            else: rows = conn.execute("SELECT * FROM lifecycle_transactions WHERE installation_id=? ORDER BY started_at DESC,lifecycle_id", (installation_id,)).fetchall()
            return [dict(row) for row in rows]

    def commit_lifecycle_installation(self, lifecycle_id, installation_id, row, files, *, status="COMMITTED"):
        now = utc_now()
        with self.database.transaction() as conn:
            current = conn.execute("SELECT lifecycle_status FROM lifecycle_transactions WHERE lifecycle_id=?", (lifecycle_id,)).fetchone()
            if not current: raise KeyError(lifecycle_id)
            conn.execute("DELETE FROM installed_files WHERE installation_id=?", (installation_id,))
            conn.execute("UPDATE installations SET component_id=?,logical_component_id=?,component_name=?,component_category=?,installed_version=?,source_reference=?,provenance_json=?,destination_path=?,installation_scope=?,target_platform=?,transaction_id=?,installation_status='ACTIVE',manifest_hash=?,updated_at=? WHERE installation_id=?", (row["component_id"], row.get("logical_component_id"), row["component_name"], row.get("component_category"), row.get("installed_version"), row.get("source_reference"), json.dumps(row.get("provenance_json") or {}, ensure_ascii=False, sort_keys=True), row["destination_path"], row["installation_scope"], row.get("target_platform"), row["transaction_id"], row["manifest_hash"], now, installation_id))
            for item in files:
                conn.execute("INSERT INTO installed_files(installation_id,relative_path,absolute_path,file_size,sha256,file_status,installed_at) VALUES(?,?,?,?,?,'HEALTHY',?)", (installation_id, item["relative_path"], item["absolute_path"], item["file_size"], item["sha256"], now))
            conn.execute("UPDATE lifecycle_transactions SET lifecycle_status=?,completed_at=?,recovery_status='NOT_REQUIRED' WHERE lifecycle_id=?", (status, now, lifecycle_id))

    def pending_lifecycles(self):
        with self.database.connection() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM lifecycle_transactions WHERE lifecycle_status NOT IN ('COMMITTED','ROLLED_BACK','FAILED') ORDER BY started_at").fetchall()]

    def begin_coordinated(self, coordinated_id, payload):
        now = utc_now(); self._write_journal(coordinated_id, payload)
        with self.database.transaction() as conn:
            conn.execute("INSERT INTO coordinated_transactions(coordinated_id,transaction_type,transaction_status,started_at,recovery_status,payload_json) VALUES(?,'multi_update','PLANNED',?,'JOURNALED',?)", (coordinated_id, now, json.dumps(payload, ensure_ascii=False, sort_keys=True)))

    def update_coordinated(self, coordinated_id, *, status, payload, error=None, recovery_status="JOURNALED"):
        path = self._journal_path(coordinated_id)
        current = self.read_journal(path)
        if current.get("transaction_id") != coordinated_id: raise DestinationValidationError("coordinated journal identity mismatch")
        payload["status"] = status
        self._write_journal(coordinated_id, payload, update=True)
        with self.database.transaction() as conn:
            conn.execute("UPDATE coordinated_transactions SET transaction_status=?,error_summary=?,recovery_status=?,payload_json=?,completed_at=? WHERE coordinated_id=?", (status, str(error)[:2000] if error else None, recovery_status, json.dumps(payload, ensure_ascii=False, sort_keys=True), utc_now() if status in {"COMMITTED", "ROLLED_BACK", "FAILED"} else None, coordinated_id))

    def coordinated(self, coordinated_id):
        with self.database.connection() as conn:
            row = conn.execute("SELECT * FROM coordinated_transactions WHERE coordinated_id=?", (coordinated_id,)).fetchone()
            return dict(row) if row else None

    def coordinated_history(self):
        with self.database.connection() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM coordinated_transactions ORDER BY started_at DESC,coordinated_id").fetchall()]

    def pending_coordinated(self):
        with self.database.connection() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM coordinated_transactions WHERE transaction_status NOT IN ('COMMITTED','ROLLED_BACK','FAILED') ORDER BY started_at").fetchall()]

    def journal_files(self):
        if not self.journal_dir.exists(): return []
        _check_existing_components(self.journal_dir)
        return sorted(path for path in self.journal_dir.iterdir() if path.suffix == ".json")

    def read_journal(self, path):
        return self._read_journal(Path(path))
