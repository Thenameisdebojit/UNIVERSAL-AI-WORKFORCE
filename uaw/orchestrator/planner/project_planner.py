from abc import ABC, abstractmethod
from uaw.orchestrator.models import Task, Workflow
from .capability_extractor import NoCapabilityInference
from .task_decomposer import TaskDecomposer


class ProjectPlanner(ABC):
    @abstractmethod
    def plan(self, workflow_id: str, user_request: str) -> Workflow: ...


class RequestIntakeDecomposer(TaskDecomposer):
    """Conservative fallback; preserves the request as one intake task, not a semantic decomposition."""
    provider_name = "request-intake-only"
    def decompose(self, workflow_id: str, user_request: str) -> list[Task]:
        return [Task(task_id=f"{workflow_id}:task:1", workflow_id=workflow_id, title="Project request intake", description=user_request)]


class ConservativeProjectPlanner(ProjectPlanner):
    def __init__(self, decomposer: TaskDecomposer | None = None, capability_extractor=None):
        self.decomposer = decomposer or RequestIntakeDecomposer()
        self.capability_extractor = capability_extractor or NoCapabilityInference()

    def plan(self, workflow_id: str, user_request: str) -> Workflow:
        tasks = self.decomposer.decompose(workflow_id, user_request)
        if not tasks: raise ValueError("planner produced no tasks")
        for task in tasks:
            if task.workflow_id != workflow_id: raise ValueError("planner returned a task for another workflow")
            capabilities = self.capability_extractor.extract(task, user_request)
            task.required_capabilities = [item.name for item in capabilities]
        note = f"Task provider: {self.decomposer.provider_name}; capability extraction is explicit and may be empty."
        if isinstance(self.decomposer, RequestIntakeDecomposer): note += " No semantic task decomposition provider is configured."
        return Workflow(workflow_id=workflow_id, user_request=user_request, tasks=tasks, planning_notes=[note])
