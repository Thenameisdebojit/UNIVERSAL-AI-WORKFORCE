from abc import ABC, abstractmethod
from dataclasses import dataclass
from uaw.orchestrator.models import ExecutionRequest, ExecutionStatus


@dataclass(frozen=True)
class PolicyDecision:
    status: ExecutionStatus
    allowed: bool
    reason: str


class ExecutionPolicy(ABC):
    @abstractmethod
    def evaluate(self, request: ExecutionRequest) -> PolicyDecision: ...


class DefaultDenyExecutionPolicy(ExecutionPolicy):
    def evaluate(self, request: ExecutionRequest) -> PolicyDecision:
        return PolicyDecision(ExecutionStatus.POLICY_BLOCKED, False, "Phase 4.1 has no isolated production runtime or execution authorization flow")
