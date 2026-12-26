"""Non-mutating destination proposals with traversal and collision checks."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path, PurePosixPath, PureWindowsPath


class DestinationError(ValueError): pass


def _safe_base(value):
    raw = str(value)
    if "\x00" in raw or any(part == ".." for part in PurePosixPath(raw.replace("\\", "/")).parts) or any(part == ".." for part in PureWindowsPath(raw).parts):
        raise DestinationError("destination contains an unsafe traversal segment")
    windows = PureWindowsPath(raw)
    parts = windows.parts[1:] if windows.drive else windows.parts
    if any(any(char in part for char in '<>"|?*') for part in parts):
        raise DestinationError("destination contains characters invalid on Windows")
    reserved = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}
    if any(part.endswith((".", " ")) or part.split(".", 1)[0].casefold() in reserved for part in parts):
        raise DestinationError("destination contains a reserved Windows name or trailing dot/space")
    try: return Path(raw).expanduser().resolve(strict=False)
    except (OSError, RuntimeError) as exc: raise DestinationError(f"destination cannot be resolved safely: {exc}") from exc


def component_destination(record, *, scope="user", project_root=".", roots=None, override=None):
    roots = roots or {}
    defaults = {
        "user": Path.home() / ".uaw" / "components",
        "project": Path(project_root) / ".uaw" / "components",
        "workspace": Path(project_root) / ".uaw" / "workspace-components",
        "runtime": Path(project_root) / ".uaw" / "runtimes" / str(record.get("type", "components")),
    }
    if scope not in defaults: raise DestinationError(f"unknown destination scope: {scope}")
    base = _safe_base(override if override is not None else roots.get(scope, defaults[scope]))
    ident = str(record.get("id", ""))
    if not ident: raise DestinationError("component ID is required to plan a destination")
    label = re.sub(r"[^A-Za-z0-9._-]+", "-", str(record.get("name") or record.get("type") or "component")).strip(".-") or "component"
    leaf = f"{label[:48]}-{hashlib.sha256(ident.encode()).hexdigest()[:12]}"
    try: proposed = (base / leaf).resolve(strict=False)
    except (OSError, RuntimeError) as exc: raise DestinationError(f"proposed destination cannot be resolved safely: {exc}") from exc
    try: proposed.relative_to(base)
    except ValueError as exc: raise DestinationError("proposed destination escapes its configured root") from exc
    return {"scope": scope, "base": str(base), "path": str(proposed), "component_id": ident, "exists": proposed.exists(), "will_create": False}


def destination_collisions(destinations):
    groups = {}
    for item in destinations:
        key = str(Path(item["path"]).resolve(strict=False)).casefold()
        groups.setdefault(key, {"path": item["path"], "component_ids": set()})["component_ids"].add(item["component_id"])
    return [{"path": item["path"], "component_ids": sorted(item["component_ids"])} for _, item in sorted(groups.items()) if len(item["component_ids"]) > 1]
