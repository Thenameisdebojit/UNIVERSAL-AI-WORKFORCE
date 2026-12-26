from uuid import uuid4
from uaw.orchestrator.discovery import RegistryDiscovery
from uaw.orchestrator.planner import ConservativeProjectPlanner
from .context import WorkflowPlan


class Orchestrator:
    """Plans and discovers only; this class has no path to invoke a runtime."""
    def __init__(self, registry_records, *, planner=None, workflow_store=None):
        self.registry_records = registry_records
        self.planner = planner or ConservativeProjectPlanner()
        self.workflow_store = workflow_store

    def plan(self, user_request: str) -> WorkflowPlan:
        workflow_id = "uaw-workflow:" + uuid4().hex
        workflow = self.planner.plan(workflow_id, user_request)
        agents = tuple(RegistryDiscovery(self.registry_records).discover())
        if self.workflow_store: self.workflow_store.save(workflow)
        return WorkflowPlan(workflow=workflow, discovered_agents=agents)
