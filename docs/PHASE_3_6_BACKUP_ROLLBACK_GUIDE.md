# Backup and Rollback Guide

Every authorized update attempts to create a unique backup before staging or changing the destination. Backups store the prior installation metadata, ownership manifest, per-file paths, sizes, and SHA-256 values under the inventory database's sibling `backups/` directory. They remain until a future explicit retention policy; UAW does not prune them.

```powershell
python -m uaw backups uaw-install:INSTALLATION_ID
python -m uaw backup-info uaw-backup:BACKUP_ID
python -m uaw rollback uaw-install:INSTALLATION_ID
python -m uaw rollback uaw-install:INSTALLATION_ID --backup uaw-backup:BACKUP_ID --confirm
```

Rollback is a dry run by default. A confirmed rollback rechecks the current installation and backup, creates a safety backup of the current version, restores verified files, and updates the existing installation ID. Modified, missing, untracked, or uncertain current content blocks manual rollback. Automatic update rollback uses the same verified backup checks. If restoration cannot be proven, the installation is marked `RECOVERY_REQUIRED` and evidence remains available.

Backups are local, unencrypted data. Keep the database, journals, and backup directory together when backing up UAW state. Do not edit backup files or manifest rows manually; a mismatch makes the backup unusable.
