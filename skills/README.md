# SAP skills collection

Four skills in the SAP category of https://www.aitmpl.com/skills/, organized under `skills/sap/`. These are an exact source snapshot, not a Git working clone.

Source: https://github.com/dozimple-labs/sap-skills/tree/600a8fd6782ed6a27188d1dbcbe1189b73c6c522
Source commit: `600a8fd6782ed6a27188d1dbcbe1189b73c6c522`
Author: DoZimple. License: Apache-2.0. Source retrieved 2026-12-17.

## Contents and analysis

- `abap-750-compatible`: ABAP syntax and alternatives for SAP NetWeaver 7.50; includes `references/replacements.md`. Not intended for ABAP Cloud or S/4HANA readiness remediation.
- `s4hana-atc-remediation`: guidance for resolving S/4HANA readiness ATC findings; includes `references/patterns.md`. Confirm SAP Notes, object details and remediation against the actual system before changes.
- `sap-spec-driven-development`: requirements, design, tasks, traceability and transport planning for SAP ABAP work. Not intended for small known-cause fixes or readiness remediation.
- `sap-transport-risk-checklist`: pre-import assessment of dependencies, sequencing, locks, activation and return codes. It advises on transport risk; Basis remains responsible for imports.

These are knowledge instructions, not SAP integrations. Assessments depend on actual system evidence and human review; do not treat generated advice as a verified system state.

## Verification and caveats

The four folders cover the catalog's four SAP-category entries. All six upstream skill files, including both reference files, were compared byte-for-byte by SHA-256 to the pinned repository archive. Each skill also contains a byte-identical copy of the upstream root Apache-2.0 LICENSE, matching the catalog's per-skill distribution. `UPSTREAM-README.md` and the root LICENSE are unchanged upstream copies. `SHA256SUMS.txt` records checksums of the 10 skill files.

The catalog's NVIDIA SkillSpector scan dated 2026-11-29 reported one observation for ATC remediation: incomplete analysis of the linked `references/patterns.md`. Its scan was partial; the observation is not a confirmed vulnerability. The other three showed zero observations, with partial analysis also noted for spec-driven development. Review source files before use; automated scans are not guarantees.

The catalog's compatibility check, also dated 2026-11-29, says three skills have descriptions truncated in Codex's skill list and are not loaded by Copilot CLI; these are ATC remediation, spec-driven development, and transport risk. It is a documented-rules check, not a live agent test. Original skill text is preserved unchanged.
