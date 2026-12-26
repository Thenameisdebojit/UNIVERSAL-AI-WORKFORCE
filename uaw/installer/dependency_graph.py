"""Iterative, explainable dependency selection over indexed registry records."""
from __future__ import annotations

import hashlib
import json
from collections import deque

from .component_resolver import ComponentResolver
from .versions import assess_version


def _conflict(category, ids, explanation, severity="high", suggestion=None, detail=None):
    content = json.dumps([category, sorted(ids), explanation, detail], sort_keys=True, separators=(",", ":"))
    return {"conflict_id": "conflict:" + hashlib.sha256(content.encode()).hexdigest()[:12], "affected_component_ids": sorted(set(ids)), "category": category, "severity": severity, "explanation": explanation, "suggested_resolution": suggestion, "detail": detail}


def _platform_matches(declarations, platform):
    aliases = {"windows": {"windows", "win", "win32", "win64"}, "linux": {"linux"}, "macos": {"macos", "mac os", "darwin", "osx"}}
    values = declarations if isinstance(declarations, list) else [declarations]
    normalized = {str(value).casefold() for value in values}
    return bool(normalized & (aliases.get(platform, {platform}) | {"all", "any", "cross-platform", "cross_platform"}))


def build_dependency_graph(root_record, resolver: ComponentResolver, *, platform=None, include_optional=False, source_preference=None, selected_ids=None):
    selected_ids = selected_ids or {}
    root_id = root_record["id"]
    nodes, edges, conflicts, warnings = {}, [], [], []
    selected_by_selector, queue = {}, deque([(root_record, None, None)])
    constraints_by_id = {}
    expanded = set()
    seen_edges = set()
    while queue:
        record, parent_id, parent_dep = queue.popleft()
        ident = record["id"]
        if ident not in nodes:
            nodes[ident] = {"component_id": ident, "logical_id": record.get("logical_id"), "name": record.get("name"), "version": record.get("version"), "type": record.get("type"), "dependencies": []}
        if parent_id:
            edge_key = (parent_id, ident, str((parent_dep or {}).get("type", "required")))
            if edge_key not in seen_edges:
                edges.append({"from": parent_id, "to": ident, "type": edge_key[2], "constraint": (parent_dep or {}).get("version_constraint", (parent_dep or {}).get("constraint", (parent_dep or {}).get("version"))), "selection_reason": "resolved physical component"})
                seen_edges.add(edge_key)
        if ident in expanded: continue
        expanded.add(ident)
        declared = set()
        for dep in record.get("dependencies", []) or []:
            if not isinstance(dep, dict) or not isinstance(dep.get("target"), str):
                conflicts.append(_conflict("invalid_dependency", [ident], "Dependency metadata is malformed.", detail=dep)); continue
            kind = dep.get("type", dep.get("kind", "optional" if dep.get("optional") else "required"))
            if kind == "development":
                warnings.append({"component_id": ident, "target": dep["target"], "category": "development_dependency_excluded", "explanation": "Development dependency is outside the runtime installation plan."}); continue
            if kind == "optional" and not include_optional:
                warnings.append({"component_id": ident, "target": dep["target"], "category": "optional_dependency_omitted", "explanation": "Optional dependency omitted; pass --include-optional to include it."}); continue
            scoped = dep.get("platforms") or ([dep["platform"]] if dep.get("platform") else [])
            if scoped and platform and not _platform_matches(scoped, platform):
                continue
            target = dep["target"]
            if target in declared:
                conflicts.append(_conflict("duplicate_dependency", [ident], f"Dependency {target!r} is declared more than once.", "medium", "Remove the duplicate dependency declaration.", {"target": target}))
            else: declared.add(target)
            constraint = dep.get("version_constraint", dep.get("constraint", dep.get("version")))
            previous = selected_by_selector.get(target)
            if previous:
                assessment = assess_version(previous.get("version"), constraint)
                if assessment["status"] == "incompatible":
                    conflicts.append(_conflict("version_conflict", [ident, previous["id"]], "Previously selected dependency does not satisfy a new parent constraint.", detail={"target": target, "constraint": constraint, "selected_version": previous.get("version")})); continue
                if assessment["status"] == "unknown" and constraint:
                    warnings.append({"component_id": previous["id"], "category": "unknown_version", "constraint": constraint, "explanation": f"Version is unknown; constraint {constraint!r} could not be proven."})
                next_record = previous
                selection_reason = "deduplicated existing dependency selection"
            else:
                resolution = resolver.resolve(target, source_preference=source_preference, platform=platform, constraint=constraint, selected_id=selected_ids.get(target))
                if resolution["status"] == "not_found":
                    if kind == "optional":
                        warnings.append({"component_id": ident, "target": target, "category": "optional_dependency_missing", "explanation": f"Optional dependency {target!r} is unavailable."}); continue
                    version_candidates = resolution.get("version_candidates", [])
                    category = "invalid_version" if version_candidates and all(c["version"]["status"] == "invalid" for c in version_candidates) else "incompatible_version" if version_candidates else "missing_dependency"
                    conflicts.append(_conflict(category, [ident], f"Dependency {target!r} could not be resolved.", detail={"target": target, "constraint": constraint})); continue
                if resolution["status"] == "ambiguous":
                    conflicts.append(_conflict("ambiguous_dependency", [ident] + [x["component_id"] for x in resolution["candidates"]], f"Dependency {target!r} has multiple equally ranked physical candidates.", "high", "Select a physical candidate explicitly.", {"target": target, "candidates": [x["component_id"] for x in resolution["candidates"]]})); continue
                candidate = resolution["selected"]
                next_record = candidate["component"]
                selection_reason = resolution["selection_reason"]
                if candidate["version"]["status"] == "unknown" and constraint:
                    warnings.append({"component_id": next_record["id"], "category": "unknown_version", "constraint": constraint, "explanation": f"Version is unknown; constraint {constraint!r} could not be proven."})
                if candidate["platform_status"] == "INCOMPATIBLE":
                    conflicts.append(_conflict("platform_incompatible", [ident, next_record["id"]], f"Dependency {target!r} declares no support for {platform}.", detail={"platform": platform})); continue
                selected_by_selector[target] = next_record
            prior_constraints = constraints_by_id.setdefault(next_record["id"], [])
            if constraint and any(assess_version(next_record.get("version"), old)["status"] == "incompatible" for old in prior_constraints):
                conflicts.append(_conflict("version_conflict", [ident, next_record["id"]], "Selected dependency cannot satisfy all parent version constraints.", detail={"new_constraint": constraint, "existing_constraints": prior_constraints})); continue
            if constraint: prior_constraints.append(constraint)
            edge_key = (ident, next_record["id"], kind)
            if edge_key not in seen_edges:
                edges.append({"from": ident, "to": next_record["id"], "type": kind, "constraint": constraint, "selection_reason": selection_reason}); seen_edges.add(edge_key)
            nodes[ident]["dependencies"].append(next_record["id"])
            if next_record["id"] not in nodes: queue.append((next_record, ident, dep))
    selected_aliases = {alias: row["component_id"] for row in nodes.values() for alias in (row.get("component_id"), row.get("logical_id"), row.get("name")) if alias}
    for ident, row in resolver.by_id.items():
        if ident not in nodes: continue
        for dep in row.get("dependencies", []) or []:
            if not isinstance(dep, dict): continue
            for target in dep.get("conflicts", []) or []:
                other = selected_aliases.get(target)
                if other and other != ident:
                    conflicts.append(_conflict("declared_component_conflict", [ident, other], "Selected components conflict according to explicit registry dependency metadata.", detail={"target": target}))
    for node in nodes.values(): node["dependencies"] = sorted(set(node["dependencies"]))
    adjacency = {ident: [] for ident in nodes}
    for edge in edges: adjacency.setdefault(edge["from"], []).append(edge["to"])
    color, cycles = {}, []
    for start in sorted(nodes):
        if color.get(start): continue
        path, positions = [start], {start: 0}; color[start] = 1
        stack = [(start, iter(sorted(adjacency.get(start, []))))]
        while stack:
            node, children = stack[-1]; child = next(children, None)
            if child is None: color[node] = 2; stack.pop(); positions.pop(node, None); path.pop(); continue
            if color.get(child) == 1:
                cycle = path[positions[child]:] + [child]
                cycles.append(cycle)
                conflicts.append(_conflict("dependency_cycle", cycle, "Dependency graph contains a circular dependency.", detail={"cycle": cycle}))
            elif not color.get(child):
                color[child] = 1; positions[child] = len(path); path.append(child); stack.append((child, iter(sorted(adjacency.get(child, [])))) )
    return {"root_id": root_id, "nodes": [nodes[k] for k in sorted(nodes)], "edges": sorted(edges, key=lambda e: (e["from"], e["to"], e["type"])), "conflicts": sorted(conflicts, key=lambda x: x["conflict_id"]), "warnings": sorted(warnings, key=lambda x: (x.get("component_id", ""), x.get("category", ""), x.get("target", ""))), "cycles": cycles}
