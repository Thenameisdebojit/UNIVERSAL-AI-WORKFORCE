# Phase 3.6 Database Migration

Phase 3.6 advances the installation inventory schema from version 1 to version 2. Initialization applies the migration in a SQLite `BEGIN IMMEDIATE` transaction and records it in `schema_migrations`. Existing Phase 3.5 `installations`, `installed_files`, `transactions`, and `transaction_events` remain in place; no registry schema changes are made.

## Added tables

- `lifecycle_transactions`: update/rollback identity, installation foreign key, old/new component and version, state, timestamps, error, recovery status, and serialized payload.
- `backups`: backup identity, lifecycle and installation foreign keys, unique backup path, saved manifest JSON and digest, verification flag, and creation timestamp.
- `backup_files`: per-backup relative path, absolute backup path, size, and SHA-256 with unique `(backup_id, relative_path)`.

Indexes cover lifecycle state/installation and backup installation/file lookups. Existing Phase 3.5 transaction type constraints do not need rebuilding.

## Compatibility and recovery

New databases initialize directly through v1 creation and v2 migration. Existing v1 databases gain only the new tables/indexes and retain installation rows. Databases with a newer schema version are rejected. SQLite and filesystem operations are not atomic together; lifecycle journals and verified backups support conservative recovery.

Back up the SQLite file, its `pending-transactions/` directory, and `backups/` directory as one set. Restoring only the database or only its backup/journal files can make a lifecycle transaction unrecoverable.
