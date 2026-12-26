# Component tree integrity

`registry.integrity` hashes every regular file inside a component directory, or the single primary file for file-shaped definitions. Files are sorted by normalized UTF-8 relative path. The tree digest incorporates each path, size, and per-file SHA-256. Empty directories do not affect the digest. File additions, removals, renames, and byte changes therefore change the tree hash.

Paths are relative POSIX paths in manifests. Absolute, drive-qualified, traversal, duplicate-normalized, symlink, and directory-junction paths are rejected. The implementation does not follow directory links. `verify_component_integrity` recalculates the actual tree; it does not accept the stored digest as evidence. `compare_integrity_manifests` reports added, removed, renamed, modified, and unchanged paths.

The backward-compatible `integrity.sha256` field remains and now equals the complete tree hash. New records also expose `tree_hash`, per-file hashes/sizes, count, total size, and generation timestamp. Schema 1.0 records can be migrated in memory with `registry.migrations.migrate_legacy_record`; IDs are preserved and hashes are recalculated from source.

CLI: `python -m registry.builder verify-integrity <uaw-id-or-logical-id> [--root REPOSITORY]`.
