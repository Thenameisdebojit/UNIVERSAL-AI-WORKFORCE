from enum import Enum


class WorkflowLifecycle(str, Enum):
    CREATED = "CREATED"
    PLANNED = "PLANNED"
    CANCELLED = "CANCELLED"


def transition(current: WorkflowLifecycle, target: WorkflowLifecycle):
    allowed = {WorkflowLifecycle.CREATED: {WorkflowLifecycle.PLANNED, WorkflowLifecycle.CANCELLED}, WorkflowLifecycle.PLANNED: {WorkflowLifecycle.CANCELLED}}
    if target not in allowed.get(current, set()): raise ValueError(f"invalid workflow lifecycle transition: {current.value} -> {target.value}")
    return target
