"""Independent OS and AI-platform compatibility assessments."""
from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath

from registry.compatibility import PLATFORMS as AI_PLATFORMS, compatibility as static_compatibility

from uaw.security.scanner import _resolve_safe

OS_ALIASES = {"windows": {"windows", "win32", "win64", "win"}, "linux": {"linux"}, "macos": {"macos", "mac os", "osx", "darwin"}}
AI_ALIASES = {"claude": "claude_code", "claude_code": "claude_code", "codex": "openai_codex", "openai_codex": "openai_codex", "gemini": "gemini_cli", "gemini_cli": "gemini_cli", "opencode": "opencode", "cursor": "cursor"}
_DECLARATION = re.compile(r"(?im)^\s*(?:supported\s+operating\s+systems?|supported\s+platforms?|platform\s+support|operating\s+systems?)\s*[:=]\s*([^\r\n]+)")


def _runtime(record):
    metadata = record.get("original_metadata") or {}
    value = metadata.get("runtime_requirements", metadata.get("requires_runtime", []))
    if isinstance(value, str): return [value]
    return value if isinstance(value, list) else []


def _os_declarations(record, repository_root):
    metadata = record.get("original_metadata") or {}
    raw = metadata.get("platforms", metadata.get("supported_platforms", metadata.get("platform", metadata.get("os"))))
    values, evidence = [], []
    if isinstance(raw, str): values.extend(x.strip().casefold() for x in raw.split(",") if x.strip()); evidence.append({"source": "original_metadata", "field": "platform/os", "value": raw})
    elif isinstance(raw, list): values.extend(str(x).casefold() for x in raw); evidence.append({"source": "original_metadata", "field": "platforms", "value": raw})
    elif isinstance(raw, dict): values.extend(str(k).casefold() for k, v in raw.items() if v); evidence.append({"source": "original_metadata", "field": "platform map", "value": sorted(values)})
    root = Path(repository_root).resolve(); physical = record.get("physical") or {}
    for relative in physical.get("files", []):
        if not isinstance(relative, str): continue
        name = PurePosixPath(relative.replace("\\", "/")).name.casefold()
        try: path = _resolve_safe(root, relative)
        except (OSError, ValueError): continue
        if name == "package.json":
            try: data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError): data = None
            declared = data.get("os") if isinstance(data, dict) else None
            if isinstance(declared, list):
                values.extend(str(x).casefold() for x in declared); evidence.append({"source": relative, "field": "package.json os", "value": declared})
        if name in {"pyproject.toml", "setup.cfg", "setup.py", "readme.md", "readme.rst", "readme.txt"}:
            try: text = path.read_text(encoding="utf-8", errors="replace")[:30000]
            except OSError: continue
            for match in _DECLARATION.finditer(text):
                declared_text = match.group(1); values.extend(x for x in ("windows", "linux", "macos") if re.search(rf"(?i)\b{re.escape(x)}\b", declared_text))
                evidence.append({"source": relative, "field": "explicit platform declaration", "line": text.count("\n", 0, match.start()) + 1, "value": declared_text})
    return sorted(set(values)), evidence


def _os_result(record, repository_root, target):
    raw_values, evidence = _os_declarations(record, repository_root)
    values = set(raw_values)
    if not target:
        state = "UNKNOWN"; reason = "No operating-system target was requested."
    elif not values:
        state = "UNKNOWN"; reason = f"No explicit OS support declaration was found for {target}."
    elif values & {"all", "any", "cross-platform", "cross_platform"} or values & OS_ALIASES.get(target, {target}):
        state = "PASS"; reason = f"Explicit metadata declares support for {target}; runtime behavior is not established."
    else:
        state = "BLOCKED"; reason = f"Explicit OS declarations do not include {target}."
    return {"target": target, "state": state, "declared_values": sorted(values), "evidence": evidence, "reason": reason, "missing_information": [] if state == "PASS" else ["runtime validation"] if state == "UNKNOWN" else [], "blocking_conditions": [reason] if state == "BLOCKED" else [], "recommended_next_action": "Run target-environment validation in a future phase." if state != "PASS" else "Retain this declaration as static evidence only."}


def assess_compatibility(record, repository_root, *, target_os=None, target_ai_platform=None):
    root = Path(repository_root).resolve()
    original_files = (record.get("physical") or {}).get("files", [])
    files = []
    unsafe_files = []
    for relative in original_files:
        if not isinstance(relative, str): continue
        try: _resolve_safe(root, relative); files.append(relative)
        except (OSError, ValueError) as exc: unsafe_files.append({"path": relative, "reason": str(exc)})
    runtime = _runtime(record)
    static = static_compatibility(files, root, dependencies=record.get("dependencies", []), runtime_requirements=runtime)
    ai_results = {}
    for name in AI_PLATFORMS:
        item = static.get(name, {})
        stored = (record.get("compatibility") or {}).get(name, {})
        status = "INCOMPATIBLE" if stored.get("status") == "INCOMPATIBLE" or item.get("status") == "INCOMPATIBLE" else item.get("status", stored.get("status", "UNVERIFIED"))
        state = {"VERIFIED": "PASS", "PARTIALLY_SUPPORTED": "REVIEW_REQUIRED", "INCOMPATIBLE": "BLOCKED", "UNVERIFIED": "UNKNOWN"}.get(status, "UNKNOWN")
        ai_results[name] = {"target": name, "state": state, "registry_status": status, "stored_registry_evidence": stored, "evidence": item.get("evidence", []), "runtime_requirements": item.get("detected_runtime_requirements", runtime), "missing_information": item.get("missing_requirements", []), "reason": item.get("reason", "No compatibility evidence is recorded."), "blocking_conditions": item.get("unsupported_features", []) if state == "BLOCKED" else [], "recommended_next_action": "Validate in the target AI platform; static structure is not runtime proof."}
    if target_ai_platform:
        target_ai_platform = AI_ALIASES.get(target_ai_platform.casefold())
    if target_ai_platform and target_ai_platform not in ai_results:
        selected_ai = {"target": target_ai_platform, "state": "NOT_APPLICABLE", "evidence": [], "runtime_requirements": [], "missing_information": ["Unsupported AI-platform target."], "reason": "No checker is registered for this target."}
    elif target_ai_platform:
        selected_ai = ai_results[target_ai_platform]
    else: selected_ai = None
    os_result = _os_result(record, repository_root, target_os)
    relevant = [item["state"] for item in (os_result, selected_ai) if item is not None and item.get("state") != "NOT_APPLICABLE"]
    if "BLOCKED" in relevant: overall = "BLOCKED"
    elif "REVIEW_REQUIRED" in relevant: overall = "REVIEW_REQUIRED"
    elif "UNKNOWN" in relevant or not relevant: overall = "UNKNOWN"
    else: overall = "PASS"
    target_status = {"PASS": "SUPPORTED", "BLOCKED": "INCOMPATIBLE"}.get(os_result["state"], "UNVERIFIED")
    return {"overall_state": overall, "target_status": target_status, "operating_system": os_result, "ai_platforms": ai_results, "selected_ai_platform": selected_ai, "runtime_requirements": runtime, "unsafe_or_unavailable_files": unsafe_files, "limitations": ["Compatibility is static structural evidence and does not guarantee runtime behavior.", "No component code or runtime was started."]}
