"""Read-only deterministic update planning."""
from __future__ import annotations

from pathlib import Path, PurePosixPath

from uaw.installer.component_resolver import ComponentResolver
from uaw.installer.dependency_graph import build_dependency_graph
from uaw.installer.destination_validator import validate_destination
from uaw.installer.filesystem import safe_relative
from uaw.installer.integrity_verifier import source_tree
from uaw.installer.compatibility_checker import AI_ALIASES
from uaw.security.assessment import assess_component

from ..inventory.verification import verify_installation
from .detector import detect_installation_update
from .models import plan_id


def _dependency_order(graph):
    nodes = {item["component_id"] for item in graph.get("nodes", [])}
    deps = {item: set() for item in nodes}
    for edge in graph.get("edges", []): deps.setdefault(edge["from"], set()).add(edge["to"])
    order, temporary, permanent = [], set(), set()
    cycle = False
    def visit(node):
        nonlocal cycle
        if node in permanent: return
        if node in temporary: cycle = True; return
        temporary.add(node)
        for child in sorted(deps.get(node, ())): visit(child)
        temporary.remove(node); permanent.add(node); order.append(node)
    for node in sorted(nodes): visit(node)
    # Edges point from a component to its dependency. DFS appends dependencies
    # before their dependants, which is the execution order we need.
    return order, cycle


