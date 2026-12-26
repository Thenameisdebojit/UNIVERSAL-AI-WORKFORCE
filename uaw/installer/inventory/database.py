"""Versioned SQLite storage for local installation state."""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from ..destination_validator import _check_existing_components
from ..exceptions import DestinationValidationError

SCHEMA_VERSION = 4


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def default_database_path():
    configured = os.environ.get("UAW_DATABASE_PATH")
    if configured: return Path(configured).expanduser()
    if os.name == "nt":
        root = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local"))
        return root / "UniversalAIWorkforce" / "installations.sqlite3"
    root = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
    return root / "uaw" / "installations.sqlite3"


class InventoryDatabase:
    def __init__(self, path=None, *, timeout=10.0):
        raw = Path(path).expanduser() if path is not None else default_database_path()
        if not raw.is_absolute(): raw = Path.cwd() / raw
        _check_existing_components(raw)
        self.path = raw.resolve(strict=False)
        self.timeout = timeout
        self._initialize()

    def _connect(self):
        if self.path.exists() and self.path.is_symlink():
            raise DestinationValidationError("installation database cannot be a symlink")
        conn = sqlite3.connect(self.path, timeout=self.timeout, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute(f"PRAGMA busy_timeout = {int(self.timeout * 1000)}")
        return conn

    def _initialize(self):
        _check_existing_components(self.path.parent)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        _check_existing_components(self.path.parent)
        conn = self._connect()
        try:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA synchronous = FULL")
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version > SCHEMA_VERSION: raise RuntimeError(f"inventory schema {version} is newer than supported {SCHEMA_VERSION}")
            if version == 0:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    statements = [
                        "CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)",
                        """CREATE TABLE installations (
                            installation_id TEXT PRIMARY KEY,
                            component_id TEXT NOT NULL,
                            logical_component_id TEXT,
                            component_name TEXT NOT NULL,
                            component_category TEXT,
                            installed_version TEXT,
                            source_reference TEXT,
                            provenance_json TEXT NOT NULL,
                            destination_path TEXT NOT NULL,
                            installation_scope TEXT NOT NULL,
                            target_platform TEXT,
                            transaction_id TEXT NOT NULL,
                            installation_status TEXT NOT NULL CHECK (installation_status IN ('ACTIVE','UNINSTALLED','PARTIAL_UNINSTALL','RECOVERY_REQUIRED')),
                            manifest_hash TEXT NOT NULL,
                            destination_created INTEGER NOT NULL CHECK (destination_created IN (0,1)),
                            installed_at TEXT NOT NULL,
                            updated_at TEXT NOT NULL
                        )""",
                        """CREATE TABLE installed_files (
                            file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                            installation_id TEXT NOT NULL REFERENCES installations(installation_id),
                            relative_path TEXT NOT NULL,
                            absolute_path TEXT NOT NULL,
                            file_size INTEGER NOT NULL CHECK (file_size >= 0),
                            sha256 TEXT NOT NULL,
                            file_status TEXT NOT NULL CHECK (file_status IN ('HEALTHY','MODIFIED','MISSING','REMOVED','UNVERIFIABLE','CONFLICTED')),
                            installed_at TEXT NOT NULL,
                            UNIQUE (installation_id, relative_path)
                        )""",
                        """CREATE TABLE transactions (
                            transaction_id TEXT PRIMARY KEY,
                            transaction_type TEXT NOT NULL CHECK (transaction_type IN ('install','uninstall')),
                            transaction_status TEXT NOT NULL,
                            component_id TEXT,
                            installation_id TEXT REFERENCES installations(installation_id),
                            source_destination TEXT,
                            target_destination TEXT,
                            started_at TEXT NOT NULL,
                            completed_at TEXT,
                            error_summary TEXT,
                            recovery_status TEXT NOT NULL,
                            payload_json TEXT NOT NULL
                        )""",
                        """CREATE TABLE transaction_events (
                            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                            transaction_id TEXT NOT NULL REFERENCES transactions(transaction_id),
                            event_type TEXT NOT NULL,
                            event_details TEXT NOT NULL,
                            created_at TEXT NOT NULL
                        )""",
                        "CREATE INDEX idx_installations_component ON installations(component_id)",
                        "CREATE INDEX idx_installations_status ON installations(installation_status)",
                        "CREATE INDEX idx_installations_destination ON installations(destination_path)",
                        "CREATE INDEX idx_files_absolute_path ON installed_files(absolute_path)",
                        "CREATE INDEX idx_files_status ON installed_files(file_status)",
                        "CREATE INDEX idx_transactions_status ON transactions(transaction_status, recovery_status)",
                        "CREATE INDEX idx_transactions_component ON transactions(component_id, started_at)",
                        "CREATE INDEX idx_events_transaction ON transaction_events(transaction_id, event_id)",
                        "INSERT INTO schema_migrations(version, applied_at) VALUES (1, ?)",
                    ]
                    for statement in statements:
                        if "VALUES (1, ?)" in statement: conn.execute(statement, (utc_now(),))
                        else: conn.execute(statement)
                    conn.execute("PRAGMA user_version = 1")
                    conn.commit()
                    version = 1
                except Exception:
                    conn.rollback(); raise
            if version == 1:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    conn.execute("""CREATE TABLE lifecycle_transactions (
                        lifecycle_id TEXT PRIMARY KEY,
                        installation_id TEXT NOT NULL REFERENCES installations(installation_id),
                        lifecycle_type TEXT NOT NULL CHECK (lifecycle_type IN ('update','rollback')),
                        lifecycle_status TEXT NOT NULL,
                        old_component_id TEXT,
                        new_component_id TEXT,
                        old_version TEXT,
                        new_version TEXT,
                        started_at TEXT NOT NULL,
                        completed_at TEXT,
                        error_summary TEXT,
                        recovery_status TEXT NOT NULL,
                        payload_json TEXT NOT NULL
                    )""")
                    conn.execute("""CREATE TABLE backups (
                        backup_id TEXT PRIMARY KEY,
                        lifecycle_id TEXT NOT NULL REFERENCES lifecycle_transactions(lifecycle_id),
                        installation_id TEXT NOT NULL REFERENCES installations(installation_id),
                        backup_path TEXT NOT NULL UNIQUE,
                        manifest_json TEXT NOT NULL,
                        manifest_hash TEXT NOT NULL,
                        verified INTEGER NOT NULL CHECK (verified IN (0,1)),
                        created_at TEXT NOT NULL
                    )""")
                    conn.execute("""CREATE TABLE backup_files (
                        backup_file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        backup_id TEXT NOT NULL REFERENCES backups(backup_id),
                        relative_path TEXT NOT NULL,
                        backup_path TEXT NOT NULL,
                        file_size INTEGER NOT NULL CHECK (file_size >= 0),
                        sha256 TEXT NOT NULL,
                        UNIQUE (backup_id, relative_path)
                    )""")
                    conn.execute("CREATE INDEX idx_lifecycle_installation ON lifecycle_transactions(installation_id,started_at)")
                    conn.execute("CREATE INDEX idx_lifecycle_status ON lifecycle_transactions(lifecycle_status,recovery_status)")
                    conn.execute("CREATE INDEX idx_backups_installation ON backups(installation_id,created_at)")
                    conn.execute("CREATE INDEX idx_backup_files_backup ON backup_files(backup_id,relative_path)")
                    conn.execute("INSERT INTO schema_migrations(version,applied_at) VALUES(2,?)", (utc_now(),))
                    conn.execute("PRAGMA user_version = 2")
                    conn.commit()
                    version = 2
                except Exception:
                    conn.rollback(); raise
            if version == 2:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    conn.execute("""CREATE TABLE coordinated_transactions (
                        coordinated_id TEXT PRIMARY KEY,
                        transaction_type TEXT NOT NULL CHECK (transaction_type='multi_update'),
                        transaction_status TEXT NOT NULL,
                        started_at TEXT NOT NULL,
                        completed_at TEXT,
                        error_summary TEXT,
                        recovery_status TEXT NOT NULL,
                        payload_json TEXT NOT NULL
                    )""")
                    conn.execute("CREATE INDEX idx_coordinated_status ON coordinated_transactions(transaction_status,recovery_status)")
                    conn.execute("INSERT INTO schema_migrations(version,applied_at) VALUES(3,?)", (utc_now(),))
                    conn.execute("PRAGMA user_version = 3")
                    conn.commit()
                    version = 3
                except Exception:
                    conn.rollback(); raise
            if version == 3:
                conn.execute("BEGIN IMMEDIATE")
                try:
                    conn.execute("""CREATE TABLE workflow_states (
                        workflow_id TEXT PRIMARY KEY,
                        workflow_status TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        payload_json TEXT NOT NULL
                    )""")
                    conn.execute("CREATE INDEX idx_workflow_states_status ON workflow_states(workflow_status,updated_at)")
                    conn.execute("INSERT INTO schema_migrations(version,applied_at) VALUES(4,?)", (utc_now(),))
                    conn.execute("PRAGMA user_version = 4")
                    conn.commit()
                except Exception:
                    conn.rollback(); raise
        finally:
            conn.close()
        if os.name != "nt":
            try: self.path.chmod(0o600)
            except OSError: pass

    @contextmanager
    def connection(self):
        conn = self._connect()
        try: yield conn
        finally: conn.close()

    @contextmanager
    def transaction(self):
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally: conn.close()
