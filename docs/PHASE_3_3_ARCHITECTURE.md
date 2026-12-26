# Phase 3.3 Architecture: Security and Compatibility Gates

## Scope

Phase 3.3 adds read-only security, provenance, licence, compatibility, and policy assessments to UAW. It consumes registry records and the component files named by those records. It does not execute component content, change registry trust, rewrite component files, or install a component. The output is evidence for discovery and future installation decisions.

## Assessment flow

`uaw.security.assessment.assess_component` coordinates these independent evidence sources:

1. `SecurityScanner` verifies the registered integrity manifest using `registry.integrity`, then performs bounded static text checks on listed files.
2. Detectors check credentials, dangerous behavior, prompt or content manipulation, and obfuscation indicators. Findings include path, line, rule, severity, and a short explanation. Secret values and encoded payloads are omitted.
3. Provenance assessment reports only local registry evidence. It makes no network requests and sanitizes credentials and query parameters in source URLs.
4. Licence assessment checks direct declarations and files. Ancestor candidates are displayed as evidence only and are never inherited. Conflicts block the policy result.
5. `uaw.installer.compatibility_checker` combines existing registry AI-platform evidence with static file structure and separately assesses explicit OS evidence and declared runtime requirements.
6. `policy_engine.evaluate` applies the Phase 2.1 action policy and Phase 3.3 evidence. The result exposes discoverability, inert-file installation eligibility, and execution eligibility separately. Execution is always disabled.

The assessment is a pure read of registry and component data. It does not update trust records or persist reports. `security report` renders JSON or Markdown to standard output.

## Main result shape

The JSON assessment contains `security`, `integrity`, `findings`, `scan`, `provenance`, `licence`, and `compatibility` objects. `security.eligibility` is the canonical action map. The legacy `security.decisions` aliases are included for planner compatibility. `execution_eligibility` is always `false` at both the security and assessment levels.

Compatibility has separate `operating_system`, `ai_platforms`, and `runtime_requirements` fields. An omitted target does not make a claim about that target. Unsupported or absent evidence is reported as unknown or review-required rather than assumed compatible.

## Static scan boundaries

The scanner reads only paths listed by the registry record. It rejects path traversal and symlink or junction escapes, enforces integrity verification, uses bounded text decoding, and reports incomplete reads. Non-text assets are not decoded or executed. Native executable payloads are reported as evidence. The scanner does not import, load, invoke, or decode a component payload.

Detection is heuristic. A finding is not proof of malicious intent, and a clean scan is not proof of safety. High-confidence credential or dangerous-content compositions and integrity failures can block eligibility. Context-sensitive informational findings remain visible without automatically blocking a component.

## CLI surface

The read-only commands are:

```text
uaw security check COMPONENT_ID [--json]
uaw security scan [COMPONENT_ID | --category CATEGORY] [--limit N] [--json]
uaw security report COMPONENT_ID [--json]
uaw compatibility check COMPONENT_ID [--platform AI_PLATFORM] [--os OS] [--json]
uaw policy explain COMPONENT_ID [--json]
```

JSON is written to standard output. The category scan emits progress to standard error. The commands do not write report files.

