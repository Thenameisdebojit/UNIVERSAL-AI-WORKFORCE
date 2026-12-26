"""Bounded static scanner for registry-listed files; never imports or executes them."""
from __future__ import annotations

import hashlib
import os
import stat
from pathlib import Path, PurePosixPath

from registry.integrity import IntegrityError, calculate_file_hash, verify_component_integrity
from uaw.installer.destination_validator import is_reparse_point

from . import content_risk_detector, credential_detector, dangerous_pattern_detector, obfuscation_detector
from .models import SCANNER_VERSION, finding

EXECUTABLE_SUFFIXES = {".py", ".pyw", ".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".exe", ".dll", ".so", ".dylib"}
TEXT_SUFFIXES = {".md", ".mdx", ".rst", ".txt", ".py", ".pyw", ".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".json", ".jsonc", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env", ".xml", ".html", ".htm", ".sql", ".properties", ".gradle", ".rb", ".go", ".rs", ".java", ".php", ".c", ".h", ".cpp", ".cs", ".swift", ".kt", ".dockerfile", ".makefile"}


def _link(path):
    return is_reparse_point(path)


def _resolve_safe(root: Path, relative: str, *, regular=True):
    raw = relative.replace("\\", "/"); rel = PurePosixPath(raw)
    if rel.is_absolute() or (len(raw) > 1 and raw[1] == ":") or any(part in {"..", ""} for part in rel.parts):
        raise IntegrityError(f"unsafe component file path: {relative}")
    candidate = root.joinpath(*rel.parts); cursor = root
    for part in rel.parts:
        cursor /= part
        if _link(cursor): raise IntegrityError(f"symlink or junction in component file path: {relative}")
    resolved = candidate.resolve(strict=True)
    resolved.relative_to(root)
    if regular and not stat.S_ISREG(resolved.stat().st_mode): raise IntegrityError(f"component path is not a regular file: {relative}")
    return resolved


def _verify_record_integrity(root, record):
    physical, manifest = record.get("physical") or {}, record.get("integrity") or {}
    raw = physical.get("path")
    if not isinstance(raw, str): return {"valid": False, "error": "physical path is missing"}
    try:
        source = _resolve_safe(root, raw, regular=False)
        if source.is_dir(): tree_root, files = source, None
        else:
            primary = physical.get("primary_file")
            if not isinstance(primary, str): return {"valid": False, "error": "primary file is missing"}
            primary_path = _resolve_safe(root, primary); tree_root = primary_path.parent
            files = [entry.get("path") for entry in manifest.get("files", [])]
        return verify_component_integrity(tree_root, {**manifest, "component_id": record.get("id")}, files)
    except (OSError, ValueError, IntegrityError) as exc:
        return {"valid": False, "error": str(exc)}


class SecurityScanner:
    def __init__(self, repository_root, *, max_file_bytes=2_000_000):
        self.root = Path(repository_root).resolve()
        self.max_file_bytes = max_file_bytes
        self._analysis_cache = {}

    def scan(self, record, *, integrity=None):
        findings, scanned, skipped, complete = [], [], [], True
        physical = record.get("physical") or {}
        paths = physical.get("files") or ([physical.get("primary_file")] if physical.get("primary_file") else [])
        seen = set()
        for relative in sorted(set(x for x in paths if isinstance(x, str))):
            try: path = _resolve_safe(self.root, relative)
            except (OSError, ValueError, IntegrityError) as exc:
                complete = False; skipped.append({"path": relative, "reason": str(exc), "code": "UNSAFE_OR_MISSING_FILE"}); continue
            if path in seen: continue
            seen.add(path)
            try:
                info = path.stat()
                if info.st_size > self.max_file_bytes:
                    complete = False; skipped.append({"path": relative, "reason": "file exceeds static scan size limit", "code": "FILE_TOO_LARGE"}); continue
                data = path.read_bytes()
            except OSError as exc:
                complete = False; skipped.append({"path": relative, "reason": f"file could not be read: {type(exc).__name__}", "code": "READ_ERROR"}); continue
            digest = hashlib.sha256(data).hexdigest()
            suffix = path.suffix.casefold()
            scanned.append({"path": relative, "size": len(data), "sha256": digest})
            executable_magic = data.startswith((b"MZ", b"\x7fELF", b"\xfe\xed\xfa\xce", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"))
            if suffix in {".exe", ".dll", ".so", ".dylib"} or executable_magic:
                findings.append({**finding("EMBEDDED_EXECUTABLE_PAYLOAD", "executable_payload", "HIGH", "high", None, "A native executable payload is present and was not executed."), "component_id": record.get("id"), "path": relative})
                continue
            if suffix not in TEXT_SUFFIXES:
                skipped.append({"path": relative, "reason": "non-text asset; no text heuristic was applied", "code": "NON_TEXT_ASSET"}); continue
            try: text = data.decode("utf-8")
            except UnicodeDecodeError:
                skipped.append({"path": relative, "reason": "file is not valid UTF-8 text", "code": "NON_TEXT_ASSET"}); continue
            key = (digest, suffix)
            local = self._analysis_cache.get(key)
            if local is None:
                local = credential_detector.detect(text) + dangerous_pattern_detector.detect(text, suffix) + content_risk_detector.detect(text, suffix) + obfuscation_detector.detect(text, suffix)
                self._analysis_cache[key] = local
            findings.extend({**item, "component_id": record.get("id"), "path": relative} for item in local)
        integrity = integrity if integrity is not None else _verify_record_integrity(self.root, record)
        findings.sort(key=lambda item: (item.get("path", ""), item.get("line") or 0, item.get("category", ""), item.get("code", "")))
        skipped.sort(key=lambda item: (item["path"], item["code"]))
        return {"component_id": record.get("id"), "scanner_version": SCANNER_VERSION, "complete": complete, "files_scanned": scanned, "files_skipped": skipped, "integrity": integrity, "findings": findings, "finding_count": len(findings), "limitations": ["Static patterns can produce false positives and can miss malicious behavior.", "No component code, scripts, prompts, hooks, MCP servers, or external services were run.", "Only bounded UTF-8 text files listed by the registry were heuristically analyzed; non-text assets were not decoded."]}

    def scan_many(self, records, *, progress=None):
        results = []
        total = len(records)
        for index, record in enumerate(records, 1):
            results.append(self.scan(record))
            if progress: progress(index, total, record.get("id"))
        return results
