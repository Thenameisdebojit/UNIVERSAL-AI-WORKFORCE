# Phase 3.5 Implementation Report

## Result

**COMPLETE WITH CAVEATS**

Phase 3.5 adds persistent SQLite installation tracking, per-file ownership/integrity data, verification, safe-by-default uninstall, transaction history, explicit recovery, orphan reporting, CLI integration, tests, and this documentation set. Registry data and trust state are not modified. Installation remains file-only and does not execute or activate components.

## Implemented

- SQLite inventory with versioned schema, foreign keys, indexes, WAL, busy timeout, and parameterized queries.
- Durable pending install/uninstall JSON journals and SQLite transaction events.
- Tracking integrated after Phase 3.4 has committed and verified files. Failure is reported and rollback is attempted; unresolved state remains journaled.
- Ownership manifest consistency, path containment, link/junction checks, regular-file checks, size and SHA-256 verification, shared-owner detection, and untracked-file reporting.
- Dry-run uninstall by default. Confirmed uninstall rebuilds the plan, rechecks candidates, quarantines and rehashes files, and records per-file outcomes.
- Registry-independent inventory command dispatch for installation list (`list --installations`), info, locate, verify, uninstall, history, orphans, and recover.
- Safe reconciliation of pending operations without automatic cleanup of uncertain data.

## Verification

Command: `python -m unittest discover -s tests -q`

Result: **132 tests run, all passed, 4 skipped**. The skipped cases require Windows symlink creation that is unavailable on this host. Three skips are existing registry/Phase 3.4 link tests; one is the Phase 3.5 tracked-file symlink escape test. Phase 3.5 alone: **16 tests run, all passed, 1 platform skip**.

The tests include real temporary filesystem installs, multiple destinations, concurrent SQLite writers, tracking failure, install recovery, hash/size recording, modified/missing/untracked files, tampered paths, shared ownership, dry-run safety, idempotent uninstall, interrupted quarantine recovery, and the conditional symlink escape check.

## Caveats and limits

- A filesystem and SQLite cannot commit atomically together. Journals, rollback attempts, and explicit reconciliation reduce and expose inconsistency; they do not eliminate it.
- Link creation was unavailable on this Windows host, so the real symlink attack test was skipped. Junction behavior is guarded in code but was not exercised by an actual junction test in this run.
- Installation destination directories are retained after uninstall because directory-level ownership is not recorded. Empty transaction quarantine directories are cleaned when safely possible.
- An attacker with write access to the inventory database can alter both ownership rows and their unkeyed manifest hash. This is consistency checking, not cryptographic authentication.
- Concurrent hostile filesystem mutation can still race checks and OS operations; no universal race-free guarantee is claimed.
- Orphan discovery is limited to database records and surviving transaction journals. Arbitrary unrecorded filesystem trees cannot be safely inferred or removed.
- Inventory `list` is opt-in with `--installations` to preserve the earlier registry category-list behavior.

## Changed areas

New `uaw/installer/inventory/` modules provide database, repository, tracking, verification, recovery, and uninstall behavior. `uaw/installer/engine.py`, the installation manifest, transaction cleanup, exceptions, and `uaw/cli/main.py` were integrated. Phase 3.5 tests live in `tests/test_uaw_phase3_5.py`.
