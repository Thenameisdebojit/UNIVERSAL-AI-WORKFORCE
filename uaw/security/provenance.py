"""Evidence-only provenance summary; performs no network lookups."""
from __future__ import annotations

from urllib.parse import urlsplit, urlunsplit


def safe_source_url(value):
    if not isinstance(value, str): return value
    try:
        parts = urlsplit(value)
        if not parts.scheme or not parts.netloc: return value
        host = parts.hostname or ""
        if parts.port: host += f":{parts.port}"
        return urlunsplit((parts.scheme, host, parts.path, "[REDACTED]" if parts.query else "", ""))
    except ValueError: return "[URL REDACTED: malformed source URL]"


def assess_provenance(record, integrity):
    source = record.get("provenance") or {}; identity = record.get("upstream_identity") or {}
    repository = source.get("source_repository") or identity.get("repository")
    author = source.get("original_author") or identity.get("author")
    commit = source.get("source_commit") or identity.get("commit")
    status = source.get("verification_status", "unknown")
    evidence = {"source_repository": safe_source_url(repository), "author": author, "commit": commit, "version": record.get("version"), "import_origin": source.get("import_origin"), "integrity_verified": integrity.get("valid") is True}
    missing = [name for name, value in (("source repository", repository), ("publisher/author", author), ("source commit", commit), ("version", record.get("version"))) if not value]
    if not integrity.get("valid"): state = "REVIEW_REQUIRED"
    elif status == "verified" and repository and author and commit: state = "PASS"
    elif status in {"unknown", "unverified", None}: state = "UNKNOWN"
    else: state = "REVIEW_REQUIRED"
    return {"state": state, "registry_status": status, "evidence": evidence, "missing_information": missing, "reason": "Source identity fields are registry evidence only; repository URLs are not independently authenticated."}
