# Phase 3.6 Architecture: Update and Rollback

## Integration

Phase 3.6 extends the Phase 3.5 inventory and reuses `ComponentResolver`, `Version`, dependency graph construction, `source_tree`, Phase 3.3 `assess_component`, and Phase 3.5 `verify_installation`. It does not create a second general installer. `uaw/installer/updates/` contains detection, deterministic planning, backup, update, rollback, and recovery layers.

Update detection matches `logical_component_id` and compares only parseable versions using the existing version implementation. The target remains a physical registry record. Equal-version physical ties remain conflicted. The planner verifies current ownership and target source integrity, compares file paths and hashes, runs security and compatibility checks, and proposes dependency order using the existing graph builder.

## Update lifecycle

1. Build a read-only plan; reject unknown/ambiguous versions, unhealthy ownership, policy failures, incompatible targets, and unsafe dependency sets.
2. On `--confirm`, rebuild the plan and revalidate the candidate, source integrity, security, compatibility, ownership, and current hashes.
3. Create a lifecycle journal and SQLite row, then copy the verified current owned files into a unique backup directory outside the component source and destination.
4. Hash and independently reopen the backup. Only then stage and verify the new file tree.
5. Recheck each destination path and old hash. Promote file-by-file, verify that the exact new file set is present, then replace the live inventory manifest inside one SQLite transaction.
6. If promotion or DB commit fails, restore only old backup files whose backup hashes validate and only when current bytes match either known old or known target content. If evidence is incomplete, retain the journal and mark recovery required.

The filesystem update is not globally atomic. Backups are never automatically pruned. Destination directories are retained.

## Rollback and recovery

Manual rollback first verifies the current installation and selected backup. It also creates a safety backup of the current version. It restores from the selected backup and updates the existing installation ID and live ownership rows only after file verification. `update-recover` restores from the transaction's verified safety backup; if evidence is missing or a file has unknown bytes, it reports recovery required and preserves data.

## Dependencies

Dependency resolution uses registry-declared metadata and deterministic graph ordering. The live registry has no declared dependency edges, which is reported as lack of evidence. The current executor updates one installation at a time. A plan that requires installing or updating a dependency to a different version is blocked pending a coordinated multi-install transaction implementation. Dependency removals are reported and do not trigger automatic uninstall.

## Data storage

Schema version 2 adds `lifecycle_transactions`, `backups`, and `backup_files`, while preserving the Phase 3.5 transaction tables and installation records. Existing schema version 1 databases migrate inside a SQLite transaction. Journals and backup directories are beside the inventory database.

## Boundaries

No component code executes or activates. Security trust states and registry records are not changed. Modified, missing, shared, untracked, or unverifiable installations cannot be updated or rolled back. Filesystem/SQLite atomicity and immunity to hostile concurrent mutation are not claimed.
