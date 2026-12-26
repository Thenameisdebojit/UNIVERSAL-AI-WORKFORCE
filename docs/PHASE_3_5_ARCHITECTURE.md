# Phase 3.5 Architecture: Installation Tracking and Uninstall

## Scope

Phase 3.5 adds a local inventory for installations produced by the Phase 3.4 file installer. The registry remains the source of available component definitions; the inventory remains the source of local installation and ownership records. Inventory commands operate without loading the registry. The subsystem records files only after the Phase 3.4 filesystem transaction has promoted and verified them.

## Components and flow

`InstallationEngine` builds a pending record from the already verified installation manifest. `InstallationRepository` writes a durable JSON transaction journal and a pending SQLite transaction before file changes. Once the Phase 3.4 transaction commits, it hashes the installed tree and stores installation rows, file ownership rows, and transaction events in one SQLite transaction. Tracking failure is surfaced as an installation failure; the engine attempts filesystem rollback and retains recovery evidence if rollback is incomplete.

`verification.py` checks the database ownership manifest, path containment, link/reparse-point boundaries, regular-file type, size, and SHA-256. It enumerates unexpected files without following links. `Uninstaller` builds a fresh dry-run plan and rebuilds it on confirmation. Each candidate is checked again, moved into a same-volume quarantine path, hashed there, and unlinked only if it still matches. A pending journal captures per-file progress. `RecoveryManager` can reconcile a pending install only when the full destination tree matches the pending ownership data; uninstall reconciliation checks its journal and installation data before updating state. Orphan reporting does not delete or repair data.

## Consistency model

Filesystem changes and SQLite commits are separate resources, so there is no cross-resource atomicity claim. A pending journal is written before install file changes. On ordinary database-recording failure the engine attempts transaction rollback. After a crash, `uaw recover` can record a fully verified pending installation or report that recovery is needed. It does not guess at incomplete trees. If both database and journal evidence are lost, an unrecorded installation cannot be safely discovered by scanning arbitrary files.

Uninstall journals record removal intent and per-file results. The operation can be partially complete if the process or filesystem fails. File ownership records remain available for retry and diagnosis. A retry starts with a new plan; already removed files remain reported missing/removed and are never recreated.

## Local storage

On Windows, SQLite is stored under `%LOCALAPPDATA%\UniversalAIWorkforce\installations.sqlite3`. On other platforms it uses `$XDG_DATA_HOME/uaw/installations.sqlite3`, falling back to `~/.local/share/uaw/installations.sqlite3`. Journals are stored beside the database in `pending-transactions/`. SQLite foreign keys, WAL, full synchronous mode, a busy timeout, migration versioning, and indexed lookup columns are enabled.

## Safety boundaries

Uninstall removes only regular files in a consistent per-file ownership manifest with a matching current hash and no other active owner. Modified, missing, untracked, shared, or unverifiable content is preserved and reported. No component code is executed. Destination directories are retained because Phase 3.5 does not persist proof of ownership for each directory. SQLite hashes detect inconsistency but are not a signature: an attacker able to rewrite both database records and the manifest hash can forge a mutually consistent record. The implementation does not guarantee protection against hostile concurrent filesystem changes between checks and operating-system calls.

Windows reparse points and junctions are rejected by path-component validation when the platform exposes them. Link creation is privilege-sensitive on Windows; tests that require creating links are explicitly skipped when the host disallows it.
