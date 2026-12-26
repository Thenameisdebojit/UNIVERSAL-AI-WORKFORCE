# Phase 3.6 Implementation Report

## Verdict

**COMPLETE WITH CAVEATS**

Phase 3.6 implements version-aware update detection, read-only plans, file-level changes, dependency analysis, schema-v2 backup/lifecycle storage, verified backups, dry-run and confirmed update, automatic rollback, manual rollback, lifecycle recovery, and CLI commands. See known limits below: dependency changes needing multiple installations are blocked, and only fixture-scale timings were measured.

## Architecture and behavior

- `updates/detector.py` matches logical identity and compares parseable physical candidates. Unknown versions are not ordered; equal-version candidate ties are conflicted.
- `updates/planner.py` uses Phase 3.5 ownership verification, `source_tree`, Phase 3.3 security/compatibility assessments, and the Phase 3.2 dependency graph. Plans classify `ADDED`, `MODIFIED`, `UNCHANGED`, and `REMOVED` files by path, size, and SHA-256.
- `updates/backup.py` creates unique backups outside the source tree, validates each copied file, persists a manifest and file rows, and never prunes backups.
- `updates/engine.py` rebuilds plans at confirmation, revalidates policy and source, stages and hashes files, promotes file-by-file, verifies the final tree, and records the new inventory manifest. It restores from a verified backup after failure when all current bytes can be identified safely.
- `updates/rollback.py` supports dry-run and explicit rollback from verified backups, preserving the current version in a safety backup first.
- `updates/recovery.py` reconciles journaled operations from verified backups and otherwise reports `RECOVERY_REQUIRED`.

## Database

Schema version 2 adds `lifecycle_transactions`, `backups`, and `backup_files`; the v1 schema and existing installations remain intact. Existing Phase 3.5 `transactions` types are unchanged. Lifecycle state and backup metadata are separately indexed and foreign-keyed.

## CLI

```powershell
python -m uaw updates [--scope user] [--platform codex] [--category skills] [--all] [--json]
python -m uaw update-info INSTALLATION_ID
python -m uaw update-plan INSTALLATION_ID [--include-optional] [--tree] [--explain] [--json]
python -m uaw update INSTALLATION_ID [--confirm]
python -m uaw backups INSTALLATION_ID
python -m uaw backup-info BACKUP_ID
python -m uaw rollback INSTALLATION_ID [--backup BACKUP_ID] [--confirm]
python -m uaw update-history [--installation-id INSTALLATION_ID]
python -m uaw update-recover
```

## Tests and checks

Command: `python -m unittest discover -s tests -q`

Result: **151 tests run, all passed, 5 skipped**. The 5 skips require Windows link creation unavailable on this host: existing registry/Phase 3.4 symlink cases, the Phase 3.5 file-symlink escape case, and the Phase 3.6 backup symlink escape case. Phase 3.6 alone: **19 tests run, 18 passed, 1 platform skip**. `python -m compileall -q uaw tests` passed. CLI help smoke checks passed for `uaw`, `uaw update`, and `uaw rollback`; an actual-registry `updates --all --json` smoke run exited 0 with zero tracked installs in its isolated temporary inventory.

The Phase 3.6 tests cover logical-identity detection, unknown/invalid/downgrade/ambiguous versions, deterministic file planning, dry-run, verified backup, successful update, modified-file blocking, promotion failure and automatic restore, manual rollback, backup tampering, v1 migration preservation, recovery from a verified backup, and CLI dry-run.

## Measured fixture timings

Measured on a temporary one-file synthetic component on the current Windows host; these are functional fixture timings, not production-scale estimates:

| Operation | Time |
| --- | ---: |
| Update plan | 26.07 ms |
| Confirmed update including backup, staging, promotion and verification | 260.42 ms |
| Independent backup verification | 1.75 ms |
| Installed ownership verification | 6.54 ms |
| Manual rollback | 122.48 ms |

## Security limits

Updates block unless the entire current installation verifies healthy with no untracked files. Backup files are independently hashed. Update and rollback plans are rebuilt at confirmation. Recovery refuses unknown current bytes. Checks still have filesystem race windows; SQLite manifest digests are not keyed signatures. Backups are not encrypted and require normal local account/disk protections.

## Known limitations

- The executor handles one installation at a time. Dependencies absent or at a different required version block execution; no coordinated multi-install transaction is claimed.
- Detection classifies version availability. The CLI adds plan eligibility and policy blockers; callers should inspect the full update plan before authorizing.
- The real registry's dependency graph has zero edges, so dependency behavior is tested with synthetic records, not represented as real evidence.
- Windows link/junction behavior depends on host privileges and was not exhaustively exercised in this run.
- Backups persist indefinitely; no cleanup or retention policy is implemented.
- Performance values are synthetic fixture measurements and are not production-scale estimates.
