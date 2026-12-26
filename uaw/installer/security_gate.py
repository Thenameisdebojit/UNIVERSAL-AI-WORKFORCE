"""Explain install and activation decisions using Phase 2.1 action policy."""
from registry.security_policy import action_policy


def assess(record, integrity_verified=False):
    security = dict(record.get("security") or {"status": "UNVERIFIED"})
    security["license_status"] = (record.get("license") or {}).get("status", security.get("license_status", "unknown"))
    security["provenance_status"] = (record.get("provenance") or {}).get("verification_status", security.get("provenance_status", "unknown"))
    decisions = {action: action_policy(security, action, integrity_verified=integrity_verified) for action in ("discovery", "inert_file_installation", "executable_activation")}
    license_status = (record.get("license") or {}).get("status", "unknown")
    provenance = (record.get("provenance") or {}).get("verification_status", "unknown")
    reasons = [d["reason"] for d in decisions.values() if not d["allowed"]]
    if license_status == "unknown": reasons.append("licence status is unknown")
    if provenance in {None, "unknown", "unverified"}: reasons.append("provenance is unverified or unknown")
    if not integrity_verified: reasons.append("component integrity has not been verified")
    return {"trust_state": security.get("status", "UNVERIFIED"), "licence_status": license_status, "provenance_status": provenance, "integrity_verified": integrity_verified, "decisions": decisions, "explanation": sorted(set(reasons))}
