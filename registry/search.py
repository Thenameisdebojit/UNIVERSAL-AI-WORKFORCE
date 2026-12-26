"""Local ranked search over canonical component records."""
from __future__ import annotations


def search(records: list[dict], query: str = "", **filters) -> list[dict]:
    q = query.casefold().strip()
    results = []
    for row in records:
        fields = {
            "name": row.get("name", ""), "description": row.get("description", ""),
            "type": row.get("type", ""), "category": row.get("category", ""),
            "source_repository": row.get("provenance", {}).get("source_repository") or "",
            "compatibility": " ".join(v["status"] for v in row.get("compatibility", {}).values()),
            "license_status": row.get("license", {}).get("status", ""),
            "security_status": row.get("security", {}).get("status", ""),
        }
        if any(str(filters[k]).casefold() not in str(fields.get(k, "")).casefold() for k in filters if filters[k] is not None):
            continue
        matches = [key for key, value in fields.items() if q and q in str(value).casefold()]
        if q and not matches:
            continue
        score = (100 if q and row["name"].casefold() == q else 80 if q and row["name"].casefold().startswith(q) else 50 if "name" in matches else 10 * len(matches))
        results.append({"component": row, "score": score, "matching_reasons": matches or ["filter match"]})
    return sorted(results, key=lambda r: (-r["score"], r["component"]["id"]))
