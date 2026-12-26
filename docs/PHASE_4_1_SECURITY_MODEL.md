# Phase 4.1 Security Model

## Trust boundaries

Registry records and component files are untrusted data. Registry discovery reads in-memory validated records and does not open or import agent files. Discovery is not installation; installation is not trust; trust is not execution authorization; selection is not authorization.

## Execution default

`DefaultDenyExecutionPolicy` returns `POLICY_BLOCKED`. Phase 4.1 provides no production runtime or runtime isolation, so even an installed or discovered agent cannot run. `ExecutionManager` checks policy before accessing its runtime map. A matching explicit grant is a separate subsequent check and cannot override a denying policy.

`MockRuntime` is a deterministic test implementation. It is not registered in CLI or runtime configuration. No shell, subprocess, MCP, plugin, hook, or agent-file loader exists in the orchestrator.

## State handling

Execution states distinguish discovery, selection, policy denial, authorization requirement, authorization, preparation, running, completion, failure, and cancellation. `PermissionManager` validates allowed transitions. Default policy denial is terminal for an execution attempt unless a future reviewed policy is supplied.

## Metadata handling

Missing capability, platform, version, trust, security, provenance, and compatibility evidence stays unknown. Phase 4.1 does not derive capability labels from agent names, descriptions, or file content, and it does not promote trust state.

## Remaining risks and controls

Workflow JSON is stored in the local SQLite database under the same filesystem trust assumptions as Phase 3 inventory. It contains user request text and should be protected as local application data. Phase 4.1 provides no secret injection, network access, filesystem permissions, resource limits, sandbox, cancellation of a real process, or audit backend for a production runtime; these are required before execution can be enabled.
