from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from .common import require_id, require_text, utc_now


class TaskStatus(str, Enum):
    PLANNED = "PLANNED"
    SELECTED = "SELECTED"
    POLICY_BLOCKED = "POLICY_BLOCKED"
    AUTHORIZATION_REQUIRED = "AUTHORIZATION_REQUIRED"
    AUTHORIZED = "AUTHORIZED"
    PREPARING = "PREPARING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class Task:
    task_id: str
    workflow_id: str
    title: str
    description: str
    required_capabilities: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    priority: int = 0
    status: TaskStatus = TaskStatus.PLANNED
    assigned_agent_id: str | None = None
    input_context: dict[str, Any] = field(default_factory=dict)
    output_reference: str | None = None
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    def __post_init__(self):
        require_id(self.task_id, "task_id"); require_id(self.workflow_id, "workflow_id")
        require_text(self.title, "title"); require_text(self.description, "description", allow_empty=True)
        if not isinstance(self.required_capabilities, list) or not all(isinstance(x, str) and x.strip() for x in self.required_capabilities): raise ValueError("required_capabilities must be a list of non-empty strings")
        if not isinstance(self.dependencies, list) or not all(isinstance(x, str) and x.strip() for x in self.dependencies): raise ValueError("dependencies must be a list of non-empty task IDs")
        if self.task_id in self.dependencies: raise ValueError("task cannot depend on itself")
        if isinstance(self.priority, bool) or not isinstance(self.priority, int) or not 0 <= self.priority <= 100: raise ValueError("priority must be an integer from 0 to 100")
        if not isinstance(self.status, TaskStatus): self.status = TaskStatus(self.status)
        if self.assigned_agent_id is not None: require_id(self.assigned_agent_id, "assigned_agent_id")
        if not isinstance(self.input_context, dict): raise ValueError("input_context must be an object")