def build_update_plan(repository, records, repository_root, installation_id, *, include_optional=False, planned_targets=None):
    installation = repository.get_installation(installation_id)
    if not installation: return {"installation_id": installation_id, "status": "blocked", "eligible": False, "blockers": ["installation not found"]}
    detection = detect_installation_update(installation, records)
    candidate = detection.get("candidate_record")
    blockers, warnings = [], []
    ownership = verify_installation(repository, installation_id, persist=False)
    if ownership.get("status") != "HEALTHY": blockers.append(f"current installation ownership is {ownership.get('status')}; updates require a completely healthy, tracked destination")
    if detection["status"] != "UPDATE_AVAILABLE": blockers.append(f"update detection status is {detection['status']}: {detection.get('reason')}")
    current_records = [item for item in records if item.get("id") == installation["component_id"]]
    current = current_records[0] if len(current_records) == 1 else None
    if current is None: blockers.append("installed physical registry record is unavailable or ambiguous")
    if candidate is None: candidate = current
    if candidate is None:
        payload = {"installation_id": installation_id, "detection": {key: value for key, value in detection.items() if key != "candidate_record"}, "eligible": False, "blockers": blockers, "warnings": warnings}
        return {**payload, "plan_id": plan_id(payload), "status": "blocked"}
    try:
        destination = Path(installation["destination_path"])
        validate_destination(destination.parent, destination)
        root, target_files, integrity = source_tree(repository_root, candidate)
        source_by_path = {item["path"]: item for item in target_files}
        old_by_path = {item["relative_path"]: item for item in installation["files"]}
        actual_status = {item["relative_path"]: item["status"] for item in ownership.get("files", [])}
        comparison = []
        for name in sorted(set(old_by_path) | set(source_by_path)):
            old, new = old_by_path.get(name), source_by_path.get(name)
            current_state = actual_status.get(name)
            if current_state == "CONFLICTED": state = "CONFLICTED"
            elif current_state in {"UNVERIFIABLE", "MISSING"}: state = "UNVERIFIABLE"
            elif current_state == "MODIFIED": state = "CONFLICTED"
            elif old is None: state = "ADDED"
            elif new is None: state = "REMOVED"
            elif old["sha256"] == new["sha256"] and old["file_size"] == new["size"]: state = "UNCHANGED"
            else: state = "MODIFIED"
            comparison.append({"relative_path": name, "status": state, "current_ownership_status": current_state, "old_size": old.get("file_size") if old else None, "old_sha256": old.get("sha256") if old else None, "new_size": new.get("size") if new else None, "new_sha256": new.get("sha256") if new else None})
        for unexpected in ownership.get("untracked_files", []):
            comparison.append({"relative_path": unexpected.get("path"), "status": "CONFLICTED", "current_ownership_status": "UNTRACKED", "reason": "untracked content is preserved and blocks update"})
        target = installation.get("target_platform")
        target_os = target if target in {"windows", "linux", "macos"} else None
        target_ai = AI_ALIASES.get(target.casefold()) if isinstance(target, str) else None
        assessment = assess_component(candidate, repository_root, target_os=target_os, target_ai_platform=target_ai)
        if not integrity.get("valid"): blockers.append("candidate source integrity could not be verified")
        if not assessment["security"]["decisions"]["inert_file_installation"]["allowed"]: blockers.append("Phase 3.3 policy blocks inert installation of the target candidate")
        compatibility = assessment["compatibility"]
        if compatibility.get("operating_system", {}).get("state") == "BLOCKED" or (compatibility.get("selected_ai_platform") or {}).get("state") == "BLOCKED": blockers.append("target candidate is incompatible with the recorded installation platform")
        graph = build_dependency_graph(candidate, ComponentResolver(records), include_optional=include_optional)
        dependency_order, cycle = _dependency_order(graph)
        if graph.get("conflicts"): blockers.append("dependency graph has unresolved conflicts")
        if cycle: blockers.append("dependency graph contains a cycle")
        active_installations = repository.list_installations(status="ACTIVE")
        selected_nodes = {item["component_id"]: item for item in graph.get("nodes", [])}
        for dependency_id in dependency_order:
            if dependency_id == candidate["id"]: continue
            node = selected_nodes.get(dependency_id, {})
            installed_dependency = [item for item in active_installations if item["component_id"] == dependency_id]
            if not installed_dependency:
                blockers.append(f"dependency {dependency_id} is not installed; coordinated dependency installation is not part of this single-install update")
            elif not any(item.get("installed_version") == node.get("version") for item in installed_dependency) and dependency_id not in set(planned_targets or ()):
                blockers.append(f"dependency {dependency_id} requires a coordinated version update")
        if graph.get("edges"): warnings.append("dependency edges are registry-declared and must be updated as one compatible set")
        else: warnings.append("registry has no declared dependency edges for this candidate; dependency impact is unproven")
        if any(item["status"] in {"MODIFIED", "MISSING", "UNTRACKED", "CONFLICTED", "UNVERIFIABLE"} for item in ownership.get("files", [])) or ownership.get("untracked_files"):
            blockers.append("modified, missing, conflicted, unverifiable, or untracked installed content blocks updates")
        old_dependencies = {item.get("target"): item.get("version_constraint", item.get("constraint", item.get("version"))) for item in (current.get("dependencies") or []) if isinstance(item, dict) and item.get("target")}
        new_dependencies = {item.get("target"): item.get("version_constraint", item.get("constraint", item.get("version"))) for item in (candidate.get("dependencies") or []) if isinstance(item, dict) and item.get("target")}
        dependency_changes = {"added": sorted(set(new_dependencies) - set(old_dependencies)), "removed": sorted(set(old_dependencies) - set(new_dependencies)), "constraints_changed": sorted(target for target in set(old_dependencies) & set(new_dependencies) if old_dependencies[target] != new_dependencies[target])}
        payload = {"installation_id": installation_id, "current_component_id": installation["component_id"], "target_component_id": candidate["id"], "current_version": installation.get("installed_version"), "target_version": candidate.get("version"), "current_destination": installation["destination_path"], "target_destination": installation["destination_path"], "installation_scope": installation["installation_scope"], "platform": installation.get("target_platform"), "source_reference": assessment["provenance"].get("evidence", {}).get("source_repository"), "detection": {key: value for key, value in detection.items() if key not in {"candidate_record", "candidate"}}, "file_changes": comparison, "dependencies": graph, "dependency_changes": dependency_changes, "dependency_order": dependency_order, "dependency_cycle": cycle, "security_assessment": assessment["security"], "compatibility_assessment": assessment["compatibility"], "integrity_assessment": integrity, "backup_required": True, "warnings": sorted(set(warnings)), "blockers": sorted(set(blockers)), "eligible": not blockers, "required_authorization": "--confirm"}
        payload["status"] = "eligible" if not blockers else "blocked"
        payload["plan_id"] = plan_id(payload)
        return payload
    except Exception as exc:
        payload = {"installation_id": installation_id, "detection": {key: value for key, value in detection.items() if key != "candidate_record"}, "eligible": False, "status": "blocked", "blockers": [f"update planning failed closed: {exc}"], "warnings": warnings}
        payload["plan_id"] = plan_id(payload)
        return payload

