"""Explicit static review, trust transitions, risk, and future action policies."""
from __future__ import annotations

from datetime import datetime, timezone

STATES = ("UNVERIFIED", "STATIC_REVIEWED", "MANUALLY_REVIEWED", "TRUSTED", "BLOCKED")
TRANSITIONS = {
    "UNVERIFIED": {"STATIC_REVIEWED", "MANUALLY_REVIEWED", "BLOCKED"},
    "STATIC_REVIEWED": {"MANUALLY_REVIEWED", "BLOCKED", "UNVERIFIED"},
    "MANUALLY_REVIEWED": {"TRUSTED", "BLOCKED", "UNVERIFIED"},
    "TRUSTED": {"BLOCKED", "UNVERIFIED"},
    "BLOCKED": {"UNVERIFIED"},
}

RISK_RULES = {
    "critical": ("credential", "private_key", "privilege_escalation", "sudo", "admin_required"),
    "high": ("dynamic_code_execution", "eval", "exec", "shell_execution", "subprocess", "destructive_filesystem"),
    "medium": ("network_operation", "external_download", "environment_variable", "filesystem_write", "untrusted_dependency"),
}


def classify_risk(findings: list[dict]) -> dict:
    highest = "unknown" if not findings else "informational"
    ranks = {"informational": 1, "low": 1, "medium": 2, "high": 3, "critical": 4}
    matched = []
    for finding in findings:
        text = " ".join(str(finding.get(k, "")) for k in ("code", "message", "severity")).casefold()
        level = next((risk for risk, needles in RISK_RULES.items() if any(n in text for n in needles)), None)
        if level:
            matched.append({"finding": finding.get("code", "unknown"), "risk": level})
            if highest == "unknown" or ranks[level] > ranks[highest]:
                highest = level
    return {"level": highest, "matched_rules": matched, "limitations": "Static pattern classification is incomplete and is not proof of safety."}


def new_security_record(provenance_status="unknown", license_status="unknown", findings=None) -> dict:
    findings = list(findings or [])
    return {
        "status": "UNVERIFIED", "static_analysis_status": "not_run", "static_findings": findings,
        "manual_review_status": "not_reviewed", "review_evidence": [],
        "provenance_status": provenance_status, "license_status": license_status,
        "risk": classify_risk(findings), "reviewed_at": None, "reviewer": None,
    }


def transition_security_status(record: dict, target: str, evidence: str | None = None, reviewer: str | None = None, integrity_changed=False) -> dict:
    current = record.get("status", "UNVERIFIED")
    if target not in STATES or target not in TRANSITIONS.get(current, set()):
        raise ValueError(f"invalid security transition: {current} -> {target}")
    if target == "STATIC_REVIEWED" and record.get("static_analysis_status") != "complete":
        raise ValueError("static review requires a completed static analysis")
    if target == "MANUALLY_REVIEWED" and (not evidence or not reviewer):
        raise ValueError("manual review requires evidence and reviewer identity")
    if target == "TRUSTED":
        if current != "MANUALLY_REVIEWED" or not evidence or not reviewer:
            raise ValueError("trust requires a manual review and trust evidence")
        if record.get("provenance_status") in {None, "unknown", "unverified"}:
            raise ValueError("trust requires known provenance")
        if record.get("license_status") in {None, "unknown"}:
            raise ValueError("trust requires a known licence status")
        if record.get("risk", {}).get("level") == "critical":
            raise ValueError("critical risk cannot be trusted under this policy")
        if record.get("risk", {}).get("level") == "unknown":
            raise ValueError("trust requires an assessed risk level")
    updated = dict(record)
    updated["status"] = target
    updated["reviewed_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    if target == "STATIC_REVIEWED":
        updated["review_evidence"] = list(record.get("review_evidence", [])) + [evidence or "static analysis completed; findings remain reviewable"]
    elif target == "MANUALLY_REVIEWED":
        updated["manual_review_status"] = "passed"
        updated["reviewer"] = reviewer
        updated["review_evidence"] = list(record.get("review_evidence", [])) + [evidence]
    elif target in {"TRUSTED", "BLOCKED"}:
        updated["reviewer"] = reviewer or record.get("reviewer")
        if evidence:
            updated["review_evidence"] = list(record.get("review_evidence", [])) + [evidence]
    if integrity_changed:
        updated["status"] = "UNVERIFIED"
        updated["static_analysis_status"] = "not_run"
        updated["manual_review_status"] = "not_reviewed"
        updated["review_evidence"] = []
        updated["reviewer"] = None
    return updated


def action_policy(record: dict, action: str, integrity_verified: bool = False) -> dict:
    state = record.get("status", "UNVERIFIED")
    allowed, reason = False, "unknown action"
    if action == "inspection":
        allowed, reason = True, "static inspection does not activate component behaviour"
    elif action == "discovery":
        allowed, reason = state != "BLOCKED", "blocked components are excluded from discovery" if state == "BLOCKED" else "discovery is read-only"
    elif action == "inert_file_installation":
        allowed = state != "BLOCKED" and integrity_verified and record.get("license_status") != "unknown"
        reason = "requires non-blocked state, verified integrity, and known licence" if not allowed else "inert files only"
    elif action == "configuration_modification":
        allowed = state in {"MANUALLY_REVIEWED", "TRUSTED"} and integrity_verified and record.get("provenance_status") not in {None, "unknown", "unverified"} and record.get("license_status") != "unknown" and record.get("risk", {}).get("level") != "unknown"
        reason = "requires reviewed state, verified integrity, known provenance/licence, and assessed risk" if not allowed else "review gates passed"
    elif action == "executable_activation":
        allowed = state == "TRUSTED" and integrity_verified and record.get("risk", {}).get("level") in {"low", "informational", "medium"}
        reason = "requires trusted state, verified integrity, and assessed risk no higher than medium" if not allowed else "explicit activation policy gates passed"
    return {"action": action, "allowed": allowed, "reason": reason}
