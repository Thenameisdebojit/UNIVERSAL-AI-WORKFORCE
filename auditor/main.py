from __future__ import annotations
import argparse
import json
from pathlib import Path
from .scanner import scan_repository
from .validator import validate_all
from .duplicate_detector import find_duplicates
from .integrity_checker import check_integrity
from .security_analyzer import analyze_security
from .license_analyzer import analyze_licenses
from .catalogue_comparator import fetch_catalog, fetch_version, compare_catalogue
from .report_generator import write_reports, write_json

def build_parser():
 p=argparse.ArgumentParser(description="Static repository component auditor")
 p.add_argument("command",choices=["scan","inventory","validate","duplicates","security","licenses","compare","report","full-audit"])
 p.add_argument("--root",type=Path,default=Path.cwd(),help="Repository root (default: current directory)")
 p.add_argument("--output",type=Path,help="Report directory (default: repository root)")
 p.add_argument("--offline",action="store_true",help="Skip official catalogue network requests")
 return p

def main(argv=None):
 args=build_parser().parse_args(argv); root=args.root.resolve(); out=(args.output or root).resolve()
 components=scan_repository(root)
 print(f"Discovered {len(components)} components", flush=True)
 if args.command=="scan":
  print(json.dumps({"count":len(components),"counts_by_type":{t:sum(c["type"]==t for c in components) for t in sorted({c["type"] for c in components})}},indent=2)); return 0
 if args.command=="inventory":
  out.mkdir(parents=True,exist_ok=True); target=out/"COMPONENT_INVENTORY.json"
  if target.exists(): raise FileExistsError(f"Refusing to overwrite {target}")
  write_json(target,{"count":len(components),"components":components}); print(f"Wrote {len(components)} components to {target}"); return 0
 if args.command=="validate": print(json.dumps(validate_all(components,root),indent=2)); return 0
 if args.command=="duplicates": print(json.dumps(find_duplicates(components),indent=2)); return 0
 if args.command=="security": print(json.dumps(analyze_security(components,root),indent=2)); return 0
 if args.command=="licenses": print(json.dumps(analyze_licenses(components,root),indent=2)); return 0
 if args.command=="compare":
  try:
   if args.offline: raise RuntimeError("Catalogue fetch skipped by --offline")
   version,catalog=fetch_catalog(); catalogue=compare_catalogue(components,version,catalog)
  except Exception as exc: catalogue=compare_catalogue(components,error=f"{type(exc).__name__}: {exc}")
  print(json.dumps(catalogue,indent=2)); return 0
 if args.command in {"report","full-audit"}:
  validation=validate_all(components,root)
  print("Validated components", flush=True)
  duplicates=find_duplicates(components)
  print(f"Compared duplicate candidates ({len(duplicates)} groups)", flush=True)
  security=analyze_security(components,root)
  print(f"Completed static security inspection ({len(security)} findings)", flush=True)
  licenses=analyze_licenses(components,root)
  integrity=check_integrity(components,root)
  catalogue=None
  try:
   if args.offline: raise RuntimeError("Catalogue metadata request skipped by --offline")
   version=fetch_version()
   catalogue=compare_catalogue(components,version,error="Only version metadata was requested; the full catalogue body was not fetched.")
  except Exception as exc: catalogue=compare_catalogue(components,error=f"{type(exc).__name__}: {exc}")
  write_reports(out,components,validation,duplicates,security,licenses,catalogue or compare_catalogue(components,error="Not requested"),integrity)
  print(f"Wrote 8 reports under {out}"); return 0
 return 0

if __name__=="__main__": raise SystemExit(main())
