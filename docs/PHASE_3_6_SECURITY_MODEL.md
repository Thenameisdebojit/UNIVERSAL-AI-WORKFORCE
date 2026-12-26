# Phase 3.6 Security Model

## Update eligibility

An update requires an active installation with a consistent Phase 3.5 ownership manifest and every recorded file healthy. Missing, modified, shared, untracked, conflicted, or unverifiable content blocks the update. Candidate identity follows `logical_component_id`; names alone are not used. Unknown or invalid versions are not treated as older. Equal-version physical candidates remain ambiguous.

The target candidate is checked with the existing integrity verifier and Phase 3.3 security assessment. Recorded platform checks are applied. Trust state is read, never promoted. No source or installed component code is executed.

## Backup ownership and integrity

Backups use unique transaction-specific paths beside the inventory database. Source files are rechecked against the live ownership row before copy. Copies use exclusive destination creation and are verified by size and SHA-256. Backup metadata preserves the original installation record and file manifest. Before restore, the backup manifest and every backup file are revalidated, and unexpected backup files or links invalidate the backup. Backups are not overwritten or automatically deleted.

The backup manifest digest is unkeyed. It detects inconsistent local state but cannot authenticate against an attacker who can rewrite the database and recompute hashes. Backups are not encrypted.

## Promotion and rollback

The confirmed update rebuilds its plan. Every old target is checked against its known owned hash; new paths must be absent. Staging is isolated and verified before promotion. The resulting destination is enumerated without following links and must match the new registry file set and hashes. Removed files are deleted only after the ownership and current hash checks; directories are not recursively removed.

Automatic rollback restores only from an independently verified backup. Existing bytes must match the known old or target version before replacement. Unknown bytes, links, or untracked content are preserved and result in recovery-required state. Manual rollback also requires a healthy current installation and creates a safety backup before restoration.

## Recovery and consistency

Lifecycle JSON journals and SQLite records track progress. Filesystem and database commits are separate resources, so they are not globally atomic. A crash with a valid backup and known file contents can be reconciled. Missing backups, corrupt journals, or unknown file bytes result in `RECOVERY_REQUIRED`; recovery does not guess or delete uncertain data.

There remains a time-of-check/time-of-use race between filesystem checks and operating-system operations. The implementation does not claim protection against every hostile concurrent filesystem mutation.

## Dependency boundary

Only registry-declared dependencies are considered. A plan computes deterministic order, but the current executor changes one installation at a time. Uninstalled or version-mismatched dependencies block the operation. Dependency removals do not automatically uninstall anything.
