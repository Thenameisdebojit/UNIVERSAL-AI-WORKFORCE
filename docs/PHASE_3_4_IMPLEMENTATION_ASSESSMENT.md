# Phase 3.4 Implementation Assessment

## Existing interfaces inspected

- RegistryAdapter.load loads canonical records and verifies catalog snapshots; install CLI requests deep validation.
- registry.integrity.verify_component_integrity verifies complete trees against SHA-256 manifests and rejects unsafe paths and links.
- registry.security_policy.action_policy defines inert-file eligibility and keeps executable activation behind a separate trust gate.
- Phase 3.2 ComponentResolver, build_dependency_graph, create_plan, component_destination, and manifest remain the source of resolution, dependency, destination, and plan logic.
- Phase 3.3 assess_component provides a fresh scanner, provenance/licence evidence, compatibility results, and policy decision.
- Existing CLI uses argparse; install previously accepted --dry-run and refused writes.

## Implementation plan

1. Keep dry-run as the default and add explicit --confirm.
2. Build a fresh registry-backed plan and reject stale, altered, unresolved, blocked, or integrity-invalid plans.
3. Reassess policy and source manifests immediately before installation.
4. Stage only manifest-listed files under destination-side transaction directories, stream with limits, verify exact file sets and hashes, then promote.
5. Roll back transaction-owned outputs only, retain authorized replacement backups, and expose state/history.
6. Test authorization, conflicts, integrity, path handling, verification, rollback, no-execution, and regressions.

## Design decisions

- No --plan-file authority path was added. The engine can compare a supplied in-process plan to a fresh plan but never treats it as permission.
- Phase 3.2 has no documented platform destination layout. Platform flags are used only for compatibility assessment; existing scopes define destination bases.
- skip_existing skips the whole component to avoid unsafe partial merges.
- Replacement requires explicit authorization and retains a same-filesystem backup.
- No registry record, trust state, snapshot, component source, or persistent install-history file is changed.

## Known limits

The standard library cannot provide identical race-free, directory-handle-relative writes on Windows, POSIX, and network filesystems. Preflight and per-operation reparse checks, no-follow source opens where available, exclusive file creation, hashes, and transaction-specific staging reduce exposure. A hostile concurrent writer in the selected destination base remains a platform limitation. Multi-component commit is sequential, with verified best-effort rollback, not globally atomic.

