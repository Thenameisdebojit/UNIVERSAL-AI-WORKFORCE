# Coordinated update architecture

`MultiUpdateCoordinator.plan` detects eligible update candidates for active tracked installations, asks the ordinary planner to assess each candidate, builds a union of dependency edges among selected targets, and returns deterministic dependency-first order. A cycle or blocked child plan blocks the full plan. The registry's actual dependency evidence remains authoritative; no edges are invented.

`update --all` is dry-run unless `--confirm` is present. Confirmation triggers a fresh global plan. The coordinator writes a global journal and schema-v3 database row, then runs normal updates in order. Each normal update creates and verifies its own backup and lifecycle transaction before promotion. Completed child backups are retained.

On failure, completed updates are rolled back in reverse order. Every child may commit separately; filesystem changes and SQLite updates cannot be made one atomic resource. `update-recover` reconciles pending child journals, then inspects linked lifecycle rows to reverse committed children. Missing journals, invalid backup references, or failed child rollback result in `RECOVERY_REQUIRED` and retained evidence.
