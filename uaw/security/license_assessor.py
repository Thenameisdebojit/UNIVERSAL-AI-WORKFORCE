"""Licence evidence assessment without inheritance or legal conclusions."""
from __future__ import annotations


RECOGNIZED = {"MIT", "ISC", "0BSD", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "MPL-2.0", "GPL-2.0-only", "GPL-3.0-only", "LGPL-2.1-only", "LGPL-3.0-only", "AGPL-3.0-only", "CC0-1.0", "Unlicense", "EPL-2.0"}


def assess_license(record):
    license_record = record.get("license") or {}; provenance = record.get("provenance") or {}
    declaration = license_record.get("declaration") or provenance.get("license_declaration")
    alternate = provenance.get("license_declaration")
    direct_files = list(license_record.get("direct_files") or provenance.get("license_files") or [])
    ancestors = list(license_record.get("ancestor_candidates") or [])
    normalized = declaration.strip() if isinstance(declaration, str) else None
    conflicting = bool(normalized and alternate and normalized.casefold() != alternate.strip().casefold())
    recognized = normalized in RECOGNIZED if normalized else False
    if conflicting: state = "BLOCKED"
    elif recognized: state = "PASS"
    elif normalized: state = "REVIEW_REQUIRED"
    elif direct_files: state = "REVIEW_REQUIRED"
    else: state = "UNKNOWN"
    return {"state": state, "registry_status": license_record.get("status", "unknown"), "declaration": normalized, "recognized_identifier": recognized, "direct_license_files": sorted(set(direct_files)), "ancestor_candidates_not_inherited": sorted(set(ancestors)), "conflicting_declarations": conflicting, "reason": "Licence evidence is reported for review and is not a legal conclusion; ancestor candidates are never inherited."}
