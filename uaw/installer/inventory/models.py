"""Inventory value types and deterministic ownership manifests."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class FileOwnership:
    relative_path: str
    absolute_path: str
    file_size: int
    sha256: str


def ownership_manifest(row, files):
    payload = {
        "installation_id": row["installation_id"],
        "component_id": row["component_id"],
        "destination_path": row["destination_path"],
        "transaction_id": row["transaction_id"],
        "files": [{"relative_path": item["relative_path"], "absolute_path": item["absolute_path"], "file_size": item["file_size"], "sha256": item["sha256"]} for item in sorted(files, key=lambda value: value["relative_path"])],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
