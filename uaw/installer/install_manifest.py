"""Redacted transaction manifest, separate from canonical registry records."""
from __future__ import annotations

from datetime import datetime, timezone

INSTALLER_VERSION = "3.4.0"


def build_install_manifest(*, transaction, plan, records, source_data, destinations, assessments, conflict_policy, installed_files=None, verification=None, actions=None, backups=None, target_platform=None, installation_ids=None):
    installed_files = installed_files or {}
    by_id = {row.get("id"): row for row in records}
    components = []
    for ident in sorted(source_data):
        row = by_id[ident]; assessment = assessments[ident]
        components.append({"component_id": ident, "name": row.get("name"), "category": row.get("category"), "component_type": row.get("type"), "version": row.get("version"), "source_root": str(source_data[ident]["root"]), "destination": str(destinations[ident]["path"]), "install_status": (actions or {}).get(ident, "INSTALL"), "files": installed_files.get(ident, source_data[ident]["files"]), "security": {"state": assessment["security"]["state"], "trust_state": assessment["security"]["trust_state"], "execution_eligibility": False}, "licence": {"state": assessment["licence"]["state"], "declaration": assessment["licence"].get("declaration")}, "compatibility": {"overall_state": assessment["compatibility"]["overall_state"]}})
    return {"manifest_version": "1.0", "transaction_id": transaction.id, "component_id": plan.get("component"), "component_name": plan.get("name"), "registry_version": plan.get("registry_version"), "installation_ids": installation_ids or {}, "destination_scope": next(iter(destinations.values()))["scope"] if destinations else None, "target_platform": target_platform, "destinations": {ident: str(item["path"]) for ident, item in sorted(destinations.items())}, "conflict_policy": conflict_policy, "replacement_backups": backups or [], "components": components, "verification": verification or {"passed": False, "files_verified": 0}, "state": transaction.state, "state_history": list(transaction.history), "installer_version": INSTALLER_VERSION, "installed_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z") if transaction.state == "INSTALLED" else None, "execution_eligible": False, "limitations": ["Installation copies files only; it does not execute or activate components.", "Persistent ownership and lifecycle records are stored separately from the component registry."]}
