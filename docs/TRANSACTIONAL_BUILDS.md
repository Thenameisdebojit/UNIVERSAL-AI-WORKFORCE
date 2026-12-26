# Transactional registry builds

The builder generates under a same-filesystem temporary staging directory. It copies current history, retains old schema files under `schemas/legacy-v1.0`, installs the new versioned schemas, writes category records, metadata, indexes and snapshot, then validates the complete staged catalog and calculates output hashes.

Snapshot conflicts are checked before the live catalog is moved. A snapshot records hashes of generated files, so a supporting-file change cannot hide behind an unchanged Phase 1 fingerprint. Existing snapshots are never overwritten.

At commit, the live catalog is renamed to a rollback directory and the validated staged catalog is renamed into place. A journal tracks the stage, rollback path, and commit phase. If the second rename fails, the old catalog is restored. A later build recovers an interrupted rename from the journal. These same-volume directory renames are atomic on the supported local filesystem; the short interval between the two renames is handled by rollback/recovery rather than described as a single atomic replacement.

Write, validation, and snapshot-conflict failures happen in staging and leave the live catalog unchanged. The repository also keeps a compressed pre-hardening copy at `backups/phase2.1/catalog-pre-hardening.zip`.
