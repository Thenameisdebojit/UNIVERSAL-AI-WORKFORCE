# Phase 3.7 architecture

## Scope

Phase 3.7 completes the operator-facing CLI and adds runtime configuration, diagnostics, packaging, cross-platform CI, filesystem security coverage, backup encryption support, and coordinated updates. Existing registry, security, installation, inventory, update, and rollback services remain the source of truth.

## CLI and configuration

`uaw.cli.main` remains the command entry point. `uaw.config` supplies defaults, JSON configuration, environment overrides, and CLI overrides in that order. Configuration writes use a temporary file and atomic replacement. `uaw.logging_setup` emits redacted text or JSON records; file logs rotate. Exit status mapping is centralized in `uaw.cli.exit_codes`. Shell completion output comes from `uaw.cli.completions`.

The `uaw` entry point is declared in `pyproject.toml`; `python -m uaw` remains supported. The package requires Python 3.10+ and has no mandatory third-party runtime dependency.

## Coordinated update flow

`MultiUpdateCoordinator` composes `UpdateEngine` and `RollbackEngine`. It makes a read-only plan, orders selected registry targets dependency-first, creates a global journal, then invokes the existing confirmed single-install update for each tracked installation. Each child update retains its own backup and lifecycle journal. On a child failure, completed children are rolled back in reverse order. This is a recoverable sequence, not a cross-resource atomic transaction.

Inventory schema version 3 adds `coordinated_transactions`; migrations from schema versions 1 and 2 are additive. `update-recover` first reconciles child lifecycle journals, then uses child lifecycle status and backup references to reconcile global journals. Incomplete or ambiguous evidence remains `RECOVERY_REQUIRED`.

## Backup encryption

Plain backups remain the default. Optional `cryptography` support enables AES-256-GCM with a scrypt-derived key. The passphrase is supplied through `UAW_BACKUP_PASSPHRASE` and is not persisted. Backup manifests retain stored and plaintext hashes, so verification covers ciphertext integrity and authenticated plaintext content.

## Runtime and CI

`doctor` reports runtime, SQLite, configuration, backup storage, disk, and filesystem capability findings without mutating the environment. GitHub Actions runs compile and unittest jobs on Ubuntu and Windows with Python 3.10 and 3.12. Link-specific skips remain visible in test output.

## Limits

No live CI run was available during implementation. Optional encryption was not executed in this environment because `cryptography` is not installed. Coordinated plans only update installations already represented in the inventory; they do not install missing dependencies. A running process can still race path checks because Python path operations do not provide a portable handle-relative transaction primitive.
