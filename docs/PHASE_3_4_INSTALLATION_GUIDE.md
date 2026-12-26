# Phase 3.4 Installation Guide

Installation is file-only. Components are never executed or activated.

## Preflight

Dry-run is the default and makes no destination directories:

    python -m uaw install COMPONENT_ID
    python -m uaw install COMPONENT_ID --scope project --platform cursor --json
    python -m uaw install COMPONENT_ID --scope workspace --dry-run

Scopes are user, project, workspace, and runtime, using the roots already defined by Phase 3.2. --platform may select claude_code, codex, gemini_cli, opencode, or cursor for compatibility assessment, or windows, linux, or macos for OS assessment. UAW does not invent platform-specific destination directories.

## Authorizing a write

--confirm authorizes file installation after the CLI prints component ID, destination, file count, and conflict policy to standard error:

    python -m uaw install COMPONENT_ID --scope project --confirm
    python -m uaw install COMPONENT_ID --platform cursor --scope user --confirm --json

The command returns a machine-readable transaction manifest with --json. Non-interactive use follows the same explicit --confirm requirement. The engine revalidates the registry, plan, integrity, security assessment, and destination immediately before writes.

## Conflict handling

    python -m uaw install COMPONENT_ID --conflict-policy fail_if_exists
    python -m uaw install COMPONENT_ID --conflict-policy skip_existing --confirm
    python -m uaw install COMPONENT_ID --conflict-policy replace_with_authorization --confirm

The default fails if the component destination exists. skip_existing skips that whole component without changing it. Replacement moves existing files to a transaction-specific .uaw-backups location and retains the backup after successful install. Review the dry-run destination and existing conflicts before choosing replacement.

## Returned transaction manifest

The manifest contains transaction ID, registry and component identity, source and destination roots, file hashes and sizes, security/licence/compatibility summaries, conflict policy, verification result, state history, and installer version. It is returned to the caller and not stored in the registry. A successful install means verified files were copied; it does not grant execution permission.

## Filesystem limitations

Staging is on the destination base's filesystem, which supports atomic directory rename on common local filesystems for each component. A multi-component install is promoted sequentially and uses rollback after a later failure; it is not globally atomic. Network filesystem behavior varies. The standard library cannot eliminate all same-user TOCTOU races on every platform, so avoid running installation while an untrusted process can modify the selected destination tree.

