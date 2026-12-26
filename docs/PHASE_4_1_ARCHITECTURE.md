# Phase 4.1 Orchestrator Architecture

## Implemented scope

`uaw.orchestrator` establishes models, injected planning interfaces, read-only registry discovery, ranking evidence contracts, an asynchronous runtime contract, denial-by-default execution policy, and persisted workflow state. The core `Orchestrator` plans and discovers descriptors. It has no method that invokes a runtime.

## Request path

1. `Orchestrator.plan()` creates a workflow ID and calls an injected `ProjectPlanner`.
2. The planner calls an injected `TaskDecomposer` and `CapabilityExtractor`.
3. `RegistryDiscovery` normalizes only canonical records whose type is `agents`.
4. The workflow is persisted through `SqliteWorkflowStore` when configured.
5. A `WorkflowPlan` returns discovered descriptors and explicit false flags for agent selection and execution.

The default `RequestIntakeDecomposer` creates one request-intake task and labels its provider `request-intake-only`. It does not claim semantic decomposition. Deterministic decomposition fixtures are used in tests.

## Registry view

The catalog remains canonical. `AgentDescriptor` preserves physical and logical IDs and exposes known record metadata. Capabilities, required skills, supported platforms, version, trust, and compatibility remain `None` when no explicit evidence exists. No descriptor is written back to registry data, and component files are not opened by discovery.

## State and persistence

`InventoryDatabase` moves from schema 3 to schema 4 with an additive `workflow_states` table. One deterministic JSON payload stores each workflow and its tasks. The table is independent of installation ownership and lifecycle rows. The configured `UAW_DATABASE_PATH` is now honored by the default database factory so CLI configuration and storage resolve to the same file.

## Runtime and selection seams

`RankingInput` names evidence dimensions without assigning fabricated scores. `AgentSelector` is an abstract provider contract only. `AgentRuntime` is an asynchronous abstract interface (`validate`, `prepare`, `execute`, `collect_result`, `terminate`). `MockRuntime` is test support and is not registered with the CLI.

## CLI

- `python -m uaw orchestrator plan REQUEST --json` creates and persists a conservative workflow, reports discovered-agent count, and states that selection/execution did not occur.
- `python -m uaw orchestrator agents --offset 0 --limit 20 --json` pages canonical agent descriptors.
- `python -m uaw orchestrator status WORKFLOW_ID --json` loads persisted workflow state.

## Future integration points

Phase 4.2 can add an LLM-backed planner behind `TaskDecomposer` and `CapabilityExtractor`, evidence-backed selection behind `AgentSelector`, and a separately reviewed isolated runtime. Those additions must not infer trust from registry presence or bypass Phase 3 policy.
