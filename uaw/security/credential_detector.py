"""Credential indicators with placeholder suppression and zero secret capture."""
from __future__ import annotations

import re

from .models import finding

_ASSIGN = re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|auth[_-]?token|token|password|passwd|secret|client[_-]?secret|private[_-]?key|db[_-]?password|connection[_-]?string)\b\s*[:=]\s*[\"']?(?P<value>[^\s\"'`,;}\]]{4,})")
_TOKENS = (
    ("GITHUB_TOKEN", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,})\b")),
    ("AWS_ACCESS_KEY_ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("JWT_CREDENTIAL", re.compile(r"\beyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{8,}\b")),
)
_PRIVATE_BLOCK = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----[\s\S]{24,}?-----END (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")
_PLACEHOLDERS = ("your_", "your-", "<", ">", "example", "sample", "dummy", "changeme", "change_me", "replace_me", "placeholder", "redacted", "xxxxx", "xxxx", "insert_", "todo", "test_key", "fake", "none", "null")


def detect(text):
    results = []
    for match in _PRIVATE_BLOCK.finditer(text):
        line = text.count("\n", 0, match.start()) + 1
        results.append(finding("PRIVATE_KEY_MATERIAL", "credential_exposure", "CRITICAL", "high", line, "A private-key-shaped block is present; key material is redacted.", confirmed_malicious=True, redacted=True))
    for code, pattern in _TOKENS:
        for match in pattern.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            results.append(finding(code, "credential_exposure", "HIGH", "high", line, "A token-shaped credential indicator was detected; value redacted.", confirmed_malicious=True, redacted=True))
    for line_number, line in enumerate(text.splitlines(), 1):
        for match in _ASSIGN.finditer(line):
            key, value = match.group(1), match.group("value").strip().strip("\"'")
            normalized = value.casefold()
            if any(marker in normalized for marker in _PLACEHOLDERS) or normalized in {"", "none", "null", "false", "true", "0"} or "${" in value or "getenv(" in normalized or "environ[" in normalized:
                results.append(finding("CREDENTIAL_PLACEHOLDER", "credential_example", "INFO", "high", line_number, "A credential field appears to contain a generic placeholder; it is not treated as an exposed secret."))
                continue
            if len(value) < 12: continue
            high_confidence = len(value) >= 24 and len(set(value)) >= 8
            results.append(finding("POSSIBLE_HARDCODED_CREDENTIAL", "credential_exposure", "HIGH" if high_confidence else "MEDIUM", "high" if high_confidence else "medium", line_number, f"A value is assigned to a sensitive field ({key}); value redacted and not verified as active.", confirmed_malicious=False, redacted=True))
    return results
