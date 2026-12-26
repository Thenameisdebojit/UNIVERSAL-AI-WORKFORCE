# Phase 4.1 API Reference

## Models

- `Task`: validated task ID, workflow ID, title/description, capability names, dependency IDs, priority, status, assignment, context, output reference, and timestamps.
- `AgentDescriptor`: immutable registry view with physical/logical identity and nullable metadata. `None` means not declared or not reliably available.
- `Capability`: validated ID/name, optional description, keywords, required flag, and 0–100 priority.
- `ExecutionRequest` / `ExecutionResult`: validated request and typed status/result records.
- `Workflow`: request, tasks, lifecycle status, execution history, timestamps, and planning notes.

Model output can be converted with `uaw.orchestrator.models.common.model_dict`; `canonical_json` uses sorted keys and compact separators for deterministic serialization.

## Planner

`ProjectPlanner.plan(workflow_id, user_request) -> Workflow` is the top-level contract. `TaskDecomposer.decompose(...) -> list[Task]` and `CapabilityExtractor.extract(task, user_request) -> list[Capability]` are injectable provider seams. The built-in fallback is request-intake-only and does not claim LLM reasoning.

## Discovery

`RegistryDiscovery(records).discover() -> list[AgentDescriptor]` filters canonical `type == "agents"` records and rejects duplicate physical IDs. It does not load component content. `AgentCatalog` provides an ephemeral ID lookup/list view.

## Selection

`RankingInput` carries task/agent and evidence states. `AgentSelector.rank()` is abstract; there is no built-in ranking implementation in this milestone.

## Runtime and policy

`AgentRuntime` exposes async `validate`, `prepare`, `execute`, `collect_result`, and `terminate`. `ExecutionManager.execute(request, grant=None)` evaluates `ExecutionPolicy` first. `DefaultDenyExecutionPolicy` blocks. A `PermissionManager` grant cannot override a deny decision.

## State

`SqliteWorkflowStore(InventoryDatabase)` implements `save(workflow)`, `load(workflow_id)`, and `list()`. Workflow persistence shares the existing inventory database and schema migrations.
