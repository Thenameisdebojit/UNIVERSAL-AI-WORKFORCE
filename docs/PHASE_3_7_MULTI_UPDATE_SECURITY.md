# Coordinated update security notes

The coordinator never directly copies or removes component files. It delegates each update to `UpdateEngine`, which rebuilds its plan, assesses security and compatibility, verifies source integrity and current ownership, creates a verified backup, stages files, and promotes only the planned file set. If a later child fails, `RollbackEngine` restores only from a verified backup.

The global journal is evidence and ordering metadata. It does not authorize a stale plan; confirmed execution builds a fresh plan. Per-installation confirmations are grouped under one explicit `--confirm` request. Multi-update is best-effort reversible, not atomic. Any uncertain child lifecycle blocks an automatic success claim and preserves the recovery state.
