from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

IGNORE_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", ".turbo", ".cache", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
META_FILES = {"readme.md", "index.md", "catalog.json", "manifest.json", "source.md", "source.txt", "source-readme.md", "source-manifest.json", "license", "license.md"}
SUPPORTED_TYPES = ("skills", "agents", "hooks", "commands", "mcps", "plugins", "settings", "mods", "loops")


def _walk_files(root: Path):
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
        for name in sorted(files):
            path = Path(base) / name
            if path.is_symlink():
                continue
            yield path


def _logical_type(path: Path, root: Path) -> str | None:
    parts = [p.lower() for p in path.relative_to(root).parts]
    # A component belongs to the nearest recognized repository convention.
    matches = [(i, p) for i, p in enumerate(parts[:-1]) if p in SUPPORTED_TYPES]
    if not matches:
        return None
    _, kind = matches[-1]
    return kind


def _component_candidates(root: Path) -> dict[Path, tuple[str, Path]]:
    files = list(_walk_files(root))
    candidates: dict[Path, tuple[str, Path]] = {}
    for path in files:
        low = path.name.lower()
        relparts = [p.lower() for p in path.relative_to(root).parts]
        kind = _logical_type(path, root)
        if kind == "skills" and low == "skill.md":
            candidates[path.parent] = ("skills", path)
        elif kind == "agents" and path.suffix.lower() in {".md", ".json"} and low not in META_FILES and not any(x in low for x in ("catalog", "manifest")):
            candidates[path] = ("agents", path)
        elif kind == "commands" and path.suffix.lower() in {".md", ".json"} and low not in META_FILES and not any(x in low for x in ("catalog", "manifest")):
            candidates[path] = ("commands", path)
        elif kind == "hooks" and path.suffix.lower() == ".json" and low not in META_FILES and not any(x in low for x in ("catalog", "manifest")):
            candidates[path] = ("hooks", path)
        elif kind == "mcps" and path.suffix.lower() in {".json", ".yaml", ".yml", ".toml"} and low not in META_FILES and not any(x in low for x in ("catalog", "manifest")):
            candidates[path] = ("mcps", path)
        elif kind == "settings" and path.suffix.lower() in {".json", ".yaml", ".yml", ".toml"} and low not in META_FILES and not any(x in low for x in ("catalog", "manifest")):
            candidates[path] = ("settings", path)
        elif kind == "mods" and path.name.lower() in {"readme.md", "mod.json", "package.json"}:
            # Keep only a README/config at the component root, not its nested resources.
            if path.parent not in candidates:
                candidates[path.parent] = ("mods", path)
        elif kind == "plugins" and (low == "plugin.json" or (low == "package.json" and ".claude-plugin" in relparts)):
            candidates[path.parent if path.parent.name == ".claude-plugin" else path.parent] = ("plugins", path)
        elif kind == "loops" and path.suffix.lower() in {".md", ".json", ".yaml", ".yml"} and low not in META_FILES:
            candidates[path] = ("loops", path)
    return candidates


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str | None]:
    if not text.startswith("---"):
        return {}, "YAML frontmatter is missing"
    lines = text.splitlines()
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, "YAML frontmatter closing delimiter is missing"
    metadata: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            return metadata, f"Invalid frontmatter line: {line[:80]}"
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith(("'", '"')) and value.endswith(value[0]):
            value = value[1:-1]
        metadata[key.strip()] = value
    return metadata, None


def _identifier(kind: str, logical: Path, root: Path, metadata: dict[str, Any]) -> str:
    name = metadata.get("name") or (logical.name if logical.is_dir() else logical.stem)
    parts = list(logical.relative_to(root).parts)
    if parts and parts[0].lower() == kind:
        parts = parts[1:]
    # Some archives use both <type>/<type>/<category>/... as their storage path.
    if parts and parts[0].lower() == kind:
        parts = parts[1:]
    if not logical.is_dir() and parts:
        parts = parts[:-1]
    parts.append(str(name).strip())
    return f"{kind}/" + "/".join(parts or ["uncategorized"])


def scan_repository(root: str | Path, max_file_bytes: int = 2_000_000) -> list[dict[str, Any]]:
    root = Path(root).resolve()
    all_files = list(_walk_files(root))
    candidates = _component_candidates(root)
    directories = {p.resolve(): p for p in candidates if p.is_dir()}
    owned: dict[Path, list[Path]] = {p: [] for p in candidates}
    for file_path in all_files:
        cursor = file_path.parent.resolve()
        owner = None
        while cursor != root.parent:
            if cursor in directories:
                owner = directories[cursor]
                break
            if cursor == root:
                break
            cursor = cursor.parent
        if owner is not None:
            owned[owner].append(file_path)
        elif file_path in candidates:
            owned[file_path].append(file_path)
    results = []
    for logical, (kind, primary) in candidates.items():
        try:
            content = primary.read_text(encoding="utf-8", errors="replace")
        except OSError:
            content = ""
        metadata: dict[str, Any] = {}
        if primary.suffix.lower() == ".md":
            metadata, _ = _parse_frontmatter(content)
        elif primary.suffix.lower() == ".json":
            try:
                data = json.loads(content)
                if isinstance(data, dict):
                    metadata = data
            except (json.JSONDecodeError, UnicodeError):
                pass
        members = sorted(set(owned.get(logical, [primary]))) or [primary]
        hashes = []
        # Primary-file hashes identify duplicate source components. Supporting
        # files are inventoried by path and are not reread just to hash them.
        try:
            if primary.stat().st_size <= max_file_bytes:
                hashes.append((primary.relative_to(root).as_posix(), hashlib.sha256(primary.read_bytes()).hexdigest()))
        except OSError:
            pass
        digest = hashes[0][1] if hashes else hashlib.sha256(primary.relative_to(root).as_posix().encode()).hexdigest()
        description = metadata.get("description") or ""
        results.append({"id": _identifier(kind, logical, root, metadata), "type": kind, "name": str(metadata.get("name") or (logical.name if logical.is_dir() else logical.stem)), "path": logical.relative_to(root).as_posix(), "primary_file": primary.relative_to(root).as_posix(), "description": str(description), "metadata": {k: metadata[k] for k in ("name", "description", "author", "license", "repository", "repo", "version") if k in metadata}, "files": sorted(p.relative_to(root).as_posix() for p in members), "file_hashes": dict(hashes), "content_hash": digest, "source_repository": metadata.get("repository") or metadata.get("repo") or None, "license": metadata.get("license"), "supporting_files": max(0, len(members) - 1)})
    return sorted(results, key=lambda x: (x["type"], x["id"], x["path"]))
