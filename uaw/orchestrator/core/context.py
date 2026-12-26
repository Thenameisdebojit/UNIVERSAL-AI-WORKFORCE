from dataclasses import dataclass
from uaw.orchestrator.models import AgentDescriptor, Workflow


@dataclass(frozen=True)
class WorkflowPlan:
    workflow: Workflow
    discovered_agents: tuple[AgentDescriptor, ...]
    selection_performed: bool = False
    execution_performed: bool = False

