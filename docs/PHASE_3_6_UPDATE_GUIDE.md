# Update Guide

## Find and inspect updates

```powershell
python -m uaw updates
python -m uaw updates --all --json
python -m uaw update-info uaw-install:INSTALLATION_ID
python -m uaw update-plan uaw-install:INSTALLATION_ID --json
python -m uaw update-plan uaw-install:INSTALLATION_ID --tree --explain
```

`updates` shows update-eligible candidates by default. `--all` includes up-to-date, unknown, conflicted, and blocked cases. Inspect the detailed plan for dependency, security, compatibility, ownership, and file changes. A plan is read-only and does not authorize an update.

## Update

```powershell
python -m uaw update uaw-install:INSTALLATION_ID
python -m uaw update uaw-install:INSTALLATION_ID --confirm
```

Without `--confirm`, UAW returns the plan and writes no component files. Confirmed updates rebuild the plan, create and verify a backup, stage the target tree, and recheck ownership before each promotion. Modified, missing, untracked, shared, or unverifiable content blocks the update. Dependency changes requiring another installation to change are blocked.

The registry root is selected with the existing global `--root` option. The candidate must exist in that registry and pass current security and integrity checks.

## Recovery

```powershell
python -m uaw update-recover
python -m uaw update-history
python -m uaw backups uaw-install:INSTALLATION_ID
```

Recovery uses a verified backup only. `RECOVERY_REQUIRED` means UAW could not prove all current bytes and left evidence in place; inspect the history and files before any manual action.
