"""Deterministic, planning-only installation assessment."""
from pathlib import Path, PurePosixPath

from registry.integrity import IntegrityError, verify_component_integrity
from registry.dependency_resolver import resolve_dependencies

from .component_resolver import ComponentResolver, _platform_support
from .dependency_graph import build_dependency_graph
from .destinations import DestinationError, component_destination, destination_collisions
from .destination_validator import is_reparse_point
from .manifest import explain, manifest
from .versions import assess_version
from uaw.security.assessment import assess_component
from uaw.security.provenance import safe_source_url
from uaw.security.scanner import SecurityScanner


def _integrity(root: Path, record: dict):
    physical, integrity = record.get("physical") or {}, record.get("integrity") or {}
    relative = physical.get("path")
    if not isinstance(relative, str): return {"valid": False, "error": "component physical path is missing"}
    rel = PurePosixPath(relative.replace("\\", "/"))
    if rel.is_absolute() or any(part == ".." for part in rel.parts): return {"valid": False, "error": "unsafe component path"}
    source = root.joinpath(*rel.parts)
    try:
        cursor = root
        for part in rel.parts:
            cursor /= part
            if is_reparse_point(cursor): return {"valid": False, "error": "component path contains a symlink or junction"}
        source.resolve(strict=True).relative_to(root.resolve(strict=True))
        if source.is_dir(): tree_root, files = source, None
        else:
            primary = physical.get("primary_file")
            if not isinstance(primary, str): return {"valid": False, "error": "primary file path is missing"}
            posix = PurePosixPath(primary.replace("\\", "/"))
            if posix.is_absolute() or any(part == ".." for part in posix.parts): return {"valid": False, "error": "unsafe primary file path"}
            path = root.joinpath(*posix.parts)
            cursor = root
            for part in posix.parts:
                cursor /= part
                if is_reparse_point(cursor): return {"valid": False, "error": "primary file path contains a symlink or junction"}
            path.resolve(strict=True).relative_to(root.resolve(strict=True))
            tree_root, files = path.parent, [item.get("path") for item in integrity.get("files", [])]
        return verify_component_integrity(tree_root, {**integrity, "component_id": record.get("id")}, files)
    except (OSError, ValueError, IntegrityError) as exc:
        return {"valid": False, "error": str(exc)}


def _candidate_view(candidate):
    return {key: safe_source_url(value) if key == "source_repository" else value for key, value in candidate.items() if key != "component"}


