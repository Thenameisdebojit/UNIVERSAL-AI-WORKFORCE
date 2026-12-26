from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from .common import require_id, require_text, utc_now
from .task import Task


class WorkflowStatus(str, Enum):
    PLANNED = "PLANNED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class Workflow:
    workflow_id: str
    user_request: str
    tasks: list[Task] = field(default_factory=list)
    status: WorkflowStatus = WorkflowStatus.PLANNED
    execution_history: list[dict[str, Any]] = field(default_factory=list)
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)
    planning_notes: list[str] = field(default_factory=list)

    def __post_init__(self):
        require_id(self.workflow_id, "workflow_id"); require_text(self.user_request, "user_request")
        if not isinstance(self.status, WorkflowStatus): self.status = WorkflowStatus(self.status)
        if not isinstance(self.tasks, list) or not all(isinstance(task, Task) for task in self.tasks): raise ValueError("tasks must be a list of Task instances")
        if any(task.workflow_id != self.workflow_id for task in self.tasks): raise ValueError("all task workflow IDs must match")
        ids = [task.task_id for task in self.tasks]
        if len(ids) != len(set(ids)): raise ValueError("task IDs must be unique within a workflow")
        if not isinstance(self.execution_history, list) or not isinstance(self.planning_notes, list): raise ValueError("history and planning_notes must be lists")
