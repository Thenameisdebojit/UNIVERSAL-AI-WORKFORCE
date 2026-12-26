# Phase 3.7 security review

## Controls

- Configuration values are schema-validated, unknown keys are reported, and secret-like keys are rejected. Backup passphrases are environment-only and redacted from logging.
- Backup encryption is opt-in; AES-GCM authenticates ciphertext and the backup identity/path/hash metadata. The passphrase is not stored. Loss of the passphrase makes encrypted backups unrecoverable.
- Backup creation uses exclusive file creation and independent size/hash verification. Existing backups are not automatically removed.
- Coordinated updates use existing Phase 3.3 assessment, Phase 3.4 source integrity checks, and Phase 3.5 ownership verification through `UpdateEngine`.
- File/directory symlink and junction checks are centralized in `is_reparse_point`; Windows junctions are detected using native reparse-point attributes.
- Interrupted coordinated work is reconciled only from durable journal and child lifecycle evidence. Unknown or incomplete states remain flagged for recovery.
- Logs avoid dumping component contents or configuration secrets.

## Residual risks

Filesystem path validation and later file operations are separate calls, leaving a time-of-check/time-of-use window against a concurrently hostile process. The implementation does not use platform-specific directory handles to eliminate that race. Windows symlink creation may be unavailable to an unprivileged local test process; CI enables Git symlinks, while junction coverage uses native Windows directory junctions. Cryptographic behavior needs execution in CI with the optional extra installed before it can be treated as verified in this environment.

Coordinated updates are sequential transactions. Reverse rollback can itself fail; the global journal and backups are retained and the status remains `RECOVERY_REQUIRED`. No component content is executed or activated.
