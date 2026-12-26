from __future__ import annotations
import json
import re
import tomllib
from pathlib import Path
from .scanner import _parse_frontmatter

def validate_component(component: dict, root: str | Path) -> list[dict]:
    root = Path(root)
    primary = root / component["primary_file"]
    kind = component["type"]
    findings = []
    def add(code, severity, message):
        findings.append({"code": code, "severity": severity, "message": message})
    text = primary.read_text(encoding="utf-8", errors="replace") if primary.exists() else ""
    if kind == "skills":
        meta, error = _parse_frontmatter(text)
        if error: add("SKILL_FRONTMATTER", "HIGH", error)
        if not meta.get("name"): add("SKILL_NAME", "MEDIUM", "Skill name metadata is missing")
        if not meta.get("description"): add("SKILL_DESCRIPTION", "MEDIUM", "Skill description metadata is missing")
        references = re.findall(r"\[[^\]]*\]\(([^)]+)\)|(?:^|\s)(?:`)?((?:\.\.?/)[\w./-]+)(?:`)?", text)
        linked = [a or b for a,b in references]
        for ref in linked:
            if ref.startswith(("http://", "https://", "#")): continue
            candidate = (primary.parent / ref.split("#",1)[0]).resolve()
            if not candidate.exists(): add("BROKEN_REFERENCE", "LOW", f"Relative reference does not exist: {ref}")
        if not component["files"]: add("SKILL_EMPTY", "HIGH", "Skill has no readable files")
    elif kind in {"hooks", "mcps", "settings", "plugins", "mods", "loops"}:
        suffix=primary.suffix.lower()
        if suffix==".json":
            try:
                obj = json.loads(text)
                if not isinstance(obj, dict): add("JSON_SHAPE", "MEDIUM", "Expected a JSON object")
                if kind == "hooks" and isinstance(obj, dict) and "hooks" not in obj and "command" not in obj and "description" not in obj:
                    add("HOOK_STRUCTURE", "LOW", "No recognized hook configuration fields found")
                if kind == "mcps" and isinstance(obj, dict) and not any(k in obj for k in ("mcpServers", "command", "server", "name", "description")):
                    add("MCP_STRUCTURE", "LOW", "No common MCP configuration fields found")
            except json.JSONDecodeError as exc: add("INVALID_JSON", "HIGH", f"Invalid JSON at line {exc.lineno}, column {exc.colno}")
        elif suffix==".toml":
            try: tomllib.loads(text)
            except tomllib.TOMLDecodeError as exc: add("INVALID_TOML", "HIGH", f"Invalid TOML: {exc}")
        elif suffix in {".yaml", ".yml"}:
            if "\t" in text: add("INVALID_YAML", "HIGH", "Tabs are not valid YAML indentation")
            if text.count("\"\"")%2 or text.count("'")%2: add("INVALID_YAML", "HIGH", "Unbalanced quoted scalar")
    elif kind in {"agents", "commands"}:
        if not text.strip(): add("EMPTY_COMPONENT", "HIGH", "Component file is empty")
        if kind == "agents" and len(text.strip()) < 30: add("AGENT_DESCRIPTION", "MEDIUM", "Agent content is too short to establish a useful description")
        if kind == "agents" and text.startswith("---"):
            meta,error=_parse_frontmatter(text)
            if error: add("AGENT_FRONTMATTER", "MEDIUM", error)
            if not meta.get("description"): add("AGENT_DESCRIPTION", "LOW", "Agent frontmatter has no description field")
    return findings

def validate_all(components, root):
    return [{"id": c["id"], "path": c["path"], "findings": validate_component(c, root)} for c in components]
