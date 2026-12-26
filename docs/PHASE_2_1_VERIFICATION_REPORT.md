# Phase 2.1 hardening verification

**Status: COMPLETE for the acceptance criteria listed below.** No Phase 3 implementation was started.

## Problems and fixes

| Area | Root cause | Phase 2.1 change |
|---|---|---|
| Integrity | Only the primary file was hashed. | Deterministic file/tree manifests; safe path, symlink, add/remove/rename/modify checks; builder uses tree hashes. |
| Schemas | Handwritten checks only inspected a few fields. | Versioned strict category schemas and a disclosed JSON Schema subset validator with structured path errors; generated catalog and indexes are validated. |
| Security | `unverified` plus empty findings had no formal semantics. | Five-state transition model, explicit evidence/risk metadata, action policy gates, integrity-based review revocation. |
| Compatibility | Marker presence implied support. | Validates platform-specific file structure and content; static evidence yields at most partial support. |
| Builds | Live files changed before snapshot conflict checks. | Staging, complete staged validation, output hashes, pre-commit snapshot checks, rollback journal, interrupted-build recovery. |
| Dependencies | Ambiguous logical IDs expanded to copies; no versions or scope. | Physical/logical resolution with ambiguity, constraints, optional/platform/development kinds, conflicts, iterative cycles, and deterministic reports. |

## Files changed and added

Existing source files changed: `README.md`; `registry/__init__.py`, `builder.py`, `compatibility.py`, `dependency_resolver.py`, and `validator.py`; `tests/test_registry.py`; and the existing registry architecture, metadata, API, and compatibility guides. The builder regenerated `catalog/catalog.json`, `catalog/components/*.json`, `catalog/metadata/*.json`, `catalog/indexes/*.json`, `catalog/stats.json`, the 1.1.1 snapshot, and current schema copies under `catalog/schemas/`.

New source modules: `registry/integrity.py`, `registry/schema_validator.py`, `registry/security_policy.py`, and `registry/migrations.py`. New test module: `tests/test_registry_hardening.py`. New schema sources: `schemas/registry/*.schema.json`. New docs: `INTEGRITY_ENGINE.md`, `SCHEMA_VALIDATION.md`, `SECURITY_TRUST_POLICY.md`, `COMPATIBILITY_ENGINE.md`, `TRANSACTIONAL_BUILDS.md`, `DEPENDENCY_RESOLUTION.md`, this report, and the baseline report. The original catalog backup is `backups/phase2.1/catalog-pre-hardening.zip`.

## Data and backward compatibility

- 16,425 verified definitions retained; 58 review candidates remain separate.
- The builder continues to derive the existing physical UAW ID from the same type and physical path. Phase 1 `logical_id` is preserved.
- Category counts remain: skills 9,984; agents 2,144; commands 2,416; hooks 219; MCPs 220; plugins 1,288; settings 95; mods 59; loops 0.
- Registry/schema version moves to 1.1.1. The 1.0.0–1.1.0 registry snapshots and prior schemas are retained. `registry.migrations` migrates 1.0.0 records in memory and recalculates hashes without changing IDs or imported files.
- A compressed pre-change catalog backup is stored at `backups/phase2.1/catalog-pre-hardening.zip`.

## Tests and checks

The baseline was 26 passing tests. The expanded suite adds integrity, schema, trust policy, compatibility, transaction/recovery, migration, and dependency fixtures. Results from the final verification run are recorded below.

