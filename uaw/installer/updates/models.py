from __future__ import annotations

import hashlib
import json


def plan_id(payload):
    value = {key: item for key, item in payload.items() if key != "plan_id"}
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return "uaw-update-plan:" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def manifest_hash(row, files):
    value = {"installation_id": row["installation_id"], "component_id": row["component_id"], "destination_path": row["destination_path"], "transaction_id": row.get("transaction_id"), "files": [{"relative_path": item["relative_path"], "absolute_path": item["absolute_path"], "file_size": item["file_size"], "sha256": item["sha256"]} for item in sorted(files, key=lambda item: item["relative_path"])]}
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()

