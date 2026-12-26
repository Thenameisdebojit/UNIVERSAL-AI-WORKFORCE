# Phase 3.4 Security Model

## Authorization and policy

uaw install COMPONENT_ID is a dry-run. A real write requires explicit --confirm. The CLI emits a preflight summary to standard error before beginning writes. A plan's approved status, plan digest, or user-supplied manifest is not authorization.

For every component in the selected dependency graph, the engine:

1. Resolves it from the currently loaded registry.
2. Rebuilds the plan and validates any supplied plan digest against it.
3. Rechecks Phase 2.1 integrity using the registered file hashes.
4. Runs Phase 3.3 assessment again and requires inert-file eligibility.
5. Rejects blocked compatibility for a requested AI platform.
6. Validates source paths, destination paths, resource limits, and conflicts.

Registry security state is never updated. Installation does not imply trust. Execution eligibility remains false.

## Conflict policies

- fail_if_exists is the default and rejects an existing destination.
- skip_existing skips the entire component destination. It does not merge or partially write into existing user content.
- replace_with_authorization requires --confirm; the existing destination is moved to a transaction-specific backup under .uaw-backups before promotion. Successful backups are retained. A failed promotion attempts to restore the backup.

Replacement is offered only as an explicit user-authorized operation with a same-base rename backup. The engine never recursively deletes a pre-existing destination. Rollback removes a promoted path only after its exact file set and hashes still match this transaction.

## Source and destination checks

The engine rejects path traversal, source symlinks/junctions, non-regular source files, changed source hashes, invalid manifest paths, unsafe destinations, unexpected staging files, size/count excesses, and conflicts that appear before commit. It opens source files with O_NOFOLLOW where available and uses exclusive destination file creation in staging.

Windows reparse-point checks use lstat and Path.is_junction where available. Standard-library path APIs cannot fully eliminate races from a hostile same-user process that can concurrently rewrite the destination tree. A destination protected from untrusted concurrent writers is required for the strongest practical guarantee. The engine does not claim universal race-free filesystem operations.

## Recovery

Staging roots are transaction-specific and live under .uaw-staging inside each selected base. On failure, the engine attempts to remove only those roots and any promoted destinations whose contents still verify as transaction-owned. Replacement backups are restored on failure when the destination path is still free. Unexpected or modified files cause rollback to stop rather than delete data it cannot prove it owns. Failures include transaction state history in CLI error output.

Phase 3.4 returns a structured manifest but does not persist installation history. Persistent inventory, uninstall, repair, and lifecycle management are deferred to Phase 3.5.

