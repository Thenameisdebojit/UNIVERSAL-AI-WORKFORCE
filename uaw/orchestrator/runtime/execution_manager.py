from uaw.orchestrator.models import ExecutionRequest, ExecutionResult
from uaw.orchestrator.security import DefaultDenyExecutionPolicy


class ExecutionManager:
    def __init__(self, policy=None, runtimes=None):
        self.policy = policy or DefaultDenyExecutionPolicy()
        self.runtimes = dict(runtimes or {})

    async def execute(self, request: ExecutionRequest, *, grant=None) -> ExecutionResult:
        decision = self.policy.evaluate(request)
        if not decision.allowed:
            from uaw.orchestrator.models import ExecutionStatus
            return ExecutionResult(request.execution_id, decision.status, error=decision.reason)
        if grant is None or grant.execution_id != request.execution_id:
            from uaw.orchestrator.models import ExecutionStatus
            return ExecutionResult(request.execution_id, ExecutionStatus.AUTHORIZATION_REQUIRED, error="matching explicit authorization grant is required")
        runtime = self.runtimes.get(request.runtime_type)
        if runtime is None:
            from uaw.orchestrator.models import ExecutionStatus
            return ExecutionResult(request.execution_id, ExecutionStatus.POLICY_BLOCKED, error="runtime type is not registered")
        if not await runtime.validate(request):
            from uaw.orchestrator.models import ExecutionStatus
            return ExecutionResult(request.execution_id, ExecutionStatus.FAILED, error="runtime validation failed")
        await runtime.prepare(request)
        result = await runtime.execute(request)
        return await runtime.collect_result(request) if result.status.value == "RUNNING" else result
