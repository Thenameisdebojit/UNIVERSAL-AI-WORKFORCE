"""Metadata normalization helpers; all unknown source facts remain explicit."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path


def physical_id(kind: str, path: str) -> str:
    normalized = Path(path).as_posix().strip("/")
    slug = re.sub(r"[^a-z0-9]+", "-", Path(normalized).stem.casefold()).strip("-") or "component"
    suffix = hashlib.sha256(f"{kind}\0{normalized}".encode()).hexdigest()[:12]
    return f"uaw:{kind}:{slug}:{suffix}"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def category_for(record: dict) -> str:
    parts = Path(record["path"]).parts
    kind = record["type"]
    directories = parts[:-1]
    roots = [i for i, part in enumerate(directories) if part.casefold() == kind]
    if not roots:
        return "uncategorized"
    start = roots[-1] + 1
    if start < len(directories) and directories[start].casefold() == kind:
        start += 1
    return directories[start].casefold() if start < len(directories) else "uncategorized"


def provenance_status(source_repo, source_commit, author, license_value, direct_license_files) -> str:
    facts = (source_repo, source_commit, author, license_value)
    if all(facts) and direct_license_files:
        return "verified"
    if any(facts) or direct_license_files:
        return "partially_verified"
    return "unknown"
