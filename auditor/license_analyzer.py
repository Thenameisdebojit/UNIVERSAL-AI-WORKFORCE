from __future__ import annotations
import re
from pathlib import Path

LICENSE_NAMES={"license","license.md","license.txt","copying","notice"}
def is_license_filename(name):
 value=Path(name).name.casefold()
 return value.startswith(("license", "licence", "copying", "notice"))
def nearest_ancestor_licenses(component,root,directory_cache=None):
 root=Path(root).resolve()
 directory_cache={} if directory_cache is None else directory_cache
 primary=root/component["primary_file"]
 directory=primary if primary.is_dir() else primary.parent
 found=[]
 for parent in (directory,*directory.parents):
  if parent!=root and root not in parent.parents: break
  if parent not in directory_cache:
   try: directory_cache[parent]=[p.relative_to(root).as_posix() for p in parent.iterdir() if p.is_file() and is_license_filename(p.name)]
   except OSError: directory_cache[parent]=[]
  found.extend(directory_cache[parent])
  if found: break
  if parent==root: break
 return sorted(found)

def analyze_licenses(components,root):
 root=Path(root); rows=[]; directory_cache={}
 for c in components:
  files=[root/f for f in c.get("files",[])]
  declarations=c.get("metadata",{}).get("license") or c.get("license")
  license_files=[p.relative_to(root).as_posix() for p in files if is_license_filename(p.name)]
  if not declarations:
   for p in files:
    if p.name.lower() in {"source.md","source.txt","source.json","package.json"}:
     text=p.read_text(encoding="utf-8",errors="replace")[:20000]
     m=re.search(r"(?im)^\s*(?:license|licence)\s*[:=]\s*[\"']?([A-Za-z0-9.+-]+)",text)
     if m: declarations=m.group(1); break
  ancestors=nearest_ancestor_licenses(c,root,directory_cache)
  rows.append({"id":c["id"],"path":c["path"],"source_repository":c.get("source_repository"),"author":c.get("metadata",{}).get("author"),"license":declarations,"license_files":license_files,"ancestor_license_candidates":ancestors,"status":"declared" if declarations else ("license_file_only" if license_files else "unknown")})
 return rows
