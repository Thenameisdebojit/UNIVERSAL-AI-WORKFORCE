# Universal AI Workforce Registry

Phase 2 provides a static, local registry. It does not install or execute registered content.

## Data flow

`audit-verification/CORRECTED_INVENTORY.json` is the input baseline. Only records in `verified_components` are promoted. The 58 `unverified_candidates` remain in the audit artifact and are not discarded or represented as verified. Every physical record is retained, including copies in plugin and company collections.

The registry assigns each physical definition an ID from its component type and normalized path. `logical_id` preserves the Phase 1 identity, which may be shared by copies. Canonical records live in `catalog/components/*.json`. The root catalog and generated indexes contain counts or references to those records.

## Modules

- `registry.builder`: deterministic generation and CLI.
- `registry.loader`: canonical record loading.
- `registry.validator`: schema and registry integrity checks.
- `registry.search`: ranked local search with filters.
- `registry.provenance`: direct source evidence only.
- `registry.compatibility`: evidence-based platform markers.
- `registry.dependency_resolver`: reference, missing-edge, duplicate, and cycle analysis.
- `registry.integrity`: safe per-file and whole-tree hashing and comparison.
- `registry.schema_validator`: explicit UAW JSON Schema subset validation.
- `registry.security_policy`: review states, trust transitions, risk, and action gates.
- `registry.migrations`: in-memory schema 1.0.0 to 1.1.0 record migration.

## Reproducibility and history

The inventory fingerprint is computed from sorted verified records. The build timestamp comes from the inventory file modification time (or `SOURCE_DATE_EPOCH`), so unchanged input produces equivalent output. Snapshots are keyed by registry version and inventory fingerprint and include generated file hashes. An existing snapshot is never silently replaced. Builds stage and validate all outputs before moving the live catalog; the journal restores an interrupted or failed commit.

## Boundaries

Component versions are separate from registry and schema versions. Missing source, commit, author, licence, security, or compatibility evidence remains unknown or unverified. Ancestor licence files are not treated as direct component licences. Registry reads and builds are static.
