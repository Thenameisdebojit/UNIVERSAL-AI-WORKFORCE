# Phase 3.3 implementation assessment

## Existing capabilities

- `registry.security_policy` already defines the five persistent trust states, explicit transitions, risk metadata, and action gates. `uaw/installer/security_gate.assess` adapts those gates for planner records.
- `registry.integrity` provides SHA-256 tree manifests, path/symlink protection, and verification. `registry.compatibility` validates static Claude Code, Codex, Gemini CLI, OpenCode, and Cursor structures without runtime claims.
- Component records expose physical file paths, nullable version, compatibility evidence, integrity manifest, provenance, licence declaration/direct/ancestor candidates, security state, and `original_metadata`. OS/runtime metadata is not schema-required and must remain unknown when absent.
- `auditor.security_analyzer` contains a small static pattern scanner, but it does not provide credential redaction metadata, prompt-injection or obfuscation findings, safe per-file diagnostics, caching, or a policy result. `auditor.license_analyzer` identifies direct and ancestor licence file names; ancestor candidates are explicitly not inherited.
- Phase 3.2 has no `uaw/installer/compatibility_checker.py` despite the earlier prompt naming it. No Phase 3.3 security report, policy engine, or nested CLI commands exist.

## Gaps

Credential patterns need placeholder handling and redacted findings; dangerous execution needs contextual severities; prompt-injection and obfuscation indicators are absent. There is no safe component-file scanner that uses registry paths and integrity checks. Provenance/licence evidence is not brought together in an explainable report. Compatibility is not exposed as independent OS and AI-platform dimensions. Policy has no unified result for discoverability/inert installation/execution eligibility. CLI/reporting needs nested read-only commands and tests.

## Implementation plan and decisions

1. Add `uaw/security` detectors and a bounded scanner that reads only manifest-listed text files, rejects path escape and links, records path/line/severity/confidence, omits secret values, and returns explicit incomplete/skipped diagnostics. Reuse `registry.integrity`; never execute or import component content. Cache detector results by content digest within a scanner instance.
2. Add provenance and licence assessors over fields actually present. Do not contact remote repositories, infer authenticity from a URL, or inherit ancestor licence candidates.
3. Add `uaw/installer/compatibility_checker.py` as a facade over Phase 2.1 static compatibility and explicit metadata declarations. Keep Windows/Linux/macOS independent from Claude/Codex/Gemini/OpenCode/Cursor. Missing declarations map to unknown.
4. Add a centralized policy result around the existing action policy. Integrity failure and high-confidence confirmed exposure/dangerous composition block. Unknown provenance/licence or compatibility requires review. Execution eligibility is hard-coded false in Phase 3.3. No trust transition is invoked.
5. Integrate per-selected-component security and compatibility into Phase 3.2 plans without changing their destination/graph algorithms or legacy CLI fields.
6. Add read-only nested CLI commands. Reports are emitted to stdout (JSON or Markdown); the CLI will not create report files because Phase 3.3 CLI commands are required to remain read-only.
7. Add synthetic fixtures for detector, policy, compatibility and boundary behavior; run the entire regression suite and measure selected-component scanning.

## Backward compatibility and boundaries

Keep Phase 2.1 records, schemas, snapshots, IDs, trust states, and Phase 3.2 planner APIs unchanged. Preserve existing top-level commands and add nested `security`, `compatibility`, and `policy` commands. All assessments are static; a clean scan is not proof of safety, trust, or execution permission. Only UAW source, tests, and documentation will be changed.
