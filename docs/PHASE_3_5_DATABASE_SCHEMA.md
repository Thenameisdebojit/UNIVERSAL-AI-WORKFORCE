# Phase 3.5 Database Schema

The local inventory uses SQLite schema version 1 (`PRAGMA user_version = 1`). Creation is recorded in `schema_migrations`. Foreign-key enforcement is enabled on every connection. Mutations use `BEGIN IMMEDIATE`; timestamps are UTC ISO-8601 strings ending in `Z`.

## `installations`

One row per physical installation; the same component can have multiple rows.

| Column | Meaning |
| --- | --- |
| `installation_id` | Primary key, generated `uaw-install:<uuid>` |
| `component_id`, `logical_component_id` | Physical and logical registry identities where available |
| `component_name`, `component_category` | Display and category metadata |
| `installed_version` | Recorded component version, nullable when unknown |
| `source_reference`, `provenance_json` | Sanitized source reference and selected provenance facts |
| `destination_path`, `installation_scope`, `target_platform` | Installed location and target metadata |
| `transaction_id` | Install transaction that created the ownership record |
| `installation_status` | `ACTIVE`, `UNINSTALLED`, `PARTIAL_UNINSTALL`, or `RECOVERY_REQUIRED` |
| `manifest_hash` | SHA-256 of canonical ownership metadata; consistency check, not keyed authentication |
| `destination_created` | Currently false; directory ownership is not proven by this phase |
| `installed_at`, `updated_at` | UTC timestamps |

## `installed_files`

One row per recorded file, with unique `(installation_id, relative_path)` and a foreign key to `installations`.

| Column | Meaning |
| --- | --- |
| `file_id` | Integer primary key |
| `installation_id` | Owning installation |
| `relative_path`, `absolute_path` | Canonical path beneath recorded destination and expected absolute path |
| `file_size`, `sha256` | Installed size and content digest |
| `file_status` | `HEALTHY`, `MODIFIED`, `MISSING`, `REMOVED`, `UNVERIFIABLE`, or `CONFLICTED` |
| `installed_at` | UTC timestamp |

## `transactions`

One row per install/uninstall operation. `transaction_id` is primary key; optional `installation_id` references an installation. Fields include type and state, component ID, source and target destinations, start/completion timestamps, error summary, recovery status, and serialized payload. Install transaction rows exist before filesystem mutation; completion changes the state after files are committed and verified. Uninstall states can be `COMPLETED` or `PARTIAL`; pending state remains available for recovery.

## `transaction_events`

Append-style event records with `event_id`, transaction foreign key, event type, JSON details, and UTC creation time. Events document prepare, recording, failure, completion, and recovery updates.

## Indexes and journal files

Indexes cover installation component/status/destination, file absolute path/status, transaction status and component/time, and transaction event order. Pending JSON journals are atomically replaced files in `pending-transactions/` beside the SQLite database. The journal is necessary because SQLite cannot atomically commit filesystem operations.

## Migrations and backup

The current schema initializes from version 0 to version 1 in one SQLite transaction. A database with a newer `user_version` is rejected. Back up the database together with `pending-transactions/`; copying only one can lose evidence needed to reconcile an interrupted operation. The default path is `%LOCALAPPDATA%\UniversalAIWorkforce\installations.sqlite3` on Windows and `$XDG_DATA_HOME/uaw/installations.sqlite3` (or `~/.local/share/uaw/installations.sqlite3`) elsewhere.
