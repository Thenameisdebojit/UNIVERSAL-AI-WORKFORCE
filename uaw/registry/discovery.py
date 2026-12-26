"""Discovery operations built on the existing Phase 2.1 search API."""
from collections import Counter

from registry.search import search as registry_search


def search(records, query="", *, category=None, author=None, source=None, platform=None, security_status=None):
    q = (query or "").casefold().strip()
    core_results = {r["component"]["id"]: r for r in registry_search(records, query)}
    selected = []
    for row in records:
        if (row.get("security") or {}).get("status", "UNVERIFIED") == "BLOCKED":
            continue
        prov = row.get("provenance") or {}
        compat = row.get("compatibility") or {}
        tags = row.get("tags") or (row.get("original_metadata") or {}).get("tags") or (row.get("original_metadata") or {}).get("keywords") or []
        if isinstance(tags, str): tags = [tags]
        extra_fields = {
            "author": prov.get("original_author") or "",
            "source": prov.get("source_repository") or "",
            "tags": " ".join(str(t) for t in tags) if isinstance(tags, list) else str(tags),
            "platform": " ".join(f"{k} {v.get('status', '')}" for k, v in compat.items() if isinstance(v, dict)),
        }
        if category and category.casefold() not in str(row.get("category", "")).casefold(): continue
        if security_status and security_status.casefold() != str((row.get("security") or {}).get("status", "UNVERIFIED")).casefold(): continue
        if author and author.casefold() not in str(extra_fields["author"]).casefold(): continue
        if source and source.casefold() not in str(extra_fields["source"]).casefold(): continue
        if platform and platform.casefold() not in str(extra_fields["platform"]).casefold(): continue
        result = core_results.get(row.get("id"))
        extra_matches = [name for name, value in extra_fields.items() if q and q in str(value).casefold()]
        if q and not result and not extra_matches: continue
        if result:
            result = {**result, "matching_reasons": list(dict.fromkeys(result["matching_reasons"] + extra_matches))}
        else:
            result = {"component": row, "score": 10 * len(extra_matches), "matching_reasons": extra_matches}
        selected.append(result)
    return sorted(selected, key=lambda item: (-item["score"], item["component"].get("id", "")))


def list_categories(records, category=None):
    return [r for r in records if (r.get("security") or {}).get("status", "UNVERIFIED") != "BLOCKED" and (category is None or str(r.get("type", "")).casefold() == category.casefold())]


def statistics(records):
    return {
        "total_components": len(records),
        "categories": dict(sorted(Counter(r.get("type", "unknown") for r in records).items())),
        "provenance": dict(sorted(Counter((r.get("provenance") or {}).get("verification_status", "unknown") for r in records).items())),
        "licences": dict(sorted(Counter((r.get("license") or {}).get("status", "unknown") for r in records).items())),
        "security": dict(sorted(Counter((r.get("security") or {}).get("status", "UNVERIFIED") for r in records).items())),
        "compatibility": {platform: dict(sorted(Counter((r.get("compatibility") or {}).get(platform, {}).get("status", "UNVERIFIED") for r in records).items())) for platform in sorted({p for r in records for p in (r.get("compatibility") or {})})},
    }
