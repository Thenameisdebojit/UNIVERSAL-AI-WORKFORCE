# Phase 4.1 Initial Repository Audit

Audit completed before Phase 4.1 implementation changes. The inspected workspace is `D:\UNIVERSAL AI WORKFORCE`.

## Existing architecture

The repository contains the canonical Phase 2 registry (`registry/` and generated `catalog/`), the Phase 1 auditor, and the Phase 3 UAW application (`uaw/`). UAW is organized into CLI, registry adapter/discovery, installer planning and execution, SQLite installation inventory, update/rollback, security assessment, runtime diagnostics, and output formatting. The package uses Python 3.10+ and standard-library runtime dependencies; `cryptography` is optional for Phase 3.7 backup encryption. No Pydantic dependency is present or required.

The canonical catalog advertises 2,144 records of `type: agents`. Physical identity is `id`; logical identity is `logical_id`. Records carry name, description, category, physical files, provenance, nullable version, dependencies, compatibility, security, integrity, and `original_metadata`. The existing schema has no required normalized capabilities field. Representative agent records have nullable versions and platform compatibility states of `UNVERIFIED`; absent information must remain unknown.

## Reusable interfaces

- `RegistryAdapter.load()` validates and returns canonical records without executing component content; `uaw.registry.discovery` wraps existing registry search and category operations.
- `ComponentResolver` and dependency graph code resolve physical/logical IDs while retaining ambiguity and registry-declared dependencies.
- `assess_component`, `assess_compatibility`, and the integrity verifier provide static evidence. Phase 3.3 explicitly denies execution/activation.
- `InstallationRepository` and `InventoryDatabase` provide SQLite, schema migrations, parameterized transactions, and durable journals. The current inventory schema is version 3 and contains lifecycle, backup, and coordinated-update state.
- `uaw.config`, `uaw.logging_setup`, `uaw.cli.exit_codes`, and `uaw.cli.main` define configuration precedence, redaction, logging, exit mapping, and argparse conventions.
- Existing tests use `unittest`, temporary directories, synthetic component fixtures, registry fixtures, and real filesystem operations.

## Integration points

Registry discovery should consume records already loaded by `RegistryAdapter`; it must filter `type == "agents"` and normalize only explicit source fields. No second registry or persistent mirror is required. A read-only in-memory view is sufficient for this milestone.

Workflow persistence can reuse `InventoryDatabase` and its additive migration conventions. The least complex persistence shape is one workflow JSON payload per workflow ID, containing normalized tasks and execution-history metadata; it does not need to alter installation ownership tables.

The new CLI can be a nested `orchestrator` command group and retain existing global options, output formatting, and exit codes. A plan command should clearly state that agent selection and execution did not occur.

## Security boundaries

Registry presence, discovery, static security assessment, installation, selection, and execution authorization are separate states. Existing component content is treated as inert data. Discovery must not open/import component modules or instruction files. Runtime execution must remain denied until a future isolated runtime and explicit authorization flow exists. The mock runtime may run only in tests and must not be selectable as a production execution path accidentally.

## Existing limitations

- The agent schema does not guarantee capability labels, skills, supported platforms, trustworthy version strings, or a runtime adapter identifier.
- 2,144 registry agent records do not imply 2,144 executable or trusted agents.
- Phase 3.3 denies executable action; Phase 4.1 has no runtime isolation or authorization UI.
- Existing SQLite storage is local and synchronous. It is appropriate for a workflow foundation but is not a distributed coordination service.
- The default planner cannot truthfully perform semantic task decomposition without a configured planning provider.
- Existing static compatibility/security results do not prove runtime safety or successful execution.

## Proposed Phase 4.1 architecture

Add `uaw.orchestrator` with validated dataclass models, injected planner interfaces, read-only registry discovery, a selection/ranking input interface that does not make fabricated rankings, an asynchronous abstract runtime contract, a denial-by-default execution policy/state machine, and a workflow store backed by the existing SQLite database. Use a conservative default plan that records the request and provider limitation; deterministic synthetic planners are test fixtures, not claims of LLM reasoning.

The core orchestrator creates a workflow, obtains planner output through an injected interface, enriches task requirements through an injected capability extractor, obtains registry descriptors through discovery, and returns structured workflow state. It does not install or execute agents.

## Required changes

Add the orchestrator package, an additive workflow persistence migration, a supported `orchestrator plan` command, focused unittest coverage, and Phase 4.1 architecture/API/security/assessment/report documents. Existing registry records, installer gates, update logic, and component files should remain untouched.

## Backward-compatibility risks

- Adding a new SQLite schema version must preserve all Phase 3.5/3.6 installation, lifecycle, backup, and coordinated transaction rows.
- Adding an argparse command group must not change existing command names or global argument behavior.
- New model serialization must be deterministic and avoid changing canonical registry serialization.
- Registry records may contain malformed or unknown optional metadata; normalization must keep unknowns explicit and handle duplicate physical IDs as conflicts.
- Python 3.10 compatibility rules out relying on features available only in later runtime versions.
