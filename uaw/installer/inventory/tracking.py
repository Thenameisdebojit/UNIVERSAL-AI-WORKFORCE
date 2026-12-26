"""Build persisted ownership records for a committed Phase 3.4 transaction."""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from uaw.security.provenance import safe_source_url


def build_pending_install(transaction_id, *, plan, records, source_data, destinations, actions, target_platform):
    by_id = {row.get("id"): row for row in records}
    installations = []
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    for ident in sorted(source_data):
        if actions.get(ident) != "INSTALL": continue
        row = by_id[ident]
        destination = destinations[ident]["path"]
        provenance = row.get("provenance") or {}
        files = [{"relative_path": item["path"], "absolute_path": str(destination.joinpath(*item["path"].split("/"))), "file_size": item["size"], "sha256": item["sha256"]} for item in source_data[ident]["files"]]
        installations.append({"installation": {"installation_id": "uaw-install:" + uuid4().hex, "component_id": ident, "logical_component_id": row.get("logical_id"), "component_name": row.get("name") or ident, "component_category": row.get("category"), "installed_version": row.get("version"), "source_reference": safe_source_url(provenance.get("source_repository")), "provenance_json": {"verification_status": provenance.get("verification_status"), "original_author": provenance.get("original_author"), "source_commit": provenance.get("source_commit")}, "destination_path": str(destination), "installation_scope": destinations[ident].get("scope"), "target_platform": target_platform, "transaction_id": transaction_id, "installed_at": now}, "files": files})
    return {"transaction_id": transaction_id, "transaction_type": "install", "component_id": plan.get("component"), "source_root": str(source_data[plan.get("component")]["root"]) if plan.get("component") in source_data else None, "target_destination": str(destinations[plan.get("component")]["path"]) if plan.get("component") in destinations else None, "installations": installations, "status": "PENDING", "file_states": {}}
