# UNIVERSAL AI WORKFORCE

UNIVERSAL AI WORKFORCE maintains collections of AI components alongside a static repository auditor and a searchable component registry.

## Phase 2: Universal Component Registry

The registry is generated from the corrected Phase 1 inventory at `audit-verification/CORRECTED_INVENTORY.json`. It preserves every verified physical definition and keeps review candidates in the audit artifact. No component is executed or modified during registry builds.

Build and inspect the registry with Python:

```powershell
python -m registry.builder build
python -m registry.builder validate
python -m registry.builder search "React"
python -m registry.builder info frontend-react-expert
python -m registry.builder stats
python -m registry.builder verify-integrity UAW_COMPONENT_ID
```

See [Registry architecture](docs/REGISTRY_ARCHITECTURE.md), [metadata fields](docs/COMPONENT_METADATA.md), [CLI/API](docs/REGISTRY_API.md), [integrity](docs/INTEGRITY_ENGINE.md), [schema validation](docs/SCHEMA_VALIDATION.md), [security policy](docs/SECURITY_TRUST_POLICY.md), [provenance](docs/PROVENANCE_GUIDE.md), and [compatibility](docs/COMPATIBILITY_ENGINE.md). Phase 2.1 hardening results are in [the verification report](docs/PHASE_2_1_VERIFICATION_REPORT.md).

The registry remains Phase 2 infrastructure. The Phase 4.1 orchestrator foundation is described below; it does not change canonical registry records.

## UAW lifecycle CLI

Install the package in editable mode and inspect the available commands:

```powershell
python -m pip install -e .
python -m uaw --help
python -m uaw doctor
python -m uaw updates --all
python -m uaw update-plan INSTALLATION_ID --explain
python -m uaw update INSTALLATION_ID
```

Installations and updates are dry-run by default. Add `--confirm` only after reviewing the displayed plan. Coordinated updates use `uaw update-plan --all` and `uaw update --all`; they run as separately journaled child transactions with best-effort reverse rollback. See the [CLI reference](docs/UAW_CLI_REFERENCE.md), [Phase 3.7 architecture](docs/PHASE_3_7_ARCHITECTURE.md), and [migration guide](docs/PHASE_3_7_MIGRATION_GUIDE.md).

## Orchestrator foundation

Phase 4.1 provides a conservative workflow-planning and read-only agent-discovery foundation:

```powershell
python -m uaw orchestrator --help
python -m uaw orchestrator plan "Review this project" --json
python -m uaw orchestrator agents --limit 20 --json
python -m uaw orchestrator status WORKFLOW_ID --json
```

The default planner records the request as an intake task because no semantic planning provider is configured. Discovery does not select or execute agents. See the [Phase 4.1 architecture](docs/PHASE_4_1_ARCHITECTURE.md) and [security model](docs/PHASE_4_1_SECURITY_MODEL.md).
