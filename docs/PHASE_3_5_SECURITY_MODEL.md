# Phase 3.5 Security Model

## Ownership proof

An installation is removable only when its database row and stored file rows produce the recorded deterministic manifest hash, every relative path is safe and resolves lexically beneath the recorded destination, each absolute path agrees with that destination, and no other active installation claims the same absolute path. Each current target must be a regular non-link file with the recorded byte size and SHA-256. Matching names alone never establish ownership.

The manifest hash covers installation ID, component ID, destination, transaction ID, and sorted per-file relative/absolute paths, sizes, and hashes. File contents are checked again at uninstall time. Inventory data is still local mutable state: the unkeyed digest detects accidental or partial inconsistency, not a malicious database editor who can recompute it.

## Verification states

Verification reports `HEALTHY`, `MODIFIED`, `MISSING`, `PARTIAL`, `UNTRACKED`, `CONFLICTED`, `UNVERIFIABLE`, or `UNINSTALLED`. A missing file is not recreated. Modified and untracked files are preserved. A corrupt ownership record, unsafe path, link/reparse point, special file, or shared-file claim blocks destructive processing.

## Uninstall controls

Uninstall is a dry run unless `--confirm` is supplied. Confirmation creates a new plan and repeats ownership, boundary, type, sharing, and hash checks; it does not reuse a stale preview. The process journals intent, moves one candidate to a transaction-specific quarantine on the same volume, rehashes it, and unlinks only the matching quarantined file. Per-file outcomes and the transaction remain available for diagnosis. Modified, missing, and unexpected content is preserved. The implementation never recursively deletes an installation directory. Directories are retained because directory-level ownership is not currently recorded.

## Filesystem boundaries

Path traversal and existing symlink/junction components are rejected. Targets must be regular files. Verification walks without following symlinks and reports links as unexpected or unverifiable. Windows junction checks use `Path.is_junction` where available. Tests that create links can be skipped by Windows when the process lacks link-creation privileges; this run skipped that Phase 3.5 test.

Checks are repeated immediately before removal, but filesystem APIs do not provide a portable transaction that pins every checked path against a hostile concurrent actor. The implementation does not claim race-free deletion under hostile concurrent mutation.

## Data and execution boundaries

The database and pending journal live outside component installation roots. No installed component is executed or activated by inventory, verification, recovery, or uninstall. Registry trust state is not changed. Orphan reporting is read-only and does not delete or repair content.

## Windows and database protections

The default database lives in `%LOCALAPPDATA%\UniversalAIWorkforce`; other platforms use the XDG data directory. SQLite foreign keys, WAL, full synchronous mode, and a busy timeout are used. POSIX database files are chmod 0600 where supported. This does not replace OS account permissions, disk encryption, backups, or protection from a process running as the same user.
