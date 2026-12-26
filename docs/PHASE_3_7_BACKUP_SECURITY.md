# Backup security

Backups preserve the installation manifest and per-file size and SHA-256 data. Creation verifies source ownership and hashes, uses exclusive destinations, and independently verifies copied bytes. Backups are retained; no automatic cleanup policy exists.

Plain backups are the default. To opt into authenticated encryption, install `pip install '.[backup-crypto]'`, set `UAW_ENCRYPT_BACKUPS=true`, and provide `UAW_BACKUP_PASSPHRASE` through the process environment. AES-256-GCM encrypts each file with a unique nonce; scrypt derives the key from a random salt. The passphrase is never written to config, the database, or logs. Keep a secure external copy of it: UAW cannot recover encrypted backups without it.

Use `uaw backup-info BACKUP_ID` to verify a backup. Verification fails if the passphrase is absent/wrong, ciphertext is altered, or plaintext size/hash differs. Legacy plaintext backups remain verifiable.
