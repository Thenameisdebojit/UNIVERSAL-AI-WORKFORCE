# UAW CLI reference

Run commands from the repository root with Python 3.10 or newer:

```powershell
python -m uaw --help
python -m uaw search python --limit 10
python -m uaw search "frontend developer" --category agents --offset 0 --limit 20 --json
python -m uaw info uaw:agents:sample:0123456789ab --json
python -m uaw list --category skills --limit 25
python -m uaw stats
python -m uaw verify --json
python -m uaw doctor
python -m uaw install uaw:agents:sample:0123456789ab --dry-run --platform cursor --json
```

Use `--root PATH` before the command to point at another repository containing `catalog/`.

| Command | Options | Result |
|---|---|---|
| `search [QUERY]` | `--category`, `--author`, `--source`, `--platform`, `--security-status`, `--offset`, `--limit`, `--json` | Ranked matches and page metadata |
| `info COMPONENT_ID` | `--json` | Full canonical record, preserving unknown fields and statuses |
| `list` | `--category`, `--offset`, `--limit`, `--json` | Canonical records by registry type |
| `stats` | `--json` | Actual-record category, provenance, licence, security, and compatibility counts |
| `verify` | `--json` | Registry schema/consistency and current snapshot hash check |
| `doctor` | `--json` | Python, OS, registry, permissions, SQLite, and available disk diagnostics |
| `install COMPONENT_ID --dry-run` | `--destination`, `--platform`, `--json` | Dependency, compatibility, integrity, security, and destination proposal; writes nothing |

Search and listing pages default to offset `0` and limit `20`. Limits must be positive. Component selectors accept physical ID, logical ID, or exact name; ambiguous names are reported. Commands return `0` for success, `1` for a missing/ambiguous component, and `2` for invalid arguments or registry/diagnostic failure. JSON results are pretty-printed; JSON errors go to stderr.

`install` requires `--dry-run`. No command installs, executes, or changes registry/component files.

## Lifecycle and operator commands

The `uaw` package entry point and `python -m uaw` support global `--version`, `--root`, `--quiet`, `--verbose`, `--debug`, `--no-color`, `--non-interactive`, and `--log-json` options. `config show|get|set|validate|reset`, `init`, and `completions powershell|bash|zsh` manage local CLI setup. `doctor --json` reports runtime and local state without changing it.

```powershell
python -m uaw updates --all --json
python -m uaw update-info INSTALLATION_ID
python -m uaw update-plan INSTALLATION_ID --tree --explain
python -m uaw update INSTALLATION_ID                 # dry-run
python -m uaw update INSTALLATION_ID --confirm       # execute after fresh checks
python -m uaw update-plan --all --json
python -m uaw update --all                           # coordinated dry-run
python -m uaw update --all --confirm                 # coordinated execution
python -m uaw backups INSTALLATION_ID
python -m uaw backup-info BACKUP_ID
python -m uaw rollback INSTALLATION_ID --confirm
python -m uaw update-history
python -m uaw update-status TRANSACTION_ID
python -m uaw update-recover
```

`update --all --confirm` is a sequence of individually journaled updates, not a cross-resource atomic transaction. If any child fails, UAW attempts reverse rollback and keeps backups and journals when recovery is incomplete. See [Phase 3.7 architecture](PHASE_3_7_ARCHITECTURE.md) and the [security review](PHASE_3_7_SECURITY_REVIEW.md).

## Orchestrator foundation

```powershell
python -m uaw orchestrator --help
python -m uaw orchestrator plan "Review this project" --json
python -m uaw orchestrator agents --offset 0 --limit 20 --json
python -m uaw orchestrator status WORKFLOW_ID --json
```

`plan` creates persisted workflow state and reports discovery count. The default plan is request-intake-only; it does not claim semantic decomposition, agent selection, or execution. `agents` returns paged normalized views from the canonical registry. `status` reads workflow state from the existing SQLite inventory. See [Phase 4.1 architecture](PHASE_4_1_ARCHITECTURE.md).
