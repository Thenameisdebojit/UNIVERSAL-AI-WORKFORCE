"""No-follow, bounded file-copy and tree verification helpers."""
from __future__ import annotations

import hashlib
import os
import shutil
import stat
from pathlib import Path, PurePosixPath

from registry.integrity import IntegrityError

from .exceptions import DestinationValidationError, TransactionError
from .destination_validator import is_reparse_point


def safe_relative(value):
    raw = str(value).replace("\\", "/")
    rel = PurePosixPath(raw)
    if not raw or rel.is_absolute() or (len(raw) > 1 and raw[1] == ":") or raw.startswith("//") or any(p in {"", ".", ".."} for p in rel.parts):
        raise IntegrityError(f"unsafe relative path: {value}")
    return rel


def safe_source_path(root: Path, relative: str):
    rel = safe_relative(relative)
    root = root.resolve(strict=True)
    cursor = root
    for part in rel.parts:
        cursor = cursor / part
        try: info = cursor.lstat()
        except OSError as exc: raise IntegrityError(f"missing or unreadable source file: {relative}") from exc
        if is_reparse_point(cursor, info): raise IntegrityError(f"source file path contains a symlink or junction: {relative}")
    resolved = cursor.resolve(strict=True)
    try: resolved.relative_to(root)
    except ValueError as exc: raise IntegrityError(f"source path escapes component root: {relative}") from exc
    mode = resolved.stat().st_mode
    if not stat.S_ISREG(mode): raise IntegrityError(f"source is not a regular file: {relative}")
    return resolved


def safe_source_directory(root: Path, relative: str):
    rel = safe_relative(relative)
    root = root.resolve(strict=True)
    cursor = root
    for part in rel.parts:
        cursor = cursor / part
        try: info = cursor.lstat()
        except OSError as exc: raise IntegrityError(f"missing or unreadable component directory: {relative}") from exc
        if is_reparse_point(cursor, info): raise IntegrityError(f"component root contains a symlink or junction: {relative}")
    resolved = cursor.resolve(strict=True)
    try: resolved.relative_to(root)
    except ValueError as exc: raise IntegrityError("component root escapes the registry") from exc
    if not resolved.is_dir(): raise IntegrityError("component physical root is not a directory")
    return resolved


def hash_file(path: Path, chunk_bytes=1024 * 1024):
    digest = hashlib.sha256(); size = 0
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(chunk_bytes)
            if not chunk: break
            size += len(chunk); digest.update(chunk)
    return size, digest.hexdigest()


def copy_verified(source: Path, destination: Path, expected, *, limits, progress=None):
    source_info = source.lstat()
    if is_reparse_point(source, source_info) or not stat.S_ISREG(source_info.st_mode):
        raise TransactionError(f"source changed to an unsafe file type: {source}")
    if source_info.st_size != expected["size"]: raise TransactionError(f"source size changed before copy: {source}")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try: descriptor = os.open(source, flags)
    except OSError as exc: raise TransactionError(f"cannot safely open source file: {source}: {exc}") from exc
    digest = hashlib.sha256(); copied = 0
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or opened.st_size != expected["size"]: raise TransactionError(f"source changed while opening: {source}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with os.fdopen(descriptor, "rb", closefd=False) as src, destination.open("xb") as dst:
            while True:
                chunk = src.read(limits.chunk_bytes)
                if not chunk: break
                copied += len(chunk)
                if copied > limits.max_file_bytes or copied > expected["size"]: raise TransactionError(f"source grew beyond the validated size: {source}")
                dst.write(chunk); digest.update(chunk)
            dst.flush(); os.fsync(dst.fileno())
    finally:
        os.close(descriptor)
    if copied != expected["size"] or digest.hexdigest() != expected["sha256"]: raise TransactionError(f"source bytes changed during copy: {source}")
    if progress: progress(copied, source)
    return {"size": copied, "sha256": digest.hexdigest()}


def verify_tree(root: Path, expected_files):
    expected = {str(item["path"]): item for item in expected_files}
    actual = {}
    if not root.is_dir(): raise TransactionError(f"staged installation is missing: {root}")
    for directory, dirs, names in os.walk(root, topdown=True, followlinks=False):
        base = Path(directory)
        for name in list(dirs):
            target = base / name
            if is_reparse_point(target): raise TransactionError(f"unexpected link in staged tree: {target}")
        for name in names:
            target = base / name; relative = target.relative_to(root).as_posix()
            if is_reparse_point(target): raise TransactionError(f"unexpected link in staged tree: {target}")
            size, digest = hash_file(target)
            actual[relative] = {"path": relative, "size": size, "sha256": digest}
    if set(actual) != set(expected): raise TransactionError("staged file set differs from the installation manifest")
    for relative, item in expected.items():
        if actual[relative]["size"] != item["size"] or actual[relative]["sha256"] != item["sha256"]:
            raise TransactionError(f"staged file verification failed: {relative}")
    return [actual[key] for key in sorted(actual)]


def remove_owned_tree(path: Path, owned_root: Path):
    path_abs = Path(os.path.abspath(path)); root_abs = Path(os.path.abspath(owned_root))
    try: path_abs.relative_to(root_abs)
    except ValueError as exc: raise DestinationValidationError("refusing cleanup outside the transaction-owned root") from exc
    if path_abs == root_abs: raise DestinationValidationError("refusing to remove the transaction root itself")
    from .destination_validator import _check_existing_components
    _check_existing_components(path_abs)
    if is_reparse_point(path_abs):
        raise DestinationValidationError("refusing to recursively remove a transaction path that became a link")
    if path_abs.exists(): shutil.rmtree(path_abs)
