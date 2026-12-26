"""Conservative update detection using physical/logical registry identity."""
from __future__ import annotations

from uaw.installer.component_resolver import ComponentResolver
from uaw.installer.versions import Version
from uaw.security.provenance import safe_source_url


def _compare(left, right):
    if left is None or right is None: return None
    try:
        a, b = Version.parse(left), Version.parse(right)
    except (ValueError, TypeError): return None
    return (b > a) - (b < a)


def detect_installation_update(installation, records):
    current = installation.get("installed_version")
    logical = installation.get("logical_component_id")
    if not logical:
        matching = [row for row in records if row.get("id") == installation.get("component_id")]
        if len(matching) != 1:
            return {"installation_id": installation["installation_id"], "status": "COMPONENT_UNAVAILABLE", "candidate": None, "reason": "installed physical component cannot be uniquely resolved"}
        logical = matching[0].get("logical_id")
    if not logical:
        return {"installation_id": installation["installation_id"], "status": "COMPONENT_UNAVAILABLE", "candidate": None, "reason": "installed component has no logical identity for safe candidate comparison"}
    resolver = ComponentResolver(records)
    candidates = resolver.candidates(logical)
    if not candidates:
        return {"installation_id": installation["installation_id"], "status": "COMPONENT_UNAVAILABLE", "candidate": None, "reason": "no registry record shares the installed logical identity"}
    if current is None:
        return {"installation_id": installation["installation_id"], "status": "VERSION_UNKNOWN", "candidate_ids": [item["component_id"] for item in candidates], "candidate": None, "reason": "installed version is unknown; no version ordering was inferred"}
    try: installed_version = Version.parse(current)
    except (ValueError, TypeError):
        return {"installation_id": installation["installation_id"], "status": "VERSION_UNKNOWN", "candidate_ids": [item["component_id"] for item in candidates], "candidate": None, "reason": "installed version is invalid or unsupported"}
    comparable = []
    invalid_candidates = []
    for value in candidates:
        version = value.get("version", {}).get("version")
        try: parsed = Version.parse(version)
        except (ValueError, TypeError):
            if value["component_id"] != installation.get("component_id"): invalid_candidates.append(value["component_id"])
            continue
        if value["component_id"] == installation.get("component_id") and parsed == installed_version: continue
        comparable.append((parsed, value))
    if not comparable:
        if invalid_candidates:
            return {"installation_id": installation["installation_id"], "status": "VERSION_UNKNOWN", "candidate_ids": sorted(invalid_candidates), "candidate": None, "reason": "alternate registry candidate version is invalid or unsupported"}
        return {"installation_id": installation["installation_id"], "status": "UP_TO_DATE", "candidate": None, "reason": "no comparable alternate version is available"}
    newest = max(item[0] for item in comparable)
    top = [value for version, value in comparable if version == newest]
    if len(top) != 1:
        return {"installation_id": installation["installation_id"], "status": "CONFLICTED", "candidate_ids": sorted(item["component_id"] for item in top), "candidate": None, "reason": "multiple physical registry candidates have the same newest version"}
    candidate = top[0]
    comparison = (newest > installed_version) - (newest < installed_version)
    status = "UPDATE_AVAILABLE" if comparison > 0 else "DOWNGRADE_AVAILABLE" if comparison < 0 else "UP_TO_DATE"
    summary = {key: value for key, value in candidate.items() if key != "component"}
    summary["source_repository"] = safe_source_url(summary.get("source_repository"))
    return {"installation_id": installation["installation_id"], "status": status, "candidate": summary, "candidate_record": candidate["component"], "reason": "candidate selected by logical identity and parsed version; physical candidate is unique"}


def detect_updates(repository, records, *, scope=None, platform=None, category=None):
    results = []
    for installation in repository.list_installations(scope=scope, platform=platform, category=category, status="ACTIVE"):
        result = detect_installation_update(installation, records)
        result.pop("candidate_record", None)
        result.update({"component_id": installation["component_id"], "component_name": installation["component_name"], "installed_version": installation["installed_version"], "destination_path": installation["destination_path"]})
        results.append(result)
    return sorted(results, key=lambda item: item["installation_id"])

