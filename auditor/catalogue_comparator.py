from __future__ import annotations
import json
import urllib.request
from datetime import datetime, timezone

BASE="https://www.aitmpl.com/api/v1/"
def fetch_version(timeout=20):
 req=urllib.request.Request(BASE+"version.json",headers={"User-Agent":"UAW-Auditor/0.1 (repository intelligence)"})
 with urllib.request.urlopen(req,timeout=timeout) as response: return json.loads(response.read())

def fetch_catalog(timeout=20):
 headers={"User-Agent":"UAW-Auditor/0.1 (repository intelligence)"}
 def get(url):
  req=urllib.request.Request(url,headers=headers)
  with urllib.request.urlopen(req,timeout=timeout) as response: return json.loads(response.read())
 version=get(BASE+"version.json")
 catalog=get(BASE+"catalog.json")
 return version,catalog

def compare_catalogue(components,version=None,catalog=None,error=None):
 if catalog is None:
  return {"status":"unavailable","checked_at":datetime.now(timezone.utc).isoformat(),"catalogue_version":version,"snapshot_date":(version or {}).get("generatedAt"),"categories":(version or {}).get("counts",{}),"official_count":(version or {}).get("count"),"error":str(error or "Catalogue data was not supplied"),"results":[],"counts":{}}
 official={x.get("id"):x for x in catalog.get("components",[]) if isinstance(x,dict) and x.get("id")}
 local={}
 for c in components: local.setdefault(c["id"],[]).append(c)
 results=[]
 for ident,rows in local.items():
  if ident not in official: status="extra"
  elif len(rows)>1: status="incomplete"
  else:
   remote=official[ident]
   same_name=rows[0]["name"].casefold()==str(remote.get("name","")).casefold()
   status="unverifiable" if not remote.get("contentHash") else ("modified" if not same_name else "unverifiable")
  results.append({"id":ident,"local_paths":[r["path"] for r in rows],"status":status,"official":official.get(ident)})
 for ident,remote in official.items():
  if ident not in local: results.append({"id":ident,"local_paths":[],"status":"missing","official":remote})
 counts={s:sum(r["status"]==s for r in results) for s in ("missing","extra","exact_match","modified","renamed","incomplete","unverifiable")}
 return {"status":"completed","catalogue_version":version,"snapshot_date":(version or {}).get("generatedAt"),"schema_version":catalog.get("schemaVersion"),"official_count":catalog.get("count",len(official)),"local_count":len(components),"categories":(version or {}).get("counts",{}),"counts":counts,"results":results}
