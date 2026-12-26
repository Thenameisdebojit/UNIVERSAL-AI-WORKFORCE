from __future__ import annotations
from collections import defaultdict
from difflib import SequenceMatcher
import re

def _norm(value): return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()

def _support_paths(component):
    primary=component.get("primary_file")
    base=primary.rsplit("/",1)[0] if primary and "/" in primary else ""
    result=[]
    for path in component.get("files",[]):
        if path==primary: continue
        result.append(path[len(base)+1:] if base and path.startswith(base+"/") else path)
    return sorted(result)

def find_duplicates(components, similarity_threshold=0.88):
    exact = defaultdict(list); ids = defaultdict(list); names = defaultdict(list)
    for c in components:
        exact[c["content_hash"]].append(c)
        ids[c["id"].lower()].append(c)
        names[_norm(c.get("name", ""))].append(c)
    groups=[]
    for strategy, mapping in (("identical_primary_file", exact), ("duplicate_id", ids)):
        for key, rows in mapping.items():
            if len(rows)>1:
                complete = all(set(r.get("files", [])) == {r.get("primary_file")} for r in rows)
                support=[_support_paths(r) for r in rows]
                shared=set(support[0])
                for items in support[1:]: shared.intersection_update(items)
                groups.append({"kind":"duplicate","strategy":strategy,"evidence":"all_component_files_identical" if complete else "primary_file_matches_supporting_tree_unverified","supporting_path_sets_equal":len({tuple(x) for x in support})==1,"shared_supporting_paths":sorted(shared),"key":key,"components":[{"id":r["id"],"path":r["path"],"primary_file":r.get("primary_file"),"file_count":len(r.get("files", [])),"supporting_files":_support_paths(r)} for r in rows]})
    # Build a sparse candidate index. This avoids comparing every description
    # against every other description in large archives.
    by_type=defaultdict(list)
    for c in components: by_type[c["type"]].append(c)
    candidate_pairs=set()
    for rows in by_type.values():
        token_index=defaultdict(list)
        for idx,c in enumerate(rows):
            # Names are checked broadly; descriptions contribute rare terms
            # only, which keeps archives with thousands of skills tractable.
            tokens=set(_norm(c["name"]).split())
            tokens.update(t for t in set(_norm(c.get("description", "")).split()) if len(t)>4)
            for token in tokens:
                if len(token)>2: token_index[token].append(idx)
        for token in sorted(token_index):
            indices=token_index[token]
            if len(indices)>1 and len(indices)<=12:
                for pos,i in enumerate(indices):
                    for j in indices[pos+1:]:
                        if len(candidate_pairs)>=5000: break
                        candidate_pairs.add((i,j))
                    if len(candidate_pairs)>=5000: break
        for i,j in sorted(candidate_pairs):
            if j>=len(rows): continue
            left,right=rows[i],rows[j]
            if left["type"]!=right["type"]: continue
            left_name=_norm(left["name"]); right_name=_norm(right["name"])
            name_score=SequenceMatcher(None,left_name,right_name).ratio() if left_name[:1]==right_name[:1] else 0.0
            a=_norm(left.get("description", "")); b=_norm(right.get("description", ""))
            if a and b and abs(len(a)-len(b)) <= max(12, int(max(len(a),len(b))*0.12)):
                at=set(a.split()); bt=set(b.split()); union=at|bt
                overlap=len(at&bt)/len(union) if union else 0
                desc_score=SequenceMatcher(None,a,b).ratio() if overlap>=0.68 else 0.0
            else: desc_score=0.0
            if name_score>=similarity_threshold or desc_score>=similarity_threshold:
                groups.append({"kind":"potentially_similar","strategy":"name_or_description_similarity","similarity":round(max(name_score,desc_score),3),"components":[{"id":left["id"],"path":left["path"]},{"id":right["id"],"path":right["path"]}]})
        candidate_pairs.clear()
    return groups
