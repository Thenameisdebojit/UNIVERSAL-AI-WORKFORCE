"""Indexed, deterministic physical component candidate resolution."""
from __future__ import annotations

from collections import defaultdict

from .versions import assess_version


def _platform_support(record, target):
    if not target: return "UNKNOWN"
    metadata = record.get("original_metadata") or {}
    raw = metadata.get("platforms", metadata.get("supported_platforms", metadata.get("platform", metadata.get("os"))))
    if raw is None: return "UNKNOWN"
    values = [part.strip() for part in raw.split(",")] if isinstance(raw, str) else [key for key, supported in raw.items() if supported] if isinstance(raw, dict) else raw if isinstance(raw, list) else []
    values = {str(x).casefold() for x in values}
    aliases = {"windows": {"windows", "win", "win32", "win64"}, "linux": {"linux"}, "macos": {"macos", "mac os", "darwin", "osx"}}
    if values & {"all", "any", "cross-platform", "cross_platform"}: return "SUPPORTED"
    return "SUPPORTED" if values & aliases.get(target, {target}) else "INCOMPATIBLE"


class ComponentResolver:
    def __init__(self, records, integrity_check=None):
        self.by_id = {}
        self.by_logical = defaultdict(list)
        self.by_name = defaultdict(list)
        self.by_category = defaultdict(list)
        self.integrity_check = integrity_check or (lambda row: None)
        for row in records:
            self.by_id[row.get("id")] = row
            self.by_logical[row.get("logical_id")].append(row)
            self.by_name[str(row.get("name", "")).casefold()].append(row)
            self.by_category[str(row.get("category", "")).casefold()].append(row)
        for index in (self.by_logical, self.by_name, self.by_category):
            for key in index: index[key].sort(key=lambda row: row.get("id", ""))

    def candidates(self, selector, *, category=None, source_preference=None, platform=None, constraint=None):
        if selector in self.by_id: matches = [self.by_id[selector]]
        else:
            matches = list(self.by_logical.get(selector, []))
            matches.extend(row for row in self.by_name.get(str(selector).casefold(), []) if row not in matches)
        if category: matches = [r for r in matches if str(r.get("type", "")).casefold() == category.casefold() or str(r.get("category", "")).casefold() == category.casefold()]
        assessed = []
        for row in matches:
            version = assess_version(row.get("version"), constraint)
            source = (row.get("provenance") or {}).get("source_repository")
            preferred = bool(source_preference and source and source.casefold() == source_preference.casefold())
            compatibility = _platform_support(row, platform)
            prov = (row.get("provenance") or {}).get("verification_status", "unknown")
            integrity = self.integrity_check(row)
            integrity_ok = integrity is True or (isinstance(integrity, dict) and integrity.get("valid") is True)
            state = (row.get("security") or {}).get("status", "UNVERIFIED")
            quality = (int(preferred), int(version["status"] == "known"), {"SUPPORTED": 2, "UNKNOWN": 0, "INCOMPATIBLE": -2}[compatibility], {"verified": 2, "partially_verified": 1, "unknown": 0, "unverified": 0}.get(prov, 0), int(integrity_ok), {"TRUSTED": 4, "MANUALLY_REVIEWED": 3, "STATIC_REVIEWED": 2, "UNVERIFIED": 1, "BLOCKED": -2}.get(state, 0))
            assessed.append({"component_id": row.get("id"), "logical_id": row.get("logical_id"), "name": row.get("name"), "version": version, "source_repository": source, "platform_status": compatibility, "provenance_status": prov, "integrity": integrity or {"valid": False, "status": "not_checked"}, "security_status": state, "quality": quality, "component": row})
        return sorted(assessed, key=lambda x: (tuple(-v for v in x["quality"]), x["component_id"] or ""))

    def resolve(self, selector, *, category=None, source_preference=None, platform=None, constraint=None, selected_id=None):
        candidates = self.candidates(selector, category=category, source_preference=source_preference, platform=platform, constraint=constraint)
        version_candidates = list(candidates)
        if constraint:
            matching = [c for c in candidates if c["version"]["status"] == "known"]
            unknown = [c for c in candidates if c["version"]["status"] == "unknown"]
            if matching: candidates = matching
            elif unknown: candidates = unknown
            elif candidates: return {"status": "not_found", "selector": selector, "candidates": [], "version_candidates": version_candidates, "selection_reason": "no known version satisfies the requested constraint"}
        if selected_id:
            candidates = [c for c in candidates if c["component_id"] == selected_id]
            if not candidates: return {"status": "not_found", "selector": selector, "candidates": [], "version_candidates": version_candidates}
            return {"status": "resolved", "selected": candidates[0], "selection_reason": "explicit physical component selection", "candidates": candidates}
        if not candidates: return {"status": "not_found", "selector": selector, "candidates": []}
        exact = [c for c in candidates if c["component_id"] == selector]
        if exact: return {"status": "resolved", "selected": exact[0], "version_status": exact[0]["version"]["status"], "selection_reason": "exact physical component ID", "candidates": candidates}
        best = candidates[0]["quality"]
        tied = [c for c in candidates if c["quality"] == best]
        version_status = "multiple_valid" if len({c["version"]["version"] for c in candidates if c["version"]["status"] == "known"}) > 1 else None
        if len(tied) > 1: return {"status": "ambiguous", "selector": selector, "candidates": candidates, "version_status": version_status, "selection_reason": "multiple physical candidates have equal evidence"}
        return {"status": "resolved", "selected": candidates[0], "version_status": version_status or candidates[0]["version"]["status"], "selection_reason": "highest evidence rank; candidate order is deterministic", "candidates": candidates}
