"""Orchestration for one component's separate evidence dimensions."""
from __future__ import annotations

from .license_assessor import assess_license
from .policy_engine import evaluate
from .provenance import assess_provenance
from .scanner import SecurityScanner
from uaw.installer.compatibility_checker import assess_compatibility


def assess_component(record, repository_root, *, scanner=None, integrity=None, target_os=None, target_ai_platform=None):
    scanner = scanner or SecurityScanner(repository_root)
    scan = scanner.scan(record, integrity=integrity)
    integrity = scan["integrity"]
    provenance = assess_provenance(record, integrity)
    licence = assess_license(record)
    compatibility = assess_compatibility(record, repository_root, target_os=target_os, target_ai_platform=target_ai_platform)
    policy = evaluate(record, scan, provenance, licence, compatibility)
    return {"component_id": record.get("id"), "component_name": record.get("name"), "category": record.get("type"), "security": policy, "integrity": integrity, "findings": scan["findings"], "scan": {k: v for k, v in scan.items() if k != "findings"}, "provenance": provenance, "licence": licence, "compatibility": compatibility, "installation_eligibility": policy["eligibility"], "execution_eligibility": False, "recommended_actions": sorted(set(policy["blocking_reasons"] + policy["review_reasons"] + ["Keep execution disabled until an explicit future trust workflow is completed."])), "evidence_references": [{"path": item.get("path"), "line": item.get("line"), "code": item.get("code")} for item in scan["findings"]]}
