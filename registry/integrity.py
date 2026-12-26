"""Safe, deterministic SHA-256 manifests for complete component file trees."""
from __future__ import annotations

import hashlib
import os
import stat
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath


class IntegrityError(ValueError):
    """Raised when a component tree contains unsafe or ambiguous paths."""


def _is_link(path: Path) -> bool:
    junction_check = getattr(path, "is_junction", None)
    return path.is_symlink() or bool(junction_check and junction_check())


def _normal_relative(value: str | Path) -> str:
    raw = str(value).replace("\\", "/")
    path = PurePosixPath(raw)
    if path.is_absolute() or (len(raw) >= 2 and raw[1] == ":") or raw.startswith("//"):
        raise IntegrityError(f"absolute paths are not allowed: {value}")
    if any(part in {"..", ""} for part in path.parts):
        raise IntegrityError(f"unsafe relative path: {value}")
    normalized = path.as_posix()
    if normalized in {".", ""}:
        raise IntegrityError("empty relative path is not allowed")
    return normalized


def _safe_root(root: str | Path) -> Path:
    original = Path(root)
    if _is_link(original):
        raise IntegrityError("component root cannot be a symlink or junction")
    resolved = original.resolve(strict=True)
    if not resolved.is_dir():
        raise IntegrityError("component root must be a directory")
    return resolved


def _safe_file(root: Path, relative: str) -> Path:
    rel = _normal_relative(relative)
    candidate = root.joinpath(*PurePosixPath(rel).parts)
    # Reject symlinked path components, including links that resolve back inside.
    cursor = root
    for part in PurePosixPath(rel).parts:
        cursor = cursor / part
        if _is_link(cursor):
            raise IntegrityError(f"symlink is not allowed in component tree: {rel}")
    resolved = candidate.resolve(strict=True)
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise IntegrityError(f"path escapes component root: {rel}") from exc
    mode = resolved.stat().st_mode
    if not stat.S_ISREG(mode):
        raise IntegrityError(f"unexpected non-regular file: {rel}")
    return resolved


def calculate_file_hash(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _file_entries(root: Path, files: list[str] | None = None) -> list[dict]:
    normalized = set()
    if files is None:
        candidates = []
        for directory, dirs, names in os.walk(root, followlinks=False):
            base = Path(directory)
            linked_dirs = [d for d in dirs if _is_link(base / d)]
            if linked_dirs:
                raise IntegrityError(f"symlink directory is not allowed in component tree: {linked_dirs[0]}")
            dirs[:] = sorted(dirs)
            for name in sorted(names):
                candidates.append((base / name).relative_to(root).as_posix())
    else:
        candidates = files
    for value in candidates:
        rel = _normal_relative(value)
        if rel in normalized:
            raise IntegrityError(f"duplicate normalized path: {rel}")
        normalized.add(rel)
    rows = []
    for rel in sorted(normalized):
        path = _safe_file(root, rel)
        rows.append({"path": rel, "sha256": calculate_file_hash(path), "size": path.stat().st_size})
    return rows


def calculate_tree_hash(component_root: str | Path, files: list[str] | None = None) -> str:
    root = _safe_root(component_root)
    digest = hashlib.sha256()
    for entry in _file_entries(root, files):
        digest.update(entry["path"].encode("utf-8")); digest.update(b"\0")
        digest.update(str(entry["size"]).encode("ascii")); digest.update(b"\0")
        digest.update(entry["sha256"].encode("ascii")); digest.update(b"\n")
    return digest.hexdigest()


def generate_integrity_manifest(component_id: str, component_root: str | Path, files: list[str] | None = None, generated_at: str | None = None) -> dict:
    root = _safe_root(component_root)
    entries = _file_entries(root, files)
    digest = hashlib.sha256()
    for entry in entries:
        digest.update(entry["path"].encode("utf-8")); digest.update(b"\0")
        digest.update(str(entry["size"]).encode("ascii")); digest.update(b"\0")
        digest.update(entry["sha256"].encode("ascii")); digest.update(b"\n")
    return {"component_id": component_id, "algorithm": "sha256", "tree_hash": digest.hexdigest(), "files": entries, "file_count": len(entries), "total_size": sum(x["size"] for x in entries), "generated_at": generated_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")}


def compare_integrity_manifests(previous: dict, current: dict) -> dict:
    old = {x["path"]: x for x in previous.get("files", [])}
    new = {x["path"]: x for x in current.get("files", [])}
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    modified = sorted(path for path in old.keys() & new.keys() if old[path].get("sha256") != new[path].get("sha256") or old[path].get("size") != new[path].get("size"))
    removed_by_hash = defaultdict(list)
    added_by_hash = defaultdict(list)
    for path in removed: removed_by_hash[old[path].get("sha256")].append(path)
    for path in added: added_by_hash[new[path].get("sha256")].append(path)
    renamed = []
    for digest in sorted(removed_by_hash.keys() & added_by_hash.keys()):
        renamed.extend({"from": before, "to": after} for before, after in zip(sorted(removed_by_hash[digest]), sorted(added_by_hash[digest])))
    renamed.sort(key=lambda x: (x["from"], x["to"]))
    renamed_from = {r["from"] for r in renamed}; renamed_to = {r["to"] for r in renamed}
    return {"component_id": current.get("component_id"), "added": [p for p in added if p not in renamed_to], "removed": [p for p in removed if p not in renamed_from], "renamed": renamed, "modified": modified, "unchanged": sorted((old.keys() & new.keys()) - set(modified)), "tree_changed": previous.get("tree_hash") != current.get("tree_hash")}


def verify_component_integrity(component_root: str | Path, manifest: dict, files: list[str] | None = None) -> dict:
    try:
        current = generate_integrity_manifest(manifest.get("component_id", "unknown"), component_root, files)
    except (OSError, IntegrityError) as exc:
        return {"valid": False, "error": str(exc), "changes": None}
    changes = compare_integrity_manifests(manifest, current)
    return {"valid": not changes["tree_changed"], "error": None, "changes": changes, "actual_tree_hash": current["tree_hash"]}
