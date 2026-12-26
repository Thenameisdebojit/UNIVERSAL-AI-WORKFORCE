from __future__ import annotations
import hashlib
from pathlib import Path

def check_integrity(components, root):
    root=Path(root); findings=[]
    for c in components:
        for rel, expected in c.get("file_hashes",{}).items():
            path=root/rel
            try: actual=hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError: actual=None
            if actual!=expected: findings.append({"id":c["id"],"path":rel,"status":"missing" if actual is None else "changed"})
    return findings
