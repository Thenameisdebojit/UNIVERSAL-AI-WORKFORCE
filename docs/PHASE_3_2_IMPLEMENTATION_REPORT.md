# Phase 3.2 implementation report

**Status: COMPLETE.** Phase 3.3 has not started.

## Architecture and modules

Added `uaw/installer/component_resolver.py`, `versions.py`, `dependency_graph.py`, `destinations.py`, and `manifest.py`. Reworked `uaw/installer/planner.py` into the rich planning engine while retaining the Phase 3.1 `plan(...)` facade and result fields. Updated `uaw/cli/main.py` with `plan`, JSON/tree/explanation output, target OS, optional inclusion, scope, version, source preference, category, and explicit physical selection.

Reused `registry.integrity`, `registry.dependency_resolver` for the legacy dependency report, and `registry.security_policy` through the Phase 3.1 security gate. Existing `registry.compatibility` data is preserved and rendered as static AI-platform evidence. No registry/schema/snapshot/component files were changed.

## Capabilities and decisions

- Indexed exact-ID/logical-ID/name lookup; candidate evidence covers requested version constraints, source preference, OS declarations, provenance, actual integrity, and trust state. Equal top-ranked physical copies return ambiguity. `--select` resolves it.
- Common PEP 440 version forms plus existing caret/tilde constraints; explicit `known`, `unknown`, `invalid`, `incompatible`, and aggregate `multiple_valid` states.
- Iterative multi-level dependency graph with optional inclusion, platform-scoped edges, deduplication, duplicate declarations, missing and ambiguous targets, cross-parent version conflicts, cycles, and explicit metadata conflicts.
- Windows/Linux/macOS assessment from declared record metadata. Static AI-platform compatibility and runtime evidence remain a separate report and never prove OS support.
- User/project/workspace/runtime destination proposals, traversal and invalid-character checks, existing destination and collision findings.
- Deterministic content-derived plan ID; explanation, security assessment, proposed file sets, conflict severity/details/suggestions, and explicit `authorization: false`.

## Validation and performance

- `python -m compileall -q uaw tests` passed.
- `python -m unittest discover -s tests -q`: **84 passed, 0 failed, 1 skipped**. The skipped test is the pre-existing native Windows symlink creation test; its mocked guard test passed.
- Phase 3.2 fixture coverage includes version ordering and specifiers, physical-copy ambiguity, explicit selection and source preference, version filtering/unknown versions, multilevel graphs, optional/platform edges, missing/duplicate dependencies, cycles, declared conflicts, Windows/Linux/macOS, integrity failures, destination traversal/collisions, deterministic manifests, and non-mutation. Phase 2.1/3.1 regressions remain green.
- Live `python -m uaw plan ... --json` succeeded on the 16,425-record registry. The selected component was blocked by unknown licence eligibility and reported unknown OS/static compatibility and version evidence; it performed no actions.
- Local measurements for 16,425 records: adapter load **1.7469 s**, indexed construction plus exact resolution **0.0544 s**, zero-edge root graph **0.0022 s**, complete selected-component plan with integrity check **0.0755 s**.

## Safety and limitations

All operations remain read-only. No component code is imported or executed. Security records are not promoted. All registry records remain unchanged; no dependency edges were fabricated. The current registry has zero dependencies and all security statuses remain `UNVERIFIED`.

The standard-library parser covers common PEP 440 forms, not every behavior of the external `packaging` library. OS declarations are not part of the required registry schema and therefore often resolve to `UNKNOWN`. The resolver can report declared incompatibilities and ambiguity but cannot establish runtime compatibility.

## Phase 3.3 readiness

The planning manifest, file proposals, dependency selection, destination, and policy decisions provide a structured input for a future installation phase. Phase 3.3 would need its own explicit mutation authorization and execution-time integrity/policy rechecks. Nothing in this phase authorizes or performs installation.
