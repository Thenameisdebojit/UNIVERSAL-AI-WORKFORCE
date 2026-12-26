"""Revalidate component source trees against the Phase 2.1 manifest."""
from __future__ import annotations

from pathlib import Path, PurePosixPath

from registry.integrity import IntegrityError, verify_component_integrity

from .filesystem import safe_source_directory, safe_source_path


def source_tree(repository_root, record):
    root = Path(repository_root).resolve(strict=True)
    physical = record.get("physical") or {}; raw = physical.get("path")
    if not isinstance(raw, str): raise IntegrityError("component physical path is missing")
    source_candidate = root / Path(*PurePosixPath(raw.replace("\\", "/")).parts)
    try: source_is_dir = source_candidate.is_dir()
    except OSError: source_is_dir = False
    if source_is_dir:
        component_root = safe_source_directory(root, raw)
    else:
        component_root = safe_source_path(root, raw).parent
    entries = record.get("integrity", {}).get("files")
    if not isinstance(entries, list) or not entries: raise IntegrityError("component integrity file manifest is missing")
    normalized = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or not isinstance(entry.get("sha256"), str) or not isinstance(entry.get("size"), int):
            raise IntegrityError("component integrity manifest entry is malformed")
        normalized.append({"path": entry["path"], "sha256": entry["sha256"], "size": entry["size"]})
    result = verify_component_integrity(component_root, {**record["integrity"], "component_id": record.get("id")})
    if not result.get("valid"): raise IntegrityError(result.get("error") or "component source integrity mismatch")
    listed = physical.get("files") or ([physical.get("primary_file")] if physical.get("primary_file") else [])
    expected = {item["path"] for item in normalized}
    listed_relative = set()
    for path in listed:
        if not isinstance(path, str): raise IntegrityError("component file path is malformed")
        absolute = safe_source_path(root, path)
        try: relative = absolute.relative_to(component_root).as_posix()
        except ValueError as exc: raise IntegrityError("listed source file lies outside the integrity root") from exc
        if relative not in expected: raise IntegrityError(f"listed file is absent from integrity manifest: {relative}")
        listed_relative.add(relative)
    if listed_relative != expected: raise IntegrityError("registry physical file list and integrity manifest do not describe the same tree")
    return component_root, sorted(normalized, key=lambda item: item["path"]), result
