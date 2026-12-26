"""Deterministic plan-manifest construction."""
import hashlib
import json


def manifest(payload):
    result = dict(payload)
    result["plan_version"] = "1.0"
    result["generated_at"] = None
    result["dry_run"] = True
    result["authorization"] = False
    canonical = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    result["plan_id"] = "uaw-plan:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return result


def explain(plan):
    lines = [f"COMPONENT: {plan.get('requested_component', {}).get('name', plan.get('requested_component', {}).get('selector', 'unknown'))}", f"STATUS: {str(plan.get('status', 'unknown')).upper()}"]
    resolution = plan.get("resolution", {})
    lines += ["", "RESOLUTION:", f"- Selected physical ID: {resolution.get('selected_component_id') or 'none'}", f"- Reason: {resolution.get('selection_reason', 'not resolved')}"]
    lines += ["", "DEPENDENCIES:"]
    lines += [f"- {e['from']} -> {e['to']} ({e['type']}; {e.get('selection_reason', 'resolved')})" for e in plan.get("dependency_graph", {}).get("edges", [])] or ["- No dependency edges selected."]
    lines += ["", "PLATFORM:"]
    lines += [f"- Target: {plan.get('target_platform') or 'unspecified'}", f"- Assessment: {plan.get('compatibility', {}).get('target_status', 'UNKNOWN')}"]
    lines += ["", "SECURITY:"]
    lines += [f"- Trust: {item.get('security', {}).get('trust_state', 'UNVERIFIED')}; integrity: {item.get('integrity', {}).get('valid', False)}; licence: {item.get('security', {}).get('licence_status', 'unknown')}" for item in plan.get("components", [])]
    lines += ["", "BLOCKERS:"] + ([f"- {item}" for item in plan.get("blockers", [])] or ["- None."])
    lines += ["", "WARNINGS:"] + ([f"- {item.get('explanation', item)}" for item in plan.get("warnings", [])] or ["- None."])
    lines += ["", "This plan is a non-authorizing proposal. No files were changed."]
    return "\n".join(lines)