def create_plan(records, selector, repository_root, *, registry_version=None, target_platform=None, include_optional=False, destination=None, scope="user", source_preference=None, category=None, version_constraint=None, selected_id=None, destination_roots=None):
    root = Path(repository_root).resolve()
    integrity_cache = {}

    def check(row):
        ident = row.get("id")
        if ident not in integrity_cache: integrity_cache[ident] = _integrity(root, row)
        return integrity_cache[ident]

    resolver = ComponentResolver(records, integrity_check=check)
    scanner = SecurityScanner(root)
    resolution = resolver.resolve(selector, category=category, source_preference=source_preference, platform=target_platform, constraint=version_constraint, selected_id=selected_id)
    request = {"selector": selector, "category": category, "version_constraint": version_constraint, "source_preference": source_preference}
    if resolution["status"] != "resolved":
        candidate_ids = [c.get("component_id") for c in resolution.get("candidates", resolution.get("version_candidates", []))]
        root_conflicts = []
        if resolution["status"] == "ambiguous":
            root_conflicts.append({"conflict_id": "resolution-ambiguity:" + ":".join(sorted(filter(None, candidate_ids))), "affected_component_ids": sorted(filter(None, candidate_ids)), "category": "ambiguous_component", "severity": "high", "explanation": "Multiple equally ranked physical component candidates remain.", "suggested_resolution": "Specify --select with one physical component ID."})
        elif resolution.get("version_candidates"):
            invalid = all(c.get("version", {}).get("status") == "invalid" for c in resolution["version_candidates"])
            root_conflicts.append({"conflict_id": "resolution-version:" + ":".join(sorted(filter(None, candidate_ids))), "affected_component_ids": sorted(filter(None, candidate_ids)), "category": "invalid_version" if invalid else "incompatible_version", "severity": "high", "explanation": "Candidate versions are invalid." if invalid else "No candidate has a known version that satisfies the requested constraint.", "suggested_resolution": "Review candidate version evidence or change the constraint."})
        message = root_conflicts[0]["explanation"] if root_conflicts else "Requested component could not be found."
        payload = {"registry_version": registry_version, "requested_component": request, "target_platform": target_platform, "resolution": {"status": resolution["status"], "version_status": resolution.get("version_status"), "selection_reason": resolution.get("selection_reason"), "candidates": [_candidate_view(c) for c in resolution.get("candidates", resolution.get("version_candidates", []))]}, "dependencies": [], "dependency_graph": {"nodes": [], "edges": [], "conflicts": root_conflicts}, "conflicts": root_conflicts, "compatibility": {"target_status": "UNKNOWN", "evidence": []}, "security_assessment": {}, "components": [], "destinations": [], "operations": [], "eligibility": {"discoverable": False, "inert_installation": False, "execution": False}, "status": "blocked", "blockers": [message], "warnings": []}
        result = manifest(payload); result["explanation"] = explain(result); return result
    selected = resolution["selected"]["component"]
    graph = build_dependency_graph(selected, resolver, platform=target_platform, include_optional=include_optional, source_preference=source_preference)
    conflicts = list(graph["conflicts"])
    components, destinations, operations, blockers, warnings = [], [], [], [], list(graph["warnings"])
    assessments = {}
    node_records = {node["component_id"]: resolver.by_id[node["component_id"]] for node in graph["nodes"]}
    for ident in sorted(node_records):
        row = node_records[ident]
        integrity = check(row)
        assessment = assess_component(row, root, scanner=scanner, integrity=integrity, target_os=target_platform)
        assessments[ident] = assessment
        security = assessment["security"]
        os_state = assessment["compatibility"]["operating_system"]["state"]
        platform_state = {"PASS": "SUPPORTED", "BLOCKED": "INCOMPATIBLE"}.get(os_state, "UNKNOWN")
        if not integrity.get("valid"):
            conflicts.append({"conflict_id": f"integrity:{ident}", "affected_component_ids": [ident], "category": "integrity_failure", "severity": "critical", "explanation": integrity.get("error") or "Component integrity does not match its registry manifest.", "suggested_resolution": "Review the source tree and registry manifest before planning again."})
        if platform_state == "INCOMPATIBLE":
            conflicts.append({"conflict_id": f"platform:{ident}:{target_platform}", "affected_component_ids": [ident], "category": "platform_incompatible", "severity": "high", "explanation": f"Component declares no support for {target_platform}.", "suggested_resolution": "Choose a component that declares support for the target platform."})
        elif platform_state == "UNKNOWN":
            warnings.append({"component_id": ident, "category": "platform_unknown", "explanation": f"No explicit Windows/Linux/macOS support declaration was found for {target_platform or 'the target'}; static AI-platform evidence is not OS proof."})
        if row.get("version") is None:
            warnings.append({"component_id": ident, "category": "version_unknown", "explanation": "Component version is unknown; no version has been inferred."})
        elif assess_version(row.get("version"))["status"] == "invalid":
            warnings.append({"component_id": ident, "category": "version_invalid", "explanation": "Component version metadata is present but not recognized; it has not been normalized or replaced."})
        try:
            dest = component_destination(row, scope=scope, project_root=root, roots=destination_roots, override=destination if ident == selected["id"] else None)
            destinations.append(dest)
            if dest.get("exists"):
                conflicts.append({"conflict_id": f"destination-exists:{ident}", "affected_component_ids": [ident], "category": "destination_exists", "severity": "high", "explanation": "The proposed destination already exists and may contain unrelated data.", "suggested_resolution": "Choose a new destination or resolve the existing target during a future installation phase."})
        except DestinationError as exc:
            conflicts.append({"conflict_id": f"destination:{ident}", "affected_component_ids": [ident], "category": "invalid_destination", "severity": "critical", "explanation": str(exc), "suggested_resolution": "Choose a safe destination root."})
            dest = {"component_id": ident, "path": None, "scope": scope, "will_create": False}
        components.append({"id": ident, "name": row.get("name"), "logical_id": row.get("logical_id"), "version": row.get("version"), "version_assessment": assess_version(row.get("version")), "integrity": integrity, "security": security, "compatibility": assessment["compatibility"], "static_findings": assessment["findings"], "provenance": assessment["provenance"], "licence": assessment["licence"], "platform_status": platform_state, "source_repository": assessment["provenance"]["evidence"].get("source_repository")})
        operations.append({"operation_type": "inert_file_copy_proposal", "component_id": ident, "source_files": sorted((row.get("physical") or {}).get("files", [])), "destination": dest.get("path"), "performed": False})
        if not security["decisions"]["discovery"]["allowed"]: blockers.append(f"{ident}: component is blocked by security policy.")
        if not security["decisions"]["inert_file_installation"]["allowed"]: blockers.append(f"{ident}: security policy does not permit inert-file installation: {security['decisions']['inert_file_installation']['reason']}.")
    for collision in destination_collisions([d for d in destinations if d.get("path")]):
        conflicts.append({"conflict_id": "destination-collision:" + ":".join(collision["component_ids"]), "affected_component_ids": collision["component_ids"], "category": "destination_collision", "severity": "high", "explanation": "Multiple components propose the same destination.", "suggested_resolution": "Choose distinct destination roots.", "detail": collision})
    conflicts = sorted(conflicts, key=lambda item: item["conflict_id"])
    blockers.extend(conflict["explanation"] for conflict in conflicts)
    selected_assessment = assessments[selected["id"]]
    static = {name: evidence.get("registry_status", "UNVERIFIED") for name, evidence in selected_assessment["compatibility"]["ai_platforms"].items()}
    if any(value in {"UNVERIFIED", "PARTIALLY_SUPPORTED"} for value in static.values()):
        warnings.append({"component_id": selected["id"], "category": "static_compatibility_uncertain", "explanation": "Existing AI-platform compatibility evidence is static and does not prove runtime behavior."})
    root_constraint_unknown = bool(version_constraint and resolution["selected"]["version"]["status"] == "unknown")
    if root_constraint_unknown: warnings.append({"component_id": selected["id"], "category": "unknown_version", "constraint": version_constraint, "explanation": f"Requested component version is unknown; constraint {version_constraint!r} could not be proven."})
    unknown_constrained_versions = root_constraint_unknown or any(w.get("category") == "unknown_version" and w.get("constraint") for w in warnings)
    eligibility = {"discoverable": all(c["security"]["decisions"]["discovery"]["allowed"] for c in components), "inert_installation": bool(components) and all(c["security"]["decisions"]["inert_file_installation"]["allowed"] for c in components) and not conflicts and not unknown_constrained_versions, "execution": bool(components) and all(c["security"]["decisions"]["executable_activation"]["allowed"] for c in components) and not conflicts and not unknown_constrained_versions}
    status = "blocked" if blockers else "conditional" if warnings else "approved"
    legacy_dependencies = resolve_dependencies(records, roots=[selected["id"]], platform=target_platform)
    static_evidence = selected_assessment["compatibility"]["ai_platforms"]
    payload = {"registry_version": registry_version, "requested_component": {**request, "id": selected["id"], "name": selected.get("name")}, "target_platform": target_platform, "resolution": {"status": "resolved", "version_status": resolution.get("version_status") or resolution["selected"]["version"]["status"], "selected_component_id": selected["id"], "selection_reason": resolution["selection_reason"], "version": resolution["selected"]["version"], "candidates": [_candidate_view(c) for c in resolution["candidates"]]}, "component": selected["id"], "name": selected.get("name"), "components": components, "dependencies": graph["edges"], "legacy_dependency_resolution": legacy_dependencies, "dependency_graph": graph, "conflicts": conflicts, "compatibility": selected_assessment["compatibility"], "security_assessment": {"components": [{"component_id": c["id"], **c["security"]} for c in components]}, "destinations": destinations, "destination": destinations[0]["path"] if destinations else destination, "operations": operations, "actions_performed": [], "discoverable": eligibility["discoverable"], "eligible_for_inert_file_installation": eligibility["inert_installation"], "eligible_for_execution": eligibility["execution"], "eligibility": eligibility, "status": status, "blockers": sorted(set(blockers)), "warnings": sorted(warnings, key=lambda item: (item.get("component_id", ""), item.get("category", ""), item.get("explanation", "")))}
    result = manifest(payload); result["explanation"] = explain(result); return result


