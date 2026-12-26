# Phase 3.1 architecture

## Read path

`uaw.cli.main` parses commands and delegates to `uaw.registry.adapter.RegistryAdapter`. The adapter uses `registry.loader.load_registry`, `registry.validator.validate_catalog_files`, and Phase 2.1 snapshot hashes. Normal discovery commands check the live snapshot, record counts, duplicate IDs, and category consistency. `verify` and `doctor` additionally run the complete schema and index validator. Registry records are loaded as data only. Failed checks produce diagnostics and stop the command; no repair path exists.

`uaw.registry.discovery` calls the ranked Phase 2.1 `registry.search.search` API and calculates distributions from canonical records. The Phase 3.1 `uaw.installer.planner` resolved dependencies with `registry.dependency_resolver`, checked a selected record's file manifest with `registry.integrity`, and called `uaw.installer.security_gate`. Phase 3.2 extends it with indexed candidate resolution, a complete graph, destination proposals, and deterministic manifests. The gate delegates trust decisions to `registry.security_policy.action_policy`. `uaw.runtime.environment` performs read-only host checks. `uaw.output.formatter` supports JSON and terminal output.

## Command boundaries

All commands are read-only. `install --dry-run` and `plan` only return proposed destinations and eligibility assessments; the package contains no copy, move, delete, activation, import, or subprocess code. Actual install is rejected. Registry verification validates manifest/schema/count/category/ID/index consistency and generated-file hashes against the current versioned snapshot. Component source files selected into a plan are checked through their registry integrity manifests.

## Security decisions

Existing states are displayed without promotion. `BLOCKED` components are excluded by the existing discovery policy. Inert-file eligibility follows the Phase 2.1 policy (non-blocked state, verified integrity, known licence); executable eligibility follows the stricter trusted-state and assessed-risk policy. Unknown or unverified provenance, licence, compatibility, or integrity remains visible. Static compatibility evidence is not runtime proof.

## Phase 3.2 integration points

Future installation code can consume the planner result, dependency graph, security assessment, component manifest, and destination proposal. It must add an explicit mutation boundary and recheck integrity and policy before any write. See the Phase 3.2 architecture and planning guide for the implemented read-only planning extension.

## Known limits

- `python -m uaw` is the supported entry point; no global launcher is installed.
- Registry-wide verification checks catalog artifacts and snapshot hashes. It does not hash all 16,425 physical source trees on every query. A selected component is checked during planning.
- Existing registry dependency edges are empty; missing, conflict, ambiguity, and version behavior is tested through synthetic fixtures.
- Platform compatibility is the existing static registry evidence and is usually unverified.
- Host write-permission probes use standard-library access checks and are advisory on Windows ACLs.
