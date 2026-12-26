"""Validate planned destinations without creating or following reparse points."""
from __future__ import annotations

import os
import stat
from pathlib import Path

from .exceptions import DestinationValidationError


def is_reparse_point(path: Path, info=None):
    path = Path(path)
    if path.is_symlink(): return True
    junction = getattr(path, "is_junction", None)
    if junction and junction(): return True
    if os.name == "nt":
        try: info = info or path.lstat()
        except OSError: return False
        flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
        return bool(getattr(info, "st_file_attributes", 0) & flag)
    return False


def _check_existing_components(path: Path):
    absolute = Path(os.path.abspath(path))
    cursor = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        cursor = cursor / part
        try:
            info = cursor.lstat()
        except FileNotFoundError:
            continue
        except OSError as exc:
            raise DestinationValidationError(f"cannot inspect destination component {cursor}: {exc}") from exc
        if is_reparse_point(cursor, info):
            raise DestinationValidationError(f"destination contains a symlink or junction: {cursor}")
        if cursor != absolute and not stat.S_ISDIR(info.st_mode):
            raise DestinationValidationError(f"destination parent is not a directory: {cursor}")


def validate_destination(base, destination):
    base = Path(base).expanduser()
    destination = Path(destination).expanduser()
    if not base.is_absolute() or not destination.is_absolute():
        raise DestinationValidationError("destination paths must be absolute after planning")
    if any(part == ".." for part in base.parts + destination.parts):
        raise DestinationValidationError("destination path contains traversal")
    _check_existing_components(Path(os.path.abspath(base)))
    _check_existing_components(Path(os.path.abspath(destination)))
    try:
        base = base.resolve(strict=False)
        destination = destination.resolve(strict=False)
        destination.relative_to(base)
    except (OSError, RuntimeError, ValueError) as exc:
        raise DestinationValidationError("destination escapes its selected base or cannot be canonicalized") from exc
    _check_existing_components(base)
    _check_existing_components(destination)
    if destination.exists() and not destination.is_dir():
        raise DestinationValidationError("installation destination exists and is not a directory")
    return {"base": base, "path": destination, "exists": destination.exists()}
