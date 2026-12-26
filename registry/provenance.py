"""Provenance extraction based on direct component metadata only."""
from __future__ import annotations

from pathlib import Path

from .metadata import provenance_status


def extract_provenance(source: dict, repository_root: Path) -> dict:
    meta = source.get("metadata") or {}
    source_repo = source.get("source_repository") or meta.get("repository") or meta.get("repo")
    if not isinstance(source_repo, str):
        source_repo = None
    author = meta.get("author") if isinstance(meta.get("author"), str) else None
    direct_licenses = [p for p in source.get("files", []) if Path(p).name.casefold().startswith(("license", "licence", "copying", "notice"))]
    lic = source.get("license") or meta.get("license")
    if not isinstance(lic, str):
        lic = None
    attribution = meta.get("attribution") if isinstance(meta.get("attribution"), str) else None
    status = provenance_status(source_repo, None, author, lic, direct_licenses)
    return {
        "source_repository": source_repo,
        "source_path": source.get("primary_file"),
        "original_author": author,
        "source_commit": None,
        "license_declaration": lic,
        "license_files": direct_licenses,
        "attribution": attribution,
        "import_origin": source.get("provenance"),
        "verification_status": status,
    }
