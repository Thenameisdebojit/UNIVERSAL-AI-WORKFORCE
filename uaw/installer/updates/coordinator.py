"""Dependency-aware coordination for a set of already tracked updates.

This is a journaled sequence of ordinary single-install updates. It does not
claim filesystem/database atomicity; on failure it attempts reverse rollback.
"""
from __future__ import annotations

import json
from uuid import uuid4

from uaw.installer.exceptions import InstallationConflict

from .detector import detect_updates
from .engine import UpdateEngine
from .rollback import RollbackEngine


class MultiUpdateCoordinator:
    def __init__(self, repository, records, repository_root):
        self.repository = repository
        self.records = list(records)
        self.root = repository_root
        self.engine = UpdateEngine(repository, self.records, repository_root)

    def plan(self, *, scope=None, platform=None, category=None, include_optional=False):
        detected = detect_updates(self.repository, self.records, scope=scope, platform=platform, category=category)
        selected = [item for item in detected if item.get("status") == "UPDATE_AVAILABLE"]
        targets = set()
        for item in selected:
            result = self.engine.plan(item["installation_id"], include_optional=include_optional)
            if result.get("target_component_id"):
                targets.add(result["target_component_id"])
        plans = [self.engine.plan(item["installation_id"], include_optional=include_optional, planned_targets=targets) for item in selected]
        by_target = {p.get("target_component_id"): p for p in plans if p.get("target_component_id")}
        # Derive a deterministic dependency-first order from each resolved graph.
        deps = {target: set() for target in by_target}
        for p in plans:
            target = p.get("target_component_id")
            if target not in deps: continue
            for node in p.get("dependencies", {}).get("nodes", []):
                dep = node.get("component_id")
                if dep in deps and dep != target:
                    deps[target].add(dep)
        order, active, done = [], set(), set()
        cycle = False
        def visit(node):
            nonlocal cycle
            if node in done: return
            if node in active:
                cycle = True
                return
            active.add(node)
            for dep in sorted(deps.get(node, ())): visit(dep)
            active.remove(node); done.add(node); order.append(node)
        for target in sorted(deps): visit(target)
        target_to_installations = {}
        for p in plans:
            if p.get("target_component_id"):
                target_to_installations.setdefault(p["target_component_id"], []).append(p["installation_id"])
        installation_order = [installation_id for target in order for installation_id in sorted(target_to_installations.get(target, []))]
        blockers = [f"{p['installation_id']}: {reason}" for p in plans for reason in p.get("blockers", [])]
        if cycle: blockers.append("coordinated update dependency graph contains a cycle")
        for item in detected:
            if item.get("status") not in {"UPDATE_AVAILABLE", "UP_TO_DATE"}:
                blockers.append(f"{item['installation_id']}: detection status is {item.get('status')}")
        return {"eligible": bool(plans) and not blockers, "plans": plans, "installation_order": installation_order,
                "dependency_order": order, "blockers": sorted(set(blockers)),
                "warnings": ["updates run as separately committed transactions; reverse rollback is best-effort, not cross-resource atomicity"],
                "include_optional": include_optional}

    def update_all(self, *, confirm=False, scope=None, platform=None, category=None, include_optional=False):
        preview = self.plan(scope=scope, platform=platform, category=category, include_optional=include_optional)
        if not confirm: return {"dry_run": True, "updated": False, "plan": preview}
        # A fresh plan is always built immediately before the first mutation.
        preview = self.plan(scope=scope, platform=platform, category=category, include_optional=include_optional)
        if not preview["eligible"]: raise InstallationConflict("coordinated update blocked: " + "; ".join(preview["blockers"]))
        transaction_id = "uaw-coordinated:" + uuid4().hex
        payload = {"transaction_id": transaction_id, "type": "multi_update", "status": "PREPARED", "order": preview["installation_order"], "completed": [], "plan": preview}
        self.repository.begin_coordinated(transaction_id, payload)
        completed = []
        try:
            for installation_id in preview["installation_order"]:
                result = self.engine.update(installation_id, confirm=True, include_optional=include_optional, coordinated_id=transaction_id)
                completed.append({"installation_id": installation_id, "backup_id": result["backup_id"], "lifecycle_id": result["lifecycle_id"]})
                payload.update({"status": "UPDATING", "completed": completed})
                self.repository.update_coordinated(transaction_id, status="UPDATING", payload=payload)
            payload["status"] = "COMMITTED"
            self.repository.update_coordinated(transaction_id, status="COMMITTED", payload=payload, recovery_status="NOT_REQUIRED")
            return {"dry_run": False, "updated": True, "transaction_id": transaction_id, "completed": completed, "plan": preview}
        except Exception as exc:
            payload.update({"status": "ROLLING_BACK", "failure": str(exc)[:1500], "completed": completed})
            self.repository.update_coordinated(transaction_id, status="ROLLING_BACK", payload=payload)
            rollback_results = []
            manager = RollbackEngine(self.repository, self.records, self.root)
            for item in reversed(completed):
                try:
                    result = manager.rollback(item["installation_id"], item["backup_id"], confirm=True)
                    rollback_results.append({"installation_id": item["installation_id"], "complete": bool(result.get("rolled_back")), "lifecycle_id": result.get("lifecycle_id")})
                except Exception as rollback_exc:
                    rollback_results.append({"installation_id": item["installation_id"], "complete": False, "error": str(rollback_exc)[:1000]})
            complete = all(item["complete"] for item in rollback_results)
            payload.update({"status": "ROLLED_BACK" if complete else "RECOVERY_REQUIRED", "rollback_results": rollback_results})
            self.repository.update_coordinated(transaction_id, status=payload["status"], payload=payload, error=str(exc), recovery_status="NOT_REQUIRED" if complete else "REQUIRED")
            raise InstallationConflict(f"coordinated update failed; status={payload['status']}; transaction={transaction_id}; cause={exc}") from exc

    def recover_pending(self):
        """Reconcile global journals from durable child lifecycle evidence.

        Ambiguous or missing child evidence remains pending for manual review.
        """
        results = []
        lifecycles = self.repository.lifecycles()
        for row in self.repository.pending_coordinated():
            transaction_id = row["coordinated_id"]
            payload = {"transaction_id": transaction_id}
            try:
                path = self.repository._journal_path(transaction_id)
                if not path.exists(): raise ValueError("coordinated journal is missing")
                payload = self.repository.read_journal(path)
                if payload.get("transaction_id") != transaction_id: raise ValueError("coordinated journal identity mismatch")
                children = []
                for child in lifecycles:
                    child_payload = json.loads(child["payload_json"])
                    if child_payload.get("coordinated_transaction") == transaction_id:
                        children.append((child, child_payload))
                if any(child["lifecycle_status"] == "RECOVERY_REQUIRED" for child, _ in children):
                    raise ValueError("a child lifecycle remains recovery-required")
                rolled = []
                manager = RollbackEngine(self.repository, self.records, self.root)
                # A committed child may have landed after the coordinator journal
                # last recorded progress. Lifecycle rows are authoritative evidence.
                for child, child_payload in reversed(children):
                    if child["lifecycle_type"] != "update" or child["lifecycle_status"] != "COMMITTED": continue
                    backup_id = child_payload.get("backup_id")
                    if not backup_id: raise ValueError(f"committed child {child['lifecycle_id']} has no backup reference")
                    result = manager.rollback(child["installation_id"], backup_id, confirm=True)
                    rolled.append({"installation_id": child["installation_id"], "lifecycle_id": result.get("lifecycle_id"), "complete": bool(result.get("rolled_back"))})
                payload.update({"status": "ROLLED_BACK", "recovered": True, "rollback_results": rolled})
                self.repository.update_coordinated(transaction_id, status="ROLLED_BACK", payload=payload, recovery_status="NOT_REQUIRED")
                results.append({"transaction_id": transaction_id, "status": "ROLLED_BACK", "children_rolled_back": len(rolled)})
            except Exception as exc:
                try: self.repository.update_coordinated(transaction_id, status="RECOVERY_REQUIRED", payload=payload, error=str(exc), recovery_status="REQUIRED")
                except Exception: pass
                results.append({"transaction_id": transaction_id, "status": "RECOVERY_REQUIRED", "reason": str(exc)})
        return results

