"""Indicators of dense encoded payloads and decode-to-execute chains."""
from __future__ import annotations

import math
import re
from collections import Counter

from .models import finding

_B64 = re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{160,}={0,2}(?![A-Za-z0-9+/])")
_DECODE = re.compile(r"(?i)(?:base64\.(?:b64decode|decodebytes)|atob\s*\(|Buffer\.from\s*\([^\n]{0,100}base64)")
_EXECUTE = re.compile(r"(?i)(?:\bexec\s*\(|\beval\s*\(|subprocess\.(?:run|Popen)|child_process\.(?:exec|spawn)|Invoke-Expression)")


def _entropy(value):
    total = len(value)
    return -sum((count / total) * math.log2(count / total) for count in Counter(value).values()) if total else 0.0


def detect(text, suffix=""):
    results = []
    decode = _DECODE.search(text); execute = _EXECUTE.search(text)
    for match in _B64.finditer(text):
        payload = match.group(0)
        if len(payload) < 180 or _entropy(payload) < 4.2: continue
        line = text.count("\n", 0, match.start()) + 1
        dangerous_chain = bool(decode and execute and not suffix.casefold() in {".md", ".mdx", ".rst", ".txt"})
        results.append(finding("ENCODED_PAYLOAD_DECODE_EXECUTE" if dangerous_chain else "DENSE_ENCODED_PAYLOAD", "obfuscation", "HIGH" if dangerous_chain else "LOW", "high" if dangerous_chain else "low", line, "Encoded content is present; payload contents are omitted and were not decoded or executed.", confirmed_malicious=dangerous_chain))
    return results
