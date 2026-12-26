# Phase 3.1 implementation report

**Status: Phase 3.1 COMPLETE.** Phase 3.2 was subsequently implemented; see [the Phase 3.2 report](PHASE_3_2_IMPLEMENTATION_REPORT.md).

## Architecture and files

Added the `uaw` package with a validated registry adapter, discovery/statistics, security assessment, dry-run planner, runtime diagnostics, formatter, and argparse CLI. Added temporary-registry tests in `tests/test_uaw_phase3_1.py` and this phase's architecture, assessment, and CLI reference documents.

Existing interfaces reused: `registry.loader`, `registry.search`, `registry.validator`, `registry.integrity`, `registry.dependency_resolver`, and `registry.security_policy`. Compatibility evidence is read directly from canonical records. Phase 2.1 source and registry data are not changed by the CLI.

## Commands

Implemented `search`, `info`, `list`, `stats`, `verify`, `doctor`, and `install --dry-run`, each with JSON output. Registry validation errors stop commands and include diagnostics. Search/list support pagination. `doctor` does not create files. Dry-run planning does not write or execute files and reports dependency, compatibility, integrity, licence, provenance, and trust decisions.

## Security and limits

Security states are preserved. The planner reports inert-file and executable eligibility separately using the existing Phase 2.1 action policy. Existing policy may permit inert-file eligibility only when the component is not blocked and its integrity and licence meet policy; that status is a planning result, never an installation action. The current full catalog has zero dependency edges and all 16,425 records remain `UNVERIFIED`. Compatibility evidence is static. Registry snapshot verification covers generated registry artifacts; selected source-tree integrity is checked for a dry-run plan.

## Validation

- `python -m compileall -q uaw tests/test_uaw_phase3_1.py` passed.
- `python -m unittest discover -s tests -q`: **69 passed, 0 failed, 1 skipped**. The skipped test is the existing native Windows symlink creation test; its mocked guard test passed.
- `python -m uaw verify --json`: **valid**, registry `1.1.1`, **16,425** records, no diagnostics; category counts match the Phase 2.1 baseline. Full validation took about **47 seconds** on this host.
- Live CLI smoke checks passed for help, search, info, category listing, stats, doctor, and a selected-component dry-run. Stats reported 16,425 records; all 16,425 security states were `UNVERIFIED`. The selected Cursor plan found integrity valid and compatibility unverified, so it returned blocked with no actions performed.
- Fixture tests cover malformed/missing catalogs, snapshot hash mismatch, duplicate IDs, category mismatch, search/filter/pagination, record-based statistics, dependency failures, dry-run non-mutation, security/compatibility uncertainty, blocked-component discovery, JSON, exit codes, and diagnostic-only doctor behavior.
- The existing Phase 2.1 suite remains green. CLI and fixture operations did not change catalog records, snapshots, or physical component sources.

The selected component dry-run and simple discovery commands completed in a few seconds. Deep verification and doctor each perform full registry schema/index validation and are slower. Component integrity is checked for the selected plan; `verify` checks registry snapshot hashes rather than opening every component source tree.

## Phase 3.2 integration

Phase 3.2 extends the read-only proposal and policy assessment with deterministic candidate selection, dependency graphs, destinations, and manifests. A later installer still requires a separately reviewed mutation boundary and execution-time integrity/security rechecks. No installer mutation behavior is present.
