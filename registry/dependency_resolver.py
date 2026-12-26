"""Deterministic dependency graph analysis; never installs or executes code."""
from __future__ import annotations

from collections import defaultdict
import re


_VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def parse_version(value: str) -> tuple[int, int, int]:
    match = _VERSION.fullmatch(str(value))
    if not match:
        raise ValueError(f"unsupported semantic version: {value!r}")
    return tuple(int(x) for x in match.groups())


def satisfies(version: str, constraint: str | None) -> bool:
    if not constraint:
        return True
    actual = parse_version(version)
    for raw in str(constraint).split(","):
        part = raw.strip()
        if not part:
            continue
        if part.startswith("^"):
            base = parse_version(part[1:])
            upper = (base[0] + 1, 0, 0) if base[0] else ((0, base[1] + 1, 0) if base[1] else (0, 0, base[2] + 1))
            ok = base <= actual < upper
        elif part.startswith("~"):
            base = parse_version(part[1:]); ok = base <= actual < (base[0], base[1] + 1, 0)
        else:
            matched_op = next((x for x in (">=", "<=", "==", ">", "<", "=") if part.startswith(x)), None)
            op = matched_op or "="
            base = parse_version(part[len(matched_op):].strip() if matched_op else part)
            ok = {">=": actual >= base, "<=": actual <= base, ">": actual > base, "<": actual < base, "=": actual == base, "==": actual == base}[op]
        if not ok:
            return False
    return True


def resolve_dependencies(records: list[dict], roots: list[str] | None = None, platform: str | None = None) -> dict:
    by_id = {r["id"]: r for r in records}
    by_logical = defaultdict(list)
    for row in records:
        by_logical[row.get("logical_id", "")].append(row["id"])
    edges, missing, ambiguous, incompatible, duplicates, invalid, optional_missing, conflicts = [], [], [], [], [], [], [], []
    declared_conflicts = []
    active = set(by_id)
    if roots is not None:
        active, pending = set(), list(roots)
        while pending:
            current = pending.pop()
            candidates = [current] if current in by_id else by_logical.get(current, [])
            if len(candidates) != 1:
                continue
            ident = candidates[0]
            if ident in active: continue
            active.add(ident)
            pending.extend(d.get("target") for d in by_id[ident].get("dependencies", []) if isinstance(d, dict) and d.get("target"))
    for row in records:
        if row["id"] not in active: continue
        deps = row.get("dependencies", [])
        keys = [d.get("target") for d in deps if isinstance(d, dict) and isinstance(d.get("target"), str)]
        if len(keys) != len(set(keys)):
            duplicates.append(row["id"])
        for dep in deps:
            if not isinstance(dep, dict) or not isinstance(dep.get("target"), str) or not dep["target"]:
                invalid.append(row["id"])
                continue
            dep_type = dep.get("type", dep.get("kind", "required"))
            if dep_type not in {"required", "optional", "development", "platform"} or ("optional" in dep and not isinstance(dep["optional"], bool)):
                invalid.append(row["id"])
                continue
            dep_platforms = dep.get("platforms") or dep.get("platform")
            if isinstance(dep_platforms, str): dep_platforms = [dep_platforms]
            if dep_platforms and (not isinstance(dep_platforms, list) or any(not isinstance(x, str) for x in dep_platforms)):
                invalid.append(row["id"])
                continue
            if platform and dep_platforms and platform not in dep_platforms:
                continue
            target = dep["target"]
            matches = [target] if target in by_id else by_logical.get(target, [])
            if not matches:
                issue = {"component_id": row["id"], "target": target, "type": dep.get("type", dep.get("kind", "required"))}
                if dep.get("optional") or dep.get("type", dep.get("kind")) == "optional": optional_missing.append(issue)
                else: missing.append(issue)
            elif len(matches) > 1:
                ambiguous.append({"component_id": row["id"], "target": target, "candidate_ids": sorted(matches)})
            else:
                match = matches[0]
                constraint = dep.get("version_constraint", dep.get("constraint", dep.get("version")))
                if constraint is not None and not isinstance(constraint, str):
                    invalid.append(row["id"])
                    continue
                target_version = by_id[match].get("version")
                if constraint:
                    try: okay = target_version is not None and satisfies(target_version, constraint)
                    except ValueError: okay = False
                    if not okay:
                        incompatible.append({"component_id": row["id"], "target_id": match, "constraint": constraint, "actual_version": target_version})
                        continue
                edges.append({"from": row["id"], "to": match, "type": dep.get("type", dep.get("kind", "required")), "version_constraint": constraint, "platforms": dep_platforms or []})
                for conflict in dep.get("conflicts", []):
                    declared_conflicts.append((row["id"], target, conflict))
    selected_by_source = defaultdict(set)
    for edge in edges: selected_by_source[edge["from"]].add(edge["to"])
    for source, target, conflict in declared_conflicts:
        candidates = {conflict} if conflict in by_id else set(by_logical.get(conflict, []))
        overlap = sorted(candidates & selected_by_source[source])
        if overlap:
            conflicts.append({"component_id": source, "target": target, "conflict": conflict, "conflicting_ids": overlap})
    graph = defaultdict(list)
    for edge in edges: graph[edge["from"]].append(edge["to"])
    color, cycles = {}, []
    for start in sorted(active):
        if color.get(start, 0): continue
        stack, positions = [(start, iter(sorted(graph[start])))], {start: 0}
        path = [start]; color[start] = 1
        while stack:
            node, children = stack[-1]
            child = next(children, None)
            if child is None:
                color[node] = 2; stack.pop(); positions.pop(node, None); path.pop(); continue
            if color.get(child, 0) == 1:
                cycles.append(path[positions[child]:] + [child])
            elif color.get(child, 0) == 0:
                color[child] = 1; positions[child] = len(path); path.append(child); stack.append((child, iter(sorted(graph[child]))))
    return {"edges": sorted(edges, key=lambda e: (e["from"], e["to"], e["type"])), "missing": sorted(missing, key=lambda x: (x["component_id"], x["target"])), "optional_missing": sorted(optional_missing, key=lambda x: (x["component_id"], x["target"])), "ambiguous": sorted(ambiguous, key=lambda x: (x["component_id"], x["target"])), "incompatible_versions": sorted(incompatible, key=lambda x: (x["component_id"], x["target_id"])), "conflicts": conflicts, "invalid": sorted(set(invalid)), "duplicates": sorted(set(duplicates)), "cycles": cycles}
