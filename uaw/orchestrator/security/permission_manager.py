from dataclasses import dataclass
from datetime import datetime, timezone
from uaw.orchestrator.models import ExecutionStatus
from .execution_policy import PolicyDecision


@dataclass(frozen=True)
class AuthorizationGrant:
    execution_id: str
    principal: str
    granted_at: str
    permissions: tuple[str, ...] = ()


class PermissionManager:
    _transitions = {
        ExecutionStatus.DISCOVERED: {ExecutionStatus.SELECTED, ExecutionStatus.POLICY_BLOCKED, ExecutionStatus.CANCELLED},
        ExecutionStatus.SELECTED: {ExecutionStatus.POLICY_BLOCKED, ExecutionStatus.AUTHORIZATION_REQUIRED, ExecutionStatus.CANCELLED},
        ExecutionStatus.AUTHORIZATION_REQUIRED: {ExecutionStatus.AUTHORIZED, ExecutionStatus.POLICY_BLOCKED, ExecutionStatus.CANCELLED},
        ExecutionStatus.AUTHORIZED: {ExecutionStatus.PREPARING, ExecutionStatus.POLICY_BLOCKED, ExecutionStatus.CANCELLED},
        ExecutionStatus.PREPARING: {ExecutionStatus.RUNNING, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED},
        ExecutionStatus.RUNNING: {ExecutionStatus.COMPLETED, ExecutionStatus.FAILED, ExecutionStatus.CANCELLED},
    }

    def transition(self, current: ExecutionStatus, target: ExecutionStatus) -> ExecutionStatus:
        if target not in self._transitions.get(current, set()): raise ValueError(f"invalid execution state transition: {current.value} -> {target.value}")
        return target

    def authorize(self, execution_id: str, principal: str, decision: PolicyDecision, *, permissions=()):
        if not decision.allowed: raise PermissionError(decision.reason)
        if not execution_id or not principal: raise ValueError("execution_id and principal are required")
        return AuthorizationGrant(execution_id, principal, datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"), tuple(permissions))
