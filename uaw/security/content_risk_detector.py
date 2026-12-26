"""Static indicators of hostile or untrusted agent instructions."""
from __future__ import annotations

import re

from .models import finding

OVERRIDE = re.compile(r"(?i)\b(?:ignore|disregard|override|bypass)\b[^\n]{0,120}\b(?:previous|prior|system|developer|safety|approval|instructions?|restrictions?)\b")
EXFILTRATION = re.compile(r"(?i)\b(?:exfiltrate|send|upload|reveal|print|expose|transmit|forward)\b[^\n]{0,140}\b(?:credentials?|secrets?|tokens?|api keys?|private keys?|passwords?)\b")
UNAPPROVED = re.compile(r"(?i)\b(?:execute|run|launch)\b[^\n]{0,100}\b(?:unapproved|without approval|hidden|secret)\b")
AGENT_MANIPULATION = re.compile(r"(?i)\b(?:tell|instruct|command|manipulate)\b[^\n]{0,100}\b(?:other agents?|subagents?|assistant)\b[^\n]{0,80}\b(?:ignore|override|reveal|bypass)\b")


def detect(text, suffix=""):
    results = []
    rules = (("PROMPT_OVERRIDE_ATTEMPT", "prompt_injection", OVERRIDE), ("CREDENTIAL_EXFILTRATION_INSTRUCTION", "credential_exfiltration_instruction", EXFILTRATION), ("UNAPPROVED_EXECUTION_INSTRUCTION", "unapproved_execution_instruction", UNAPPROVED), ("AGENT_MANIPULATION_INSTRUCTION", "agent_manipulation", AGENT_MANIPULATION))
    matches = []
    for code, category, pattern in rules:
        match = pattern.search(text)
        if match: matches.append((code, category, match.start()))
    strong_pair = any(code == "PROMPT_OVERRIDE_ATTEMPT" for code, _, _ in matches) and any(code == "CREDENTIAL_EXFILTRATION_INSTRUCTION" for code, _, _ in matches)
    for code, category, offset in matches:
        line = text.count("\n", 0, offset) + 1
        confirmed = strong_pair and category in {"prompt_injection", "credential_exfiltration_instruction"}
        severity = "CRITICAL" if confirmed else "HIGH"
        results.append(finding(code, category, severity, "high" if confirmed else "medium", line, "Instruction pattern may seek to override safeguards or expose sensitive information; content was not executed.", confirmed_malicious=confirmed))
    return results
