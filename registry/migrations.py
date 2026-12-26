"""Explicit in-memory migration for legacy v1.0 records to schema v1.1.

Migration preserves `id` and `logical_id`, recalculates integrity from source
files, and never writes to imported component files or historical snapshots.
"""
from __future__ import annotations

from pathlib import Path

from .compatibility import compatibility
from .integrity import IntegrityError, generate_integrity_manifest
from .security_policy import new_security_record
from . import SCHEMA_VERSION


def migrate_legacy_record(record: dict, repository_root: str | Path) -> dict:
    if record.get("schema_version") != "1.0.0":
        raise ValueError(f"no migration registered for schema {record.get('schema_version')!r}")
    root = Path(repository_root).resolve()
    physical = dict(record.get("physical") or {})
    component_path = physical.get("path")
    primary = physical.get("primary_file")
    if not isinstance(component_path, str) or not isinstance(primary, str):
        raise ValueError("legacy record lacks physical source paths")
    path = root / Path(component_path)
    if path.is_dir(): tree_root, selected = path, None
    else:
        file_path = root / Path(primary)
        if not file_path.is_file(): raise IntegrityError(f"legacy primary file is unavailable: {primary}")
        tree_root, selected = file_path.parent, [file_path.name]
    manifest = generate_integrity_manifest(record["id"], tree_root, selected, record.get("discovered_at"))
    updated = dict(record)
    updated["schema_version"] = SCHEMA_VERSION
    updated["integrity"] = {"algorithm": "sha256", "sha256": manifest["tree_hash"], "tree_hash": manifest["tree_hash"], "files": manifest["files"], "file_count": manifest["file_count"], "total_size": manifest["total_size"], "generated_at": manifest["generated_at"]}
    legacy_prov = record.get("provenance", {})
    legacy_license = record.get("license", {})
    updated["security"] = new_security_record(legacy_prov.get("verification_status", "unknown"), legacy_license.get("status", "unknown"))
    updated["compatibility"] = compatibility(physical.get("files", []), root, record.get("dependencies", []))
    updated["physical"] = physical
    updated.setdefault("upstream_identity", {"repository": legacy_prov.get("source_repository"), "commit": legacy_prov.get("source_commit"), "author": legacy_prov.get("original_author")})
    return updated


def migrate_legacy_registry(records: list[dict], repository_root: str | Path) -> list[dict]:
    return [migrate_legacy_record(row, repository_root) for row in records]