def plan(records, component, repository_root, destination=None, platform=None, **options):
    """Phase 3.1 backward-compatible alias returning the richer manifest."""
    os_platforms = {"windows", "linux", "macos"}
    result = create_plan(records, component, repository_root, target_platform=platform if platform in os_platforms else None, destination=destination, **options)
    if result.get("resolution", {}).get("status") == "resolved":
        result["dependencies"] = result.pop("legacy_dependency_resolution", result.get("dependencies", []))
    payload = {k: v for k, v in result.items() if k not in {"plan_id", "explanation"}}
    result = manifest(payload); result["explanation"] = explain(result)
    if platform and platform not in os_platforms:
        selected = next((row for row in records if row.get("id") == result.get("component")), None)
        compatibility = (selected or {}).get("compatibility", {}).get(platform, {"platform": platform, "status": "UNVERIFIED", "evidence": [], "reason": "no matching compatibility record"})
        result["compatibility"] = compatibility
        if compatibility.get("status") in {"UNVERIFIED", "INCOMPATIBLE"}:
            result["blockers"] = sorted(set(result.get("blockers", []) + [f"platform compatibility is {compatibility.get('status')}"]))
            result["status"] = "blocked"
            result["eligibility"]["inert_installation"] = False
            result["eligible_for_inert_file_installation"] = False
            result["eligibility"]["execution"] = False
            result["eligible_for_execution"] = False
        payload = {k: v for k, v in result.items() if k not in {"plan_id", "explanation"}}
        result = manifest(payload)
        result["explanation"] = explain(result)
    return result
