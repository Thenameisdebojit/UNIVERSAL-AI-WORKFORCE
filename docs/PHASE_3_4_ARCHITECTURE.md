# Phase 3.4 Architecture: Universal Installation Engine

## Scope and trust boundary

The engine copies registry-listed files only. It never imports modules, runs scripts, launches servers, activates hooks, enables plugins, or changes registry trust. The CLI loads the registry through RegistryAdapter with deep validation for installation. Every install operation creates a fresh plan and reruns integrity and Phase 3.3 security checks; an earlier plan is descriptive and never authorizes a write.

AI platform targets are accepted as compatibility targets. The Phase 3.2 destination model has no documented per-platform installation paths, so the engine uses only its existing user, project, workspace, and runtime scopes.

## Components

- engine.py rebuilds the plan, verifies any supplied plan against a freshly generated plan, reassesses security and compatibility, validates source and destination trees, applies conflict policy, and coordinates the transaction.
- integrity_verifier.py reuses registry.integrity.verify_component_integrity and maps registry paths to the component integrity root.
- destination_validator.py validates canonical paths and checks existing ancestors for symlinks and junctions before writes.
- filesystem.py checks source types and relative paths, streams files through bounded buffers, creates files exclusively in staging, and verifies exact path/size/SHA-256 sets.
- transaction.py stages each component under its destination base, promotes same-volume staged directories, and rolls back only transaction-owned paths it can verify.
- models.py defines legal transaction transitions and resource limits.
- conflict_detector.py implements fail, skip, and authorized replacement decisions.
- install_manifest.py returns transaction evidence separately from registry records; it does not persist Phase 3.5 history.

## Transaction lifecycle

CREATED -> VALIDATING -> PREPARING -> COPYING -> VERIFYING -> COMMITTING -> INSTALLED

VALIDATING can also end in DRY_RUN, SKIPPED, or BLOCKED. Any pre-commit write failure moves through ROLLING_BACK to ROLLED_BACK or FAILED.

INSTALLED is reached only after staged files and promoted files match the manifest. A multi-component plan is promoted component by component. A failure after one promotion triggers rollback of verified transaction-owned outputs and restoration of authorized replacement backups. Multi-destination operations are not globally atomic.

## Security gates and plan validation

The engine requires a resolved component ID, no unresolved dependency/integrity/security conflicts, a valid Phase 2.1 source manifest, a complete current Phase 3.3 assessment, inert-install eligibility, an allowed destination, and preflight conflict resolution. Execution eligibility is always false.

When an API caller supplies a plan, its plan digest must be valid and must match the plan rebuilt from the current registry and arguments. The CLI does not accept a plan file. User authorization is separate from plan status.

## Filesystem and atomicity model

Source files must be manifest-listed regular files under the registry root, with no symlink or junction in their path. Destination paths are checked for traversal and existing reparse points. Files are streamed in 1 MiB chunks by default and must match expected size and hash. Staging is inside the destination base so same-volume directory promotion can use rename semantics. No-overwrite is the default.

The Python standard library does not expose one portable, race-free directory-handle-relative write API across Windows, POSIX, and network filesystems. The engine checks for redirection before and during writes and uses exclusive file creation, but an adversarial local process with write access to the same destination base can still race path checks. Same-volume rename is generally atomic for one directory on local filesystems; network filesystems and multi-component transactions do not have a universal atomicity guarantee. These limits are reported rather than overstated.

## Resource limits

Defaults are 10,000 files per plan, 128 MiB per file, and 2 GiB aggregate source bytes. Copy and hashing use bounded chunks. Limits can be supplied through InstallLimits by an embedding caller.

