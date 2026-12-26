from __future__ import annotations

import os
import platform
import shutil
import sqlite3
import sys
from pathlib import Path

from uaw import __version__
from uaw.config import config_path, load_config, validate_config
from uaw.installer.inventory.database import default_database_path


def doctor(repository_root: str | Path):
    root = Path(repository_root).resolve()
    catalog = root / "catalog"
    db_path = default_database_path()
    findings = []
    def add(check_id, result, explanation, remediation=None):
        findings.append({"check_id": check_id, "result": result, "explanation": explanation, "remediation": remediation})
    add("python.version", "PASS" if sys.version_info >= (3, 10) else "FAIL", f"Python {platform.python_version()}; Python 3.10 or newer is required.", None if sys.version_info >= (3, 10) else "Install Python 3.10 or newer.")
    add("uaw.package", "PASS", f"UAW package version {__version__}.")
    add("os.platform", "PASS", f"{platform.system()} {platform.release()} on {platform.machine()}.")
    add("registry.path", "PASS" if catalog.is_dir() else "FAIL", f"Registry directory: {catalog}.", None if catalog.is_dir() else "Set UAW_ROOT or pass --root to the repository containing catalog/.")
    try: config_result = validate_config(load_config())
    except Exception as exc: config_result = {"valid": False, "errors": [str(exc)]}
    add("config.valid", "PASS" if config_result["valid"] else "FAIL", f"Configuration file: {config_path()}.", None if config_result["valid"] else "; ".join(config_result["errors"]))
    add("sqlite.available", "PASS" if sqlite3.sqlite_version else "FAIL", f"SQLite {sqlite3.sqlite_version}.")
    if db_path.exists():
        try:
            uri = db_path.resolve().as_uri() + "?mode=ro"
            with sqlite3.connect(uri, uri=True, timeout=2) as conn:
                integrity = conn.execute("PRAGMA quick_check").fetchone()[0]
                version = conn.execute("PRAGMA user_version").fetchone()[0]
                tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                count = conn.execute("SELECT count(*) FROM installations").fetchone()[0] if "installations" in tables else 0
                lifecycle_pending = conn.execute("SELECT count(*) FROM lifecycle_transactions WHERE lifecycle_status NOT IN ('COMMITTED','ROLLED_BACK','FAILED')").fetchone()[0] if "lifecycle_transactions" in tables else 0
                pending = conn.execute("SELECT count(*) FROM transactions WHERE transaction_status='PENDING'").fetchone()[0] if "transactions" in tables else 0
            add("inventory.database", "PASS" if integrity == "ok" else "FAIL", f"Read-only SQLite check: {integrity}; schema version {version}; {count} installations.", None if integrity == "ok" else "Back up the database and use recovery diagnostics before making changes.")
            add("inventory.pending", "WARNING" if pending or lifecycle_pending else "PASS", f"Pending inventory transactions: {pending}; pending lifecycle transactions: {lifecycle_pending}.", "Run uaw recover and uaw update-recover, then inspect reported recovery states." if pending or lifecycle_pending else None)
        except (sqlite3.Error, OSError) as exc:
            add("inventory.database", "FAIL", f"Cannot inspect inventory read-only: {exc}", "Check database permissions and SQLite integrity; preserve a copy before repair.")
    else:
        add("inventory.database", "NOT_CHECKED", f"No inventory database exists at {db_path}; doctor did not create it.", "Run an installation command to initialize the inventory when needed.")
    backup_dir = db_path.parent / "backups"
    if backup_dir.exists():
        try:
            backup_count = sum(1 for _ in backup_dir.iterdir())
            readable = os.access(backup_dir, os.R_OK)
            add("backup.storage", "PASS" if readable else "FAIL", f"Backup directory contains {backup_count} entries and readable={readable}: {backup_dir}.", None if readable else "Restore read permissions without replacing backup files.")
        except OSError as exc: add("backup.storage", "FAIL", f"Cannot inspect backup directory: {exc}", "Check directory permissions and preserve existing backups.")
    else: add("backup.storage", "NOT_CHECKED", f"No backup directory exists at {backup_dir}; doctor did not create it.")
    try:
        space_path = db_path.parent if db_path.parent.exists() else root
        available = shutil.disk_usage(space_path).free if space_path.exists() else None
    except OSError:
        available = None
    add("storage.free_space", "PASS" if available is not None else "NOT_CHECKED", f"Free bytes: {available}.", "Check storage availability before an update or backup." if available is None else None)
    journal_dir = db_path.parent / "pending-transactions"
    journal_count = sum(1 for path in journal_dir.iterdir() if path.is_file()) if journal_dir.is_dir() else 0
    add("transactions.journals", "WARNING" if journal_count else "PASS", f"Pending journal files: {journal_count}.", "Use recover commands and preserve any journal that reports uncertain state." if journal_count else None)
    add("filesystem.links", "NOT_CHECKED", "Doctor does not create links. Host link privileges and actual junction behavior are not probed by this read-only check.", "Run the platform filesystem security test suite on a CI worker with required privileges.")
    add("filesystem.type", "NOT_CHECKED", "Filesystem type detection is not available through a portable read-only standard-library API.", "Review mount/volume configuration if using a network filesystem.")
    add("dependencies.runtime", "PASS", "UAW core runtime uses Python standard-library dependencies.")
    add("shell.completion", "NOT_CHECKED", "Completion scripts are available from `uaw completions`; profile installation is not inferred.", "Install the generated script using docs/PHASE_3_7_CLI_REFERENCE.md.")
    overall = "FAIL" if any(item["result"] == "FAIL" for item in findings) else "WARNING" if any(item["result"] == "WARNING" for item in findings) else "PASS"
    return {
        "status": overall,
        "findings": findings,
        "python": {"version": platform.python_version(), "supported": sys.version_info >= (3, 10)},
        "package": {"name": "uaw", "version": __version__, "interpreter": sys.executable},
        "operating_system": {"system": platform.system(), "release": platform.release(), "machine": platform.machine()},
        "registry": {"path": str(catalog), "available": catalog.is_dir(), "readable": catalog.is_dir() and os.access(catalog, os.R_OK)},
        "directory_permissions": {"repository_readable": root.is_dir() and os.access(root, os.R_OK), "catalog_readable": catalog.is_dir() and os.access(catalog, os.R_OK), "catalog_writable": catalog.is_dir() and os.access(catalog, os.W_OK), "note": "Diagnostic only; Phase 3.1 requires no registry write permission."},
        "sqlite": {"available": sqlite3.sqlite_version is not None, "version": sqlite3.sqlite_version},
        "disk_space_bytes_free": available,
        "inventory": {"database_path": str(db_path), "exists": db_path.is_file(), "backup_directory": str(backup_dir), "journal_directory": str(journal_dir), "pending_journal_count": journal_count},
    }
