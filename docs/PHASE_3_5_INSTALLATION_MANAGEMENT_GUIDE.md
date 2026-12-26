# Installation Management Guide

Phase 3.5 tracks files installed by UAW. Inventory commands do not need the registry. Existing registry `list` behavior is preserved; add `--installations` to list tracked installs.

## Commands

```powershell
python -m uaw list --installations
python -m uaw list --installations --scope user --platform codex --status ACTIVE --search accessibility
python -m uaw list --installations --json
python -m uaw info uaw-install:INSTALLATION_ID
python -m uaw locate uaw-install:INSTALLATION_ID
python -m uaw verify uaw-install:INSTALLATION_ID
python -m uaw verify --all
python -m uaw uninstall uaw-install:INSTALLATION_ID
python -m uaw uninstall uaw-install:INSTALLATION_ID --confirm
python -m uaw history
python -m uaw orphans
python -m uaw recover
```

Installation IDs are printed in the successful install result (`installation_ids`). The uninstall command is a dry run by default. Its output includes tracked, healthy, modified, missing, untracked, eligible, and preserved counts. `--confirm` authorizes a newly rebuilt plan, not an earlier preview. Modified or uncertain files cause refusal or are preserved; they are not silently removed.

`verify --all` returns one verification object per tracked installation. `orphans` reports incomplete transactions, journals without pending database rows, and tracked installations with issues. `recover` attempts only journal-backed reconciliation; inspect its result and run `orphans` again. Neither command automatically deletes uncertain files.

## Storage

Windows default: `%LOCALAPPDATA%\UniversalAIWorkforce\installations.sqlite3`. Other systems: `$XDG_DATA_HOME/uaw/installations.sqlite3`, or `~/.local/share/uaw/installations.sqlite3`. Pending transaction journals are in a sibling `pending-transactions` directory.

## Operational notes

The inventory is local state, separate from registry availability. Multiple installs of one component can have distinct IDs and destinations. Files are not recreated during verification or uninstall. Uninstall removes eligible owned files, preserves unexpected and modified content, and leaves destination directories in place because directory-level ownership is not recorded. Keep the database and journal directory together when backing up or moving UAW state. Manual edits to either can make ownership unverifiable.

The installer remains subject to Phase 3.3 security gates and Phase 3.4 integrity checks. Phase 3.5 does not execute components, activate them, update them, or roll them back.
