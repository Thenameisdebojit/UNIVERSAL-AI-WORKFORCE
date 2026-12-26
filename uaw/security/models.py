"""Shared report vocabulary for static findings and assessments."""

SEVERITIES = ("INFO", "LOW", "MEDIUM", "HIGH", "CRITICAL")
ASSESSMENT_STATES = ("PASS", "REVIEW_REQUIRED", "BLOCKED", "UNKNOWN", "NOT_APPLICABLE")
TRUST_STATES = ("UNVERIFIED", "STATICALLY_ASSESSED", "REVIEW_REQUIRED", "TRUSTED", "REJECTED")
SCANNER_VERSION = "0.1.0"


def finding(code, category, severity, confidence, line, message, *, confirmed_malicious=False, redacted=False):
    return {"code": code, "category": category, "severity": severity, "confidence": confidence, "line": line, "message": message, "confirmed_malicious": confirmed_malicious, "redacted": redacted}
