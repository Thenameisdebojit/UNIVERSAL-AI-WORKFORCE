from __future__ import annotations
import re
from pathlib import Path

PATTERNS=[
 ("CRITICAL","POSSIBLE_SECRET",re.compile(r"(?i)\b(?:api[_-]?key|secret|token|password)\b\s*[:=]\s*['\"]([A-Za-z0-9_./+=-]{20,})['\"]")),
 ("HIGH","PRIVATE_KEY",re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
 ("HIGH","DESTRUCTIVE_FILESYSTEM",re.compile(r"(?i)\b(?:rm\s+-rf|rmdir\s+/s|Remove-Item\s+.*-Recurse|shutil\.rmtree|mkfs\.|dd\s+if=)")),
 ("HIGH","SHELL_EXECUTION",re.compile(r"(?i)\b(?:subprocess\.(?:run|Popen|call)|os\.system|eval\s*\(|exec\s*\()")),
 ("MEDIUM","NETWORK_OPERATION",re.compile(r"(?i)\b(?:curl|wget|Invoke-WebRequest|requests\.(?:get|post)|urllib\.request)\b")),
 ("MEDIUM","SUSPICIOUS_DOWNLOAD_EXECUTE",re.compile(r"(?i)(?:curl|wget)[^\n]{0,200}\|\s*(?:sh|bash)|(?:iex|Invoke-Expression)[^\n]{0,150}(?:download|webrequest)")),
]
EXECUTABLE={".py",".sh",".bash",".ps1",".js",".ts",".mjs",".cjs"}
CONFIG={".json",".yaml",".yml",".toml",".env",".ini",".cfg",".xml"}

def analyze_security(components, root, max_bytes=2_000_000):
 root=Path(root); findings=[]; seen=set()
 for c in components:
  for rel in c.get("files",[]):
   p=root/rel
   if p.suffix.lower() not in EXECUTABLE|CONFIG and rel!=c.get("primary_file"):
    continue
   if p in seen: continue
   seen.add(p)
   try:
    if p.stat().st_size>max_bytes: continue
    text=p.read_text(encoding="utf-8",errors="replace")
   except OSError: continue
   for line_no,line in enumerate(text.splitlines(),1):
    for severity,code,pattern in PATTERNS:
     if pattern.search(line):
      markdown_example=p.suffix.lower()==".md" and code not in {"POSSIBLE_SECRET","PRIVATE_KEY"}
      finding_severity="INFORMATIONAL" if markdown_example else severity
      message="Pattern appears in Markdown documentation and is not evidence of execution; source excerpt omitted." if markdown_example else "Potentially sensitive or risky pattern detected; source excerpt omitted."
      findings.append({"component_id":c["id"],"path":rel,"line":line_no,"severity":finding_severity,"code":code,"message":message})
   if p.suffix.lower() in EXECUTABLE and p.name.lower() not in {"readme.md"}:
    findings.append({"component_id":c["id"],"path":rel,"line":None,"severity":"INFORMATIONAL","code":"EXECUTABLE_SOURCE","message":"Executable source file is present; it was inspected statically and not run."})
 return findings
