"""Validated, read-only access to a generated UAW catalog."""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

from registry.integrity import calculate_file_hash
from registry.loader import load_registry
from registry.metadata import category_for
from registry.validator import validate_catalog_files
from uaw.installer.destination_validator import is_reparse_point


class RegistryError(RuntimeError):
    def __init__(self, message: str, diagnostics: list[dict] | None = None):
        super().__init__(message)
        self.diagnostics = diagnostics or []


class RegistryAdapter:
    def __init__(self, repository_root: str | Path):
        self.repository_root = Path(repository_root).resolve()
        self.catalog_dir = self.repository_root / "catalog"
        self.catalog: dict = {}
        self.records: list[dict] = []
        self.diagnostics: list[dict] = []

    @staticmethod
    def _json(path: Path, label: str):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise RegistryError(f"Missing {label}: {path}", [{"path": str(path), "error": "missing file"}]) from exc
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise RegistryError(f"Cannot read {label}: {path}: {exc}", [{"path": str(path), "error": str(exc)}]) from exc

    def load(self, *, verify_snapshot: bool = True, deep_validate: bool = False) -> list[dict]:
        catalog_path = self.catalog_dir / "catalog.json"
        self.catalog = self._json(catalog_path, "catalog manifest")
        try:
            records = load_registry(self.repository_root)
        except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
            raise RegistryError(f"Cannot load canonical registry records: {exc}", [{"path": "catalog/components", "error": str(exc)}]) from exc
        self.records = records
        self.diagnostics = []
        if deep_validate:
            self.diagnostics.extend(validate_catalog_files(self.catalog_dir))
        else:
            seen = set()
            for record in records:
                if not isinstance(record, dict):
                    self.diagnostics.append({"path": "$.components", "error": "component record is not an object"}); continue
                ident = record.get("id")
                if not isinstance(ident, str) or not ident:
                    self.diagnostics.append({"path": "$.components", "error": "component ID is missing or malformed"})
                elif ident in seen:
                    self.diagnostics.append({"path": "$.id", "error": "duplicate component ID", "component_id": ident})
                seen.add(ident)
                physical = record.get("physical") or {}
                if isinstance(physical, dict) and isinstance(physical.get("path"), str) and isinstance(record.get("type"), str):
                    try:
                        expected_category = category_for({"type": record["type"], "path": physical["path"]})
                        if record.get("category") != expected_category:
                            self.diagnostics.append({"path": "$.category", "error": f"expected {expected_category!r} from physical path", "component_id": ident})
                    except (KeyError, TypeError, ValueError) as exc:
                        self.diagnostics.append({"path": "$.physical.path", "error": str(exc), "component_id": ident})
        if verify_snapshot:
            self.diagnostics.extend(self._verify_snapshot())
        expected = self.catalog.get("component_count")
        if len(records) != expected:
            self.diagnostics.append({"path": "$.component_count", "error": f"manifest expects {expected}; loaded {len(records)}"})
        counts = {kind: sum(isinstance(r, dict) and r.get("type") == kind for r in records) for kind in self.catalog.get("component_types", [])}
        if counts != self.catalog.get("component_counts"):
            self.diagnostics.append({"path": "$.component_counts", "error": "category counts differ from loaded records", "actual": counts})
        if self.diagnostics:
            raise RegistryError(f"Registry validation failed with {len(self.diagnostics)} diagnostic(s)", self.diagnostics)
        return records

    def _verify_snapshot(self) -> list[dict]:
        version = self.catalog.get("registry_version")
        fingerprint = self.catalog.get("source_inventory_fingerprint", "")
        snapshot = self.catalog_dir / "snapshots" / f"{version}-{fingerprint[:16]}.json"
        try:
            data = self._json(snapshot, "current registry snapshot")
        except RegistryError as exc:
            return exc.diagnostics
        if data.get("catalog") != self.catalog:
            return [{"path": snapshot.as_posix(), "error": "snapshot catalog metadata differs from live catalog"}]
        hashes = data.get("generated_file_hashes")
        if not isinstance(hashes, dict):
            return [{"path": snapshot.as_posix(), "error": "snapshot generated_file_hashes is missing or malformed"}]
        errors = []
        expected_paths = set(hashes)
        try:
            actual_paths = {
                path.relative_to(self.catalog_dir).as_posix()
                for path in self.catalog_dir.rglob("*")
                if path.is_file() and "snapshots" not in path.relative_to(self.catalog_dir).parts
            }
            for relative in sorted(expected_paths - actual_paths):
                errors.append({"path": relative, "error": "snapshot-listed generated file is missing"})
            for relative in sorted(actual_paths - expected_paths):
                errors.append({"path": relative, "error": "generated file is not listed in snapshot"})
        except OSError as exc:
            errors.append({"path": "catalog", "error": f"cannot enumerate registry files: {exc}"})
        for relative, expected_hash in hashes.items():
            rel = PurePosixPath(str(relative))
            if rel.is_absolute() or any(part in {"..", ""} for part in rel.parts):
                errors.append({"path": str(relative), "error": "unsafe snapshot path"}); continue
            target = self.catalog_dir.joinpath(*rel.parts)
            try:
                cursor = self.catalog_dir
                for part in rel.parts:
                    cursor = cursor / part
                    if is_reparse_point(cursor):
                        raise ValueError("registry file path contains a symlink or junction")
                target.resolve(strict=True).relative_to(self.catalog_dir.resolve(strict=True))
                actual_hash = calculate_file_hash(target)
            except (OSError, ValueError) as exc:
                errors.append({"path": str(relative), "error": f"missing or unsafe generated file: {exc}"}); continue
            if actual_hash != expected_hash:
                errors.append({"path": str(relative), "error": "generated file hash differs from snapshot"})
        return errors

    def find(self, query: str) -> dict | None:
        matches = [r for r in self.records if query in {r.get("id"), r.get("logical_id"), r.get("name")}]
        return matches[0] if len(matches) == 1 else None
