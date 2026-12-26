"""Deterministic test runtime. Never selected by the CLI or a production runtime registry."""
from uaw.orchestrator.models import ExecutionRequest, ExecutionResult, ExecutionStatus
from .runtime_interface import AgentRuntime


class MockRuntime(AgentRuntime):
    def __init__(self, output=None): self.output = output if output is not None else {"mock": True}; self.prepared = set(); self.terminated = set()
    async def validate(self, request: ExecutionRequest) -> bool: return isinstance(request, ExecutionRequest)
    async def prepare(self, request: ExecutionRequest): self.prepared.add(request.execution_id)
    async def execute(self, request: ExecutionRequest) -> ExecutionResult:
        if request.execution_id not in self.prepared: return ExecutionResult(request.execution_id, ExecutionStatus.FAILED, error="mock runtime was not prepared")
        return ExecutionResult(request.execution_id, ExecutionStatus.COMPLETED, output=self.output, duration=0.0, validation_status="MOCK_ONLY")
    async def collect_result(self, request: ExecutionRequest) -> ExecutionResult: return await self.execute(request)
    async def terminate(self, request: ExecutionRequest): self.terminated.add(request.execution_id)
