"""Machine-readable and redacted human-readable report formatting."""
from __future__ import annotations

from datetime import datetime, timezone


def build_report(assessment, registry_version=None, generated_at=None):
    return {"report_version": "1.0", "registry_version": registry_version, "generated_at": generated_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"), "assessment": assessment, "limitations": ["Static analysis is not malware certification and absence of findings is not proof of safety.", "Detected secret values are omitted; reports contain only redacted indicators, paths, lines, and categories.", "Compatibility evidence is static and does not establish runtime behavior."]}


def render_markdown(report):
    item = report["assessment"]; security = item["security"]
    lines = [f"# Security assessment: {item.get('component_name') or item.get('component_id')}", "", f"- Component ID: `{item.get('component_id')}`", f"- Registry version: `{report.get('registry_version') or 'unknown'}`", f"- Generated: `{report.get('generated_at')}`", f"- Security state: **{security.get('state')}**", f"- Trust state: **{security.get('trust_state')}**", f"- Execution eligible: **{str(item.get('execution_eligibility')).lower()}**", "", "## Integrity", f"- Result: `{item.get('integrity', {}).get('valid')}`", "", "## Static findings"]
    if item.get("findings"):
        lines.extend(f"- `{f.get('severity')}` `{f.get('code')}` at `{f.get('path')}:{f.get('line') or '?'}` — {f.get('message')}" for f in item["findings"])
    else: lines.append("- No static indicators were detected by the configured heuristics.")
    lines += ["", "## Provenance", f"- State: `{item['provenance'].get('state')}`", f"- Evidence: `{item['provenance'].get('evidence')}`", "", "## Licence", f"- State: `{item['licence'].get('state')}`", f"- Direct licence files: `{item['licence'].get('direct_license_files')}`", f"- Ancestor candidates (not inherited): `{item['licence'].get('ancestor_candidates_not_inherited')}`", "", "## Compatibility", f"- Overall: `{item['compatibility'].get('overall_state')}`", f"- OS: `{item['compatibility'].get('operating_system', {}).get('state')}`", "", "## Policy reasons"]
    lines.extend(f"- {reason}" for reason in security.get("blocking_reasons", []) + security.get("review_reasons", []))
    lines += ["", "Static results do not establish that a component is safe. No component code was run."]
    return "\n".join(lines)
