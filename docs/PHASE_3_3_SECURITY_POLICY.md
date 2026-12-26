# Phase 3.3 Security Policy

## Decision states

- **PASS**: the available static checks completed without material findings, and provenance and licence evidence passed the implemented checks. This is an assessment result, not a safety guarantee or trust promotion.
- **REVIEW_REQUIRED**: evidence is incomplete, unauthenticated, ambiguous, unrecognized, or contains findings that need human context.
- **UNKNOWN**: the scan could not complete sufficiently to support a result.
- **BLOCKED**: integrity failed, a high-confidence credential or dangerous-content composition was detected, the registry already marks the component blocked, or direct licence evidence conflicts.

The registry trust state is read and returned as `legacy_registry_trust_state`; it is never changed. `trust_state` describes the assessment (`STATICALLY_ASSESSED`, `REVIEW_REQUIRED`, `REJECTED`, or the already trusted state when all checks pass). A static result never automatically promotes an unverified registry record.

When an OS or AI-platform target is requested, unknown or partial compatibility is surfaced as a review reason and remains separately available in `compatibility_state`. It does not turn the security assessment into a claim of platform incompatibility.

## Action gates

| Action | Gate |
| --- | --- |
| Discovery | Follows Phase 2.1 discovery policy and is denied for a blocked assessment. |
| Inert file installation | Requires the Phase 2.1 inert-installation policy, valid integrity, a complete static scan, and no blocking evidence. Explicitly blocked compatibility also denies the proposal. |
| Execution / activation | Always denied in Phase 3.3. |

An eligible inert-file installation is only a proposal. It is not performed by these commands. Unknown licence status and unresolved evidence continue to follow Phase 2.1 policy and are surfaced in the assessment.

## Finding handling

Findings use `INFO`, `LOW`, `MEDIUM`, `HIGH`, or `CRITICAL` severity and include a stable rule code, file path, line number where available, redaction marker, and explanation. Secret values, private-key bodies, and encoded payloads are never included. Placeholder-like examples can be identified as informational evidence. Documentation context can lower the severity of a dangerous-looking example, but the original signal remains visible.

The scanner uses static patterns for credential/token exposure, shell and subprocess behavior, download-and-execute chains, destructive filesystem operations, privilege/persistence indicators, prompt manipulation or exfiltration language, and encoded payload/decode/execute combinations. A single generic signal is not automatically proof of malicious intent. A small set of high-confidence cases is marked `confirmed_malicious` and blocks eligibility.

## Evidence and limitations

Integrity is checked with the existing registry integrity engine. Provenance assessment is local-only; there are no network lookups. Direct licence evidence is considered, while ancestor licence candidates are not inherited. AI-platform and operating-system compatibility are separate assessments and are based on explicit metadata or static structural evidence. Runtime requirements are reported when declared or detected by the existing compatibility logic; they are not validated by starting a runtime.

Static scanning can miss behavior, produce false positives, and cannot establish that a component is safe. Missing or unreadable files make the scan incomplete. This policy does not activate, install, or execute component content.

