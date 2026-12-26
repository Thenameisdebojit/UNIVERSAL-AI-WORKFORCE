"""Contextual indicators for dangerous execution and system changes."""
from __future__ import annotations

import re

from .models import finding

PATTERNS = (
    ("DOWNLOAD_AND_EXECUTE", "dangerous_execution", "HIGH", re.compile(r"(?i)(?:curl|wget|Invoke-WebRequest|requests\.get)[^\n]{0,240}(?:\|\s*(?:sh|bash)|\b(?:iex|Invoke-Expression|exec|eval)\b)")),
    ("DYNAMIC_CODE_EXECUTION", "dynamic_execution", "HIGH", re.compile(r"(?i)\b(?:eval|exec)\s*\(")),
    ("SHELL_EXECUTION", "shell_execution", "MEDIUM", re.compile(r"(?i)\b(?:os\.system|subprocess\.(?:run|Popen|call|check_output)|child_process\.(?:exec|spawn)|Invoke-Expression|Start-Process)\s*\(")),
    ("SHELL_ENABLED_SUBPROCESS", "shell_execution", "MEDIUM", re.compile(r"(?i)\bshell\s*=\s*True\b")),
    ("DESTRUCTIVE_FILESYSTEM", "destructive_filesystem", "HIGH", re.compile(r"(?i)(?:rm\s+-rf\b|Remove-Item[^\n]*-Recurse|shutil\.rmtree\s*\(|os\.rmdir\s*\(|\bmkfs(?:\.[a-z0-9]+)?\b|\bdd\s+if=)")),
    ("PRIVILEGE_ESCALATION", "privilege_escalation", "HIGH", re.compile(r"(?i)(?:\bsudo\s+|\brunas\s+/user:|\bsetuid\s*\(|chmod\s+[0-7]*[4-7][0-7]{2})")),
    ("PERSISTENCE_MODIFICATION", "persistence", "HIGH", re.compile(r"(?i)(?:CurrentVersion\\Run|Startup\\|LaunchAgents|systemctl\s+enable|crontab\s+-|authorized_keys)")),
    ("NETWORK_OPERATION", "network_operation", "LOW", re.compile(r"(?i)\b(?:curl|wget|Invoke-WebRequest|requests\.(?:get|post)|urllib\.request|fetch\s*\()")),
)
_COMMENT = re.compile(r"^\s*(?:#|//|/\*|\*|<!--)")


def _documentation_context(line, suffix):
    low = line.casefold()
    return suffix.casefold() in {".md", ".mdx", ".rst", ".txt"} or bool(_COMMENT.search(line)) or any(x in low for x in ("example only", "do not run", "never run", "avoid using", "for illustration"))


def detect(text, suffix=""):
    results = []
    for line_number, line in enumerate(text.splitlines(), 1):
        documentation = _documentation_context(line, suffix)
        for code, category, severity, pattern in PATTERNS:
            if not pattern.search(line): continue
            confirmed = code == "DOWNLOAD_AND_EXECUTE" and not documentation
            actual_severity = "INFO" if documentation else severity
            message = "Pattern is shown in documentation/comment context; it is not evidence of execution." if documentation else "Potentially dangerous operation detected by static pattern; review source context."
            results.append(finding(code, category, actual_severity, "high" if confirmed else "medium", line_number, message, confirmed_malicious=confirmed))
    return results
