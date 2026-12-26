from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Any
from .common import require_id


class ExecutionStatus(str, Enum):
    DISCOVERED = "DISCOVERED"
    SELECTED = "SELECTED"
    POLICY_BLOCKED = "POLICY_BLOCKED"
    AUTHORIZATION_REQUIRED = "AUTHORIZATION_REQUIRED"
    AUTHORIZED = "AUTHORIZED"
    PREPARING = "PREPARING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class ExecutionRequest:
    execution_id: str
    workflow_id: str
    task_id: str
    component_id: str
    runtime_type: str
    input_context: dict[str, Any] = field(default_factory=dict)
    permissions: tuple[str, ...] = ()
    timeout: float | None = None
    execution_policy: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        for key in ("execution_id", "workflow_id", "task_id", "component_id", "runtime_type"): require_id(getattr(self, key), key)
        if self.timeout is not None and (isinstance(self.timeout, bool) or not isinstance(self.timeout, (int, float)) or self.timeout <= 0): raise ValueError("timeout must be a positive number or None")
        if not isinstance(self.permissions, tuple) or not all(isinstance(p, str) for p in self.permissions): raise ValueError("permissions must be a tuple of strings")
        if not isinstance(self.input_context, dict) or not isinstance(self.execution_policy, dict): raise ValueError("input_context and execution_policy must be objects")


@dataclass(frozen=True)
class ExecutionResult:
    execution_id: str
    status: ExecutionStatus
    output: Any = None
    error: str | None = None
    duration: float | None = None
    resource_usage: dict[str, Any] = field(default_factory=dict)
    validation_status: str = "UNKNOWN"

    def __post_init__(self):
        require_id(self.execution_id, "execution_id")
        if not isinstance(self.status, ExecutionStatus): object.__setattr__(self, "status", ExecutionStatus(self.status))
        if self.duration is not None and (isinstance(self.duration, bool) or not isinstance(self.duration, (int, float)) or not math.isfinite(self.duration) or self.duration < 0): raise ValueError("duration must be a finite non-negative number or None")
        if not isinstance(self.resource_usage, dict): raise ValueError("resource_usage must be an object")
        if self.error is not None and not isinstance(self.error, str): raise ValueError("error must be text or None")
