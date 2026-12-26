"""Conservative, evidence-rich static platform compatibility assessment."""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

PLATFORMS = ("claude_code", "openai_codex", "gemini_cli", "opencode", "cursor")


def _read_json(root: Path | None, relative: str):
    if root is None:
        return None, "file content unavailable"
    try:
        path = root.joinpath(*PurePosixPath(relative).parts).resolve(strict=True)
        path.relative_to(root)
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return None, f"invalid JSON configuration: {type(exc).__name__}"
    return value, None


def _read_text(root: Path | None, relative: str):
    if root is None:
        return ""
    try:
        path = root.joinpath(*PurePosixPath(relative).parts).resolve(strict=True)
        path.relative_to(root)
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""


def compatibility(files: list[str], repository_root: str | Path | None = None, dependencies: list | None = None, runtime_requirements: list | None = None) -> dict:
    normalized_set = set()
    for value in files:
        raw = str(value).replace("\\", "/")
        item = PurePosixPath(raw)
        if item.is_absolute() or any(part == ".." for part in item.parts) or (len(raw) > 1 and raw[1] == ":"):
            raise ValueError(f"unsafe compatibility file path: {value}")
        normalized_set.add(item.as_posix())
    normalized = sorted(normalized_set)
    root = Path(repository_root).resolve() if repository_root is not None else None
    results = {}
    for platform in PLATFORMS:
        evidence, missing, unsupported, reasons = [], [], [], []
        invalid = False
        indeterminate = False
        detected_runtime = list(runtime_requirements or [])
        if platform == "claude_code":
            manifests = [p for p in normalized if p.casefold().endswith(".claude-plugin/plugin.json")]
            skill_files = [p for p in normalized if Path(p).name.casefold() == "skill.md"]
            if manifests:
                for path in manifests:
                    data, error = _read_json(root, path); evidence.append(path)
                    if error == "file content unavailable": indeterminate = True; reasons.append(error)
                    elif error: invalid = True; reasons.append(error)
                    elif isinstance(data, dict) and isinstance(data.get("name"), str) and data["name"].strip(): reasons.append("Claude plugin manifest has a non-empty name")
                    else: invalid = True; reasons.append("Claude plugin manifest lacks required name")
            elif skill_files:
                for path in skill_files:
                    text = _read_text(root, path)
                    front = text.split("---", 2)[1] if text.startswith("---") and text.count("---") >= 2 else ""
                    evidence.append(path)
                    if "name:" in front and "description:" in front: reasons.append("SKILL.md has name and description frontmatter")
                    elif root is None: indeterminate = True; reasons.append("file content unavailable")
                    else: invalid = True; reasons.append("SKILL.md is missing required name/description frontmatter")
            else: missing.append("Claude plugin.json or valid SKILL.md frontmatter")
        elif platform == "openai_codex":
            found = [p for p in normalized if Path(p).name.casefold() == "agents.md" or "/.codex/" in f"/{p.casefold()}/"]
            if found:
                for path in found:
                    evidence.append(path)
                    if _read_text(root, path).strip(): reasons.append("Codex instruction/configuration file is present and non-empty")
                    elif root is None: indeterminate = True; reasons.append("file content unavailable")
                    else: invalid = True; reasons.append("Codex marker file is empty or unreadable")
            else: missing.append("non-empty AGENTS.md or .codex configuration")
        elif platform == "gemini_cli":
            manifests = [p for p in normalized if Path(p).name.casefold() == "gemini-extension.json"]
            if manifests:
                for path in manifests:
                    data, error = _read_json(root, path); evidence.append(path)
                    if error == "file content unavailable": indeterminate = True; reasons.append(error)
                    elif error: invalid = True; reasons.append(error)
                    elif isinstance(data, dict) and isinstance(data.get("name"), str) and data["name"].strip(): reasons.append("Gemini extension manifest has a non-empty name")
                    else: invalid = True; reasons.append("Gemini extension manifest lacks required name")
            else: missing.append("valid gemini-extension.json")
        elif platform == "opencode":
            configs = [p for p in normalized if Path(p).name.casefold() == "opencode.json" or "/.opencode/" in f"/{p.casefold()}/"]
            if configs:
                for path in configs:
                    evidence.append(path)
                    if Path(path).suffix.casefold() == ".json":
                        data, error = _read_json(root, path)
                        if error == "file content unavailable": indeterminate = True; reasons.append(error)
                        elif error: invalid = True; reasons.append(error)
                        elif isinstance(data, dict): reasons.append("OpenCode JSON configuration is an object")
                        else: invalid = True; reasons.append("OpenCode configuration must be a JSON object")
                    elif _read_text(root, path).strip(): reasons.append("OpenCode component file is non-empty")
                    elif root is None: indeterminate = True; reasons.append("file content unavailable")
                    else: invalid = True; reasons.append("OpenCode component file is empty or unreadable")
            else: missing.append("opencode.json or .opencode component file")
        else:
            rules = [p for p in normalized if ".cursor/rules/" in f"/{p.casefold()}/" and p.casefold().endswith(".mdc")]
            legacy = [p for p in normalized if Path(p).name.casefold() == ".cursorrules"]
            if rules or legacy:
                for path in rules + legacy:
                    text = _read_text(root, path); evidence.append(path)
                    has_frontmatter = text.startswith("---") and text.count("---") >= 2
                    valid = bool(text.strip()) and (path.casefold().endswith(".cursorrules") or (has_frontmatter and "description:" in text.split("---", 2)[1]))
                    if valid: reasons.append("Cursor rule file contains non-empty rule content")
                    elif root is None: indeterminate = True; reasons.append("file content unavailable")
                    else: invalid = True; reasons.append("Cursor rule is empty or lacks description frontmatter")
            else: missing.append("non-empty .cursor/rules/*.mdc or .cursorrules")
        if invalid:
            status = "INCOMPATIBLE"
        elif evidence and not indeterminate:
            status = "PARTIALLY_SUPPORTED"
            if dependencies: reasons.append("declared dependencies are recorded; runtime availability is not checked")
            if not detected_runtime: missing.append("runtime requirements are not established")
            reasons.append("static structure is present; functional compatibility is not established")
        else:
            status = "UNVERIFIED"; reasons.append("no sufficient platform-specific structural evidence")
        results[platform] = {"platform": platform, "status": status, "evidence": evidence, "missing_requirements": missing, "unsupported_features": unsupported, "detected_runtime_requirements": detected_runtime, "reason": "; ".join(reasons)}
    return results
