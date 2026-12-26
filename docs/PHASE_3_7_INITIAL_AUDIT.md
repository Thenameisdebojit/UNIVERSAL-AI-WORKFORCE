# Phase 3.7 Initial Repository Audit

Audit performed before Phase 3.7 source changes. Repository state and Phase 3.6 interfaces were inspected on 2026-12-26.

## Current architecture

The workspace is a multi-project repository containing the registry and auditor, a large collection of component content, and the `uaw/` Python package. The UAW package contains `cli`, `registry`, `installer`, `installer/inventory`, `installer/updates`, `security`, `runtime`, and output formatting. Registry data is stored under `catalog/`, with separate review and audit artifacts. Component files remain source data; UAW installation/update code copies them as inert files and does not import or execute them.

The CLI entry is `uaw/__main__.py`, which delegates to `uaw.cli.main.main`. There is no `pyproject.toml`, `setup.py`, or `setup.cfg`; therefore no installable console-script entry point exists. Root `requirements.txt` contains no declared runtime package set. The application currently relies on Python standard-library modules plus repository-local `registry` and `auditor` packages.

## Existing CLI inventory

Commands registered in `uaw/cli/main.py`:

`search`, `info`, `list`, `stats`, `verify`, `doctor`, `install`, `plan`, `locate`, `uninstall`, `history`, `orphans`, `recover`, `updates`, `update-info`, `update-plan`, `update`, `backups`, `backup-info`, `rollback`, `update-history`, `update-recover`, `security check/scan/report`, `compatibility check`, and `policy explain`.

The global option is `--root`. JSON exists on most leaf commands but not through one global output policy. The shared formatter is `uaw/output/formatter.py`. Exit values are currently command-specific and generally use 0, 1, and 2; no centralized exit contract, quiet/verbose controls, `--version`, configuration commands, interactive mode, or completion command exists. `doctor` reports basic runtime/registry details and is read-only.

## Installation, update, backup, and rollback workflows

Installation planning and execution reuse the Phase 3.2 planner, Phase 3.3 assessment, source integrity verifier, destination validator, and Phase 3.4 file transaction. Installation writes require `--confirm`; registry trust is not promoted and components are not executed.

Phase 3.5 stores local installation/file ownership in SQLite. Verification checks manifest consistency, paths, file types, hashes, shared ownership, and unexpected files. Uninstall is dry-run unless confirmed.

Phase 3.6 added logical-ID version detection, update planning, single-install update execution, backup creation/verification, manual rollback, and update recovery. The updater rebuilds its plan before confirmation, verifies current ownership, stages files, and restores from a verified backup after known failures. A schema-v2 migration adds `lifecycle_transactions`, `backups`, and `backup_files` while leaving Phase 3.5 tables in place. Existing backups are plaintext and are not automatically removed.

## Transaction and recovery design

Phase 3.4 uses a transaction object and transaction-specific staging paths. Phase 3.5 journals installation/uninstall work in JSON alongside SQLite. Recovery is explicit through `recover`. Phase 3.6 uses separate lifecycle rows and JSON journals; recovery restores only from a verified backup and refuses unknown file contents. SQLite and filesystem operations cannot be atomic together. There is no shared cross-command locking coordinator, and Phase 3.6 can update only one installation at a time.

## Filesystem security mechanisms

`destination_validator.py` checks path components with `lstat`, rejects symlinks and Windows junctions where `Path.is_junction` exists, and validates lexical boundaries. `filesystem.py` uses safe relative paths, `O_NOFOLLOW` when available for source files, exclusive staged file creation, resource bounds, and SHA-256 verification. Staging and backups use unique paths. Update promotion rechecks owned file hashes and enumerates the final destination without following links. Rollback verifies backup contents and accepts only known old or target bytes.

The code does not use POSIX `dir_fd`-relative operations, Windows reparse-point-aware handles, or a common lock around a complete filesystem transaction. Checks reduce risk but do not establish race-free behavior against a hostile concurrent process. Windows symlink creation is privilege-sensitive; recent tests explicitly skip link cases when this host returns WinError 1314. No Windows or Linux CI workflow is present in the repository.

## Backup security model

Backups are stored below the inventory database's parent directory in a separate `backups/` tree. Backup records preserve an installation manifest and file hashes. Verification checks recorded and actual file sets, link/junction absence, sizes, and hashes. The manifest digest is unkeyed and is not authentication against an attacker able to rewrite the DB. Backup encryption, key management, and retention controls are not implemented. Backup files are not automatically pruned.

## Test coverage and gaps

The repository has unittest suites for the auditor, registry hardening, and UAW Phases 3.1 through 3.6. The last Phase 3.6 run recorded 151 tests passing with 5 skips, all skips caused by unavailable Windows link creation. Tests use temporary directories and real file operations for core installation, tracking, update, backup, and rollback flows.

Gaps include: no Windows/Linux CI matrix; no executed Windows junction test; no coordinated multi-install transaction; no production-scale benchmark suite; no backup encryption; limited E2E CLI lifecycle coverage; no config migration tests because centralized config does not yet exist; no structured logging/redaction test suite; and no race-resistant native handle implementation.

## Four Phase 3.6 limitations to address

1. Windows symlink/junction behavior has not been fully executed in CI; host-level symlink tests were skipped.
2. Updates handle one installation at a time and block dependencies requiring coordinated changes.
3. Performance measurements are one-file temporary fixtures, not production-scale benchmarks.
4. Backups are plaintext. Filesystem checks also retain TOCTOU limits; the implementation does not claim race-free behavior.

## Proposed implementation sequence

1. Add packaging metadata and console entry point without changing `python -m uaw`.
2. Add version/config management with explicit precedence, validation, unknown-key reporting, and secret-safe output.
3. Centralize global CLI options, output, error mapping, and logging; retain existing command spellings and confirmation gates.
4. Expand read-only doctor checks and add shell completion scripts/installation guidance.
5. Add Windows and Linux CI link/path tests. Record host skips separately from CI results.
6. Design coordinated multi-install updates over existing plans/backups and journal/migration conventions; add transaction-wide failure recovery before enabling `update --all` writes.
7. Add reproducible synthetic benchmarks and report synthetic results separately from registry observations.
8. Evaluate authenticated backup encryption using a vetted available dependency and explicit key lifecycle. If a suitable dependency/key-store cannot be justified or installed in this environment, keep encryption unavailable and document it rather than implementing cryptography.
9. Improve race resistance with platform-supported primitives and retain explicit residual-risk language.
10. Add isolated end-to-end CLI tests, docs, full regression, compile, and platform workflow verification.

## Compatibility risks

- Packaging could make repository-local `registry` imports unavailable unless both packages are included correctly.
- Centralizing exit codes can alter scripts that currently depend on command-specific return values.
- Global argparse options must preserve existing placement and flags.
- Configuration environment variables and CLI overrides must not silently change existing default paths.
- Multi-component updates require a new transaction boundary and schema; existing install/backup/history records must not be rewritten or deleted.
- Encryption must remain opt-in so existing plaintext backups stay readable.
- Interactive prompts must not replace explicit `--confirm` authorization or make noninteractive calls block.
- CI configuration must never execute component sources or mutate production registry data.

## Missing requested files

The directive refers to `PHASE_3_6_IMPLEMENTATION_ASSESSMENT.md` and `PHASE_3_6_INSTALLATION_MANAGEMENT_GUIDE.md`; those exact files are absent. The Phase 3.6 implementation report, security model, update guide, backup/rollback guide, and database migration guide were read instead. No existing `.github` workflows or package metadata were found.
