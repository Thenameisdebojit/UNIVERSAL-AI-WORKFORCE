# Phase 3.7 migration guide

## Install and invoke

Python 3.10 or newer is required. Install from the repository with `python -m pip install -e .`; this provides the `uaw` command. `python -m uaw` remains supported. No mandatory dependency was added. Optional AES-GCM backup support is installed with `python -m pip install -e '.[backup-crypto]'`.

## Configuration

The JSON configuration is created with `python -m uaw init` and managed by `uaw config show|get|set|validate|reset`. Precedence is defaults, configuration file, `UAW_*` environment, then explicit CLI flags. `UAW_CONFIG_DIR` can select the configuration directory. Unknown keys are reported and must be removed or migrated explicitly; configuration schema version is currently 1.

## Inventory

Opening a Phase 3.5 database applies additive SQLite migrations to schema version 3. Existing installations and lifecycle records are preserved. Version 3 adds the `coordinated_transactions` table. The application rejects databases newer than its supported schema.

## New commands

`uaw completions powershell|bash|zsh` prints shell completion setup. `uaw update-plan --all` previews coordinated updates. `uaw update --all` is preview-only; `uaw update --all --confirm` authorizes execution. `uaw update-status TRANSACTION_ID` inspects a global journal, and `uaw update-recover` reconciles interrupted child and coordinated transactions.