- Unit/regression suite: **58 passed, 0 failed, 1 skipped** in 3.43 seconds. The native Windows symlink fixture was skipped because this environment lacks symlink creation privilege; the same symlink guard was exercised with a mocked symlink path and passed.
- Python compilation: `python -m compileall -q registry` passed. Registry imports also ran through the full suite and CLI commands.
- Generated catalog validation: **16,425 records valid, 0 errors**. Catalog JSON, counts, category consistency, schemas, and index references passed.
- Full staged build: **582.39 seconds**, 16,425 records, 58 review candidates; the 1.1.1 snapshot covers 53 generated non-snapshot JSON files.
- Determinism: isolated repeated full-fixture builds had identical output hashes. The committed full catalog's generated file hashes exactly match its 1.1.0 snapshot manifest.
- Snapshot history: 1.0.0, 1.0.1, 1.0.2, 1.0.3, and 1.1.0 remain present alongside 1.1.1.
- ID regression: compared the pre-hardening catalog archive with the new catalog; all **16,425 IDs match exactly**.
- Integrity CLI: `verify-integrity accessibility-tester` found both physical copies, and both tree hashes verified with no changes.
- Search/info/stats CLI checks returned results and current registry counts.

The hardening test module covers tree hashing/path attacks, schema keyword/type/enum/property validation, trust and risk gates, five platform fixtures, semantic constraints and graph edge cases, legacy migration, deterministic builds, snapshot conflicts, failed writes/validation/renames, and interrupted-build recovery. A fixture script that would create a side-effect marker was hashed by the builder; the marker remained absent.

Compatibility results are conservative: Claude Code has 11,130 partial, 83 incompatible, and 5,212 unverified records; Codex has 14 partial and 16,411 unverified; Gemini CLI has 1 partial and 16,424 unverified; OpenCode has 36 partial and 16,389 unverified; Cursor has 16,425 unverified. No component is marked `VERIFIED`. All 16,425 security records remain `UNVERIFIED` because this hardening pass did not perform component-specific static or manual security reviews; risk is explicitly `unknown` until analysis is recorded.

## Final acceptance matrix

| ID | Result | Evidence |
|---|---|---|
| H01 | PASS | Tree hash and per-file manifest generation |
| H02 | PASS | Added, removed, modified, and renamed fixture checks |
| H03 | PASS | Traversal rejection and symlink rejection; native symlink creation unavailable on this host |
| H04 | PASS with documented subset | Schema engine supports the listed subset and rejects unknown keywords/versions |
| H05 | PASS | Explicit five-state trust policy, assessed-risk requirement, and action gates |
| H06 | PASS | Empty findings yield unknown risk; unknown risk cannot be trusted, configured, or activated |
| H07 | PASS | Evidence-rich statuses; marker-only and static cases never become `VERIFIED` |
| H08 | PASS | Staging and commit journal; write/validation/rename failure fixtures preserve prior catalog |
| H09 | PASS | Historical snapshots and schema 1.0 references retained |
| H10 | PASS | Typed, versioned, optional, platform-scoped and conflicting dependency analysis |
| H11 | PASS | Synthetic edge cases including 1,200-node deep graph |
| H12 | PASS | All 16,425 IDs exactly match archived 1.0.3 data |
| H13 | PASS | All physical records and category counts preserved; source files untouched |
| H14 | PASS | Deterministic fixture repeat and full committed output hash comparison (53 generated files) |
| H15 | PASS | 58 passed, 0 failed; 1 host-restricted symlink test skipped with equivalent guard test passed |
| H16 | PASS | Six hardening guides plus this report and updated existing docs |

## Limitations

- The standard-library validator supports the documented subset in `SCHEMA_VALIDATION.md`, not full Draft 2020-12. Unsupported schema keywords fail explicitly.
- Compatibility is static and does not establish runtime behavior; no platform is marked verified from file structure alone.
- Trust policy is not a malware detector. Static heuristics can miss behavior. New records remain unverified.
- The real inventory declares zero dependency edges; dependency behavior is verified with synthetic fixtures.
- This Windows environment disallows creating native symlinks without extra privilege. The symlink guard is tested through a mocked symlink path; the native symlink test is skipped when creation is denied.
- Directory replacement uses same-volume renames and a recovery journal; it is not a single atomic replacement operation.
- The full tree-hash build takes about six minutes on this workspace because it opens and hashes every component file. The validated output is staged; the previous catalog is protected until the commit phase.
