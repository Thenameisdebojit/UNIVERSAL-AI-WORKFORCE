# Security and trust policy

Trust states are `UNVERIFIED`, `STATIC_REVIEWED`, `MANUALLY_REVIEWED`, `TRUSTED`, and `BLOCKED`. New records begin `UNVERIFIED`; an empty findings list means no analysis was recorded, not that a component is safe. Its risk level is `unknown`. Static analysis completion may move a record to `STATIC_REVIEWED`, never directly to `TRUSTED`. Manual review requires evidence and reviewer identity. Trust requires a manual review, known provenance and licence status, evidence, and an assessed risk level. Unknown or critical risk cannot be trusted. Any integrity change revokes review state. `BLOCKED` can only return to `UNVERIFIED` for a new review cycle.

Risk rules are transparent keyword matches covering credential/private-key access, privilege escalation, dynamic execution, shell/subprocess, destructive file operations, network/download, environment access, file writes, and untrusted dependencies. This static classification can miss malicious behavior and is not proof of safety.

Prepared action policy:

- Inspection: read-only and allowed for every state.
- Discovery: allowed except for blocked records.
- Inert file installation: requires non-blocked state, verified integrity, and known licence status.
- Configuration modification: requires manual review or trust, verified integrity, known provenance and licence, and an assessed risk level.
- Executable activation: requires `TRUSTED`, verified integrity, and an assessed risk no higher than medium.

Phase 2.1 implements policy decisions only. It has no installer, activation path, or component execution mechanism.
