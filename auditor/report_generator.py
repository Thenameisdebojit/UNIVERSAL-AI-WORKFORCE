from __future__ import annotations
import json
import re
from datetime import datetime, timezone
from pathlib import Path

REPORTS={"audit":"AUDIT_REPORT.md","inventory":"COMPONENT_INVENTORY.json","duplicates":"DUPLICATE_COMPONENTS.json","missing":"MISSING_COMPONENTS.json","invalid":"INVALID_COMPONENTS.json","licenses":"LICENSE_AUDIT.md","security":"SECURITY_AUDIT.md","catalogue":"CATALOGUE_COMPARISON.json"}

SECRET_PATTERNS=(
 re.compile(r"(?i)(\b(?:api[_-]?key|secret|token|password|access[_-]?key)\b\s*[:=]\s*)(['\"]?)[A-Za-z0-9_./+=-]{8,}\2"),
 re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
 re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]*?-----END (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)
def redact(value):
 if isinstance(value,str):
  value=SECRET_PATTERNS[0].sub(r"\1\2[REDACTED]\2",value)
  value=SECRET_PATTERNS[1].sub("[REDACTED AWS KEY]",value)
  return SECRET_PATTERNS[2].sub("[REDACTED PRIVATE KEY]",value)
 if isinstance(value,list): return [redact(x) for x in value]
 if isinstance(value,dict): return {k:redact(v) for k,v in value.items()}
 return value
def write_json(path,data): path.write_text(json.dumps(redact(data),indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def write_reports(out,components,validation,duplicates,security,licenses,catalogue,integrity):
 out=Path(out); out.mkdir(parents=True,exist_ok=True)
 # Never replace pre-existing user files.
 targets={k:out/v for k,v in REPORTS.items()}
 conflicts=[p.name for p in targets.values() if p.exists()]
 if conflicts: raise FileExistsError("Refusing to overwrite existing report(s): "+", ".join(conflicts))
 invalid=[v for v in validation if v["findings"]]
 write_json(targets["inventory"],{"generated_at":datetime.now(timezone.utc).isoformat(),"count":len(components),"counts_by_type":{t:sum(c["type"]==t for c in components) for t in sorted({c["type"] for c in components})},"components":components})
 write_json(targets["duplicates"],{"count":len(duplicates),"duplicates":duplicates})
 write_json(targets["missing"],{"status":catalogue.get("status"),"components":[r for r in catalogue.get("results",[]) if r.get("status")=="missing"]})
 write_json(targets["invalid"],{"count":len(invalid),"components":invalid})
 write_json(targets["catalogue"],catalogue)
 license_lines=["# Licence audit","",f"Components scanned: {len(licenses)}","", "Unknown licence status is not an assertion that a component is unlicensed.",""]
 license_lines += [f"- **{x['status']}** — `{x['id']}` ({x['path']}); licence: `{x.get('license') or 'unknown'}`; source: `{x.get('source_repository') or 'unknown'}`; author: `{x.get('author') or 'unknown'}`" for x in licenses]
 targets["licenses"].write_text(redact("\n".join(license_lines)+"\n"),encoding="utf-8")
 sev={s:sum(x["severity"]==s for x in security) for s in ("CRITICAL","HIGH","MEDIUM","LOW","INFORMATIONAL")}
 targets["security"].write_text(redact("# Static security audit\n\nNo component code was executed. Findings omit source excerpts and possible credential values.\n\n"+"\n".join(f"- **{s}:** {n}" for s,n in sev.items())+"\n\n"+"\n".join(f"- **{x['severity']} {x['code']}** — `{x['path']}` (line {x['line'] or '?'}, `{x['component_id']}`): {x['message']}" for x in security)+"\n"),encoding="utf-8")
 counts={t:sum(c["type"]==t for c in components) for t in sorted({c["type"] for c in components})}
 validation_count=sum(len(x["findings"]) for x in validation)
 cat_version=catalogue.get("catalogue_version") or {}
 cat_label=f"{cat_version.get('schemaVersion', 'unknown')} ({catalogue.get('snapshot_date') or 'date unavailable'})" if cat_version else "unavailable"
 license_status={s:sum(x.get("status")==s for x in licenses) for s in ("declared","license_file_only","unknown")}
 targets["audit"].write_text(redact("# Repository intelligence audit\n\n"+f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n"+f"Components discovered: **{len(components)}**\n\n"+"## Components by category\n\n"+"\n".join(f"- {k}: {v}" for k,v in counts.items())+"\n\n"+f"Validation: {validation_count} findings across {len(invalid)} components.\n\n"+f"Duplicate groups: {len(duplicates)}. Integrity changes: {len(integrity)}.\n\n"+f"Licensing: {license_status['declared']} declared, {license_status['license_file_only']} file-only, {license_status['unknown']} unknown.\n\n"+f"Catalogue status: {catalogue.get('status')}; version snapshot: {cat_label}. Component comparison: {'completed' if catalogue.get('status')=='completed' else 'not completed'}.\n\n"+f"Security findings: {len(security)}.\n\nSee the JSON inventory and focused reports for details.\n"),encoding="utf-8")
