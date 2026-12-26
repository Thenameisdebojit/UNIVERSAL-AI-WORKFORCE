"""Central explainable policy; consumes but never mutates registry trust records."""
from __future__ import annotations

from registry.security_policy import action_policy


def evaluate(record, scan, provenance, licence, compatibility):
    original_security = record.get("security") or {"status": "UNVERIFIED"}
    security = dict(original_security)
    security["license_status"] = (record.get("license") or {}).get("status", security.get("license_status", "unknown"))
    security["provenance_status"] = (record.get("provenance") or {}).get("verification_status", security.get("provenance_status", "unknown"))
    integrity = scan.get("integrity") or {"valid": False}
    confirmed = [item for item in scan.get("findings", []) if item.get("confirmed_malicious")]
    review_findings = [item for item in scan.get("findings", []) if item.get("severity") in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}]
    blocked_reasons = []
    if not integrity.get("valid"): blocked_reasons.append("Component integrity verification failed.")
    if confirmed: blocked_reasons.append("A high-confidence credential exposure or dangerous content composition was detected.")
    if security.get("status") == "BLOCKED": blocked_reasons.append("The registry security state is BLOCKED.")
    if licence.get("state") == "BLOCKED": blocked_reasons.append("Conflicting licence declarations require resolution.")
    if blocked_reasons: state = "BLOCKED"
    elif not scan.get("complete"): state = "UNKNOWN"
    elif review_findings or provenance.get("state") != "PASS" or licence.get("state") != "PASS":
        state = "REVIEW_REQUIRED"
    else: state = "PASS"
    compatibility_assessed = bool((compatibility.get("operating_system") or {}).get("target") or compatibility.get("selected_ai_platform"))
    compatibility_needs_review = compatibility_assessed and compatibility.get("overall_state") in {"UNKNOWN", "REVIEW_REQUIRED"}
    existing_policy = {name: action_policy(security, name, integrity_verified=integrity.get("valid") is True) for name in ("discovery", "inert_file_installation", "executable_activation")}
    discoverable = existing_policy["discovery"]["allowed"] and state != "BLOCKED"
    inert = existing_policy["inert_file_installation"]["allowed"] and integrity.get("valid") is True and scan.get("complete") and not confirmed and state != "BLOCKED" and compatibility.get("overall_state") != "BLOCKED"
    decisions = {
        "discoverable": {"allowed": discoverable, "reason": "read-only discovery is allowed" if discoverable else (blocked_reasons[0] if blocked_reasons else existing_policy["discovery"]["reason"])},
        "inert_file_installation": {"allowed": inert, "reason": "Phase 2.1 inert-file gates pass; this remains a proposal" if inert else (blocked_reasons[0] if blocked_reasons else existing_policy["inert_file_installation"]["reason"] if not existing_policy["inert_file_installation"]["allowed"] else "Static scan is incomplete or compatibility is explicitly blocked")},
        "execution": {"allowed": False, "reason": "Execution eligibility is disabled for Phase 3.3; static analysis cannot authorize execution."},
    }
    legacy = security.get("status", "UNVERIFIED")
    trust = "REJECTED" if state == "BLOCKED" or legacy == "BLOCKED" else "TRUSTED" if legacy == "TRUSTED" and state == "PASS" else "REVIEW_REQUIRED" if state in {"REVIEW_REQUIRED", "UNKNOWN"} else "STATICALLY_ASSESSED" if scan.get("complete") else "UNVERIFIED"
    legacy_decisions = {"discovery": decisions["discoverable"], "inert_file_installation": decisions["inert_file_installation"], "executable_activation": decisions["execution"]}
    return {"state": state, "trust_state": trust, "legacy_registry_trust_state": legacy, "compatibility_state": compatibility.get("overall_state", "UNKNOWN"), "eligibility": decisions, "decisions": legacy_decisions, "blocking_reasons": blocked_reasons, "review_reasons": sorted(set((["Static findings require context review."] if review_findings else []) + (["Provenance evidence is incomplete or unauthenticated."] if provenance.get("state") != "PASS" else []) + (["Licence evidence is missing, ambiguous, or unrecognized."] if licence.get("state") != "PASS" else []) + (["Requested compatibility evidence is unknown or incomplete."] if compatibility_needs_review else []))), "execution_eligibility": False, "limitations": ["A clean static scan is not proof of safety.", "This assessment does not transition or modify the registry trust state."]}
