# Phase 3.2 installation planning architecture

## Flow

`uaw.cli.main` parses the new `plan` command and calls `uaw.installer.planner.create_plan`. A `ComponentResolver` builds ID, logical-ID, and name indexes once for the request. It reports physical candidates with version, platform-declaration, provenance, integrity, and security evidence. Exact physical IDs win. Remaining candidates are ranked by explicit source preference, known constraint satisfaction, declared platform fit, provenance, integrity, then trust state. If the best evidence rank ties, the request remains ambiguous until `--select PHYSICAL_ID` is supplied.

`dependency_graph.build_dependency_graph` uses the same resolver and an iterative queue. It selects required edges, includes optional edges only with `--include-optional`, excludes development dependencies from runtime scope, filters declared platform edges, and de-duplicates repeated selections. Its deterministic graph output contains selected physical IDs and edge reasons. Cycles and explicit registry conflicts become structured findings.

`versions` handles common PEP 440 release, epoch, prerelease, post, dev and local forms, exact/comparison/compatible-release/wildcard specifiers, ranges, and the existing caret/tilde syntax. It uses only the standard library. Unknown and invalid versions are kept distinct; unknown versions do not satisfy a constraint by assumption.

`destinations` proposes user, project, workspace, or runtime paths. It rejects traversal and invalid Windows path characters, resolves candidate paths without creating them, and reports existing targets and collisions. `planner` verifies each selected component with the Phase 2.1 integrity engine and calls the existing security action policy. `manifest` builds a deterministic content-derived plan ID and an explanation.

## Resolution and graph behavior

Selectors can be exact physical ID, logical ID, or exact component name, with optional category, version constraint, platform, source preference, and explicit physical selection. A logical ID can have several physical copies. Candidate arrays remain in the manifest, including rejected evidence; selection never depends on input list order.

Dependency metadata remains the source of graph edges. No dependency edges are added to the real registry. Missing required dependencies, unresolved ambiguity, incompatible/invalid versions, duplicate declarations, cycles, explicit conflicts, integrity failures, platform exclusions, and destination issues are explained in the plan. Optional missing dependencies are warnings. Constraints on an unknown version stay unproven and disable inert-installation eligibility.

## Compatibility and security

Windows/Linux/macOS support comes only from explicit record metadata (`platforms`, `platform`, or `os`). Missing declarations are `UNKNOWN`. Existing compatibility records describe AI platforms such as Codex, Cursor, Claude Code, Gemini CLI, and OpenCode; they are included as separate static evidence with runtime requirements and reasons. They are not treated as OS support or runtime proof.

Each selected component gets independent discovery, inert-file, and executable decisions from the Phase 2.1 policy. Trust states are not changed. `approved` describes a proposal whose inert-file gates and known checks passed; the manifest always contains `authorization: false` and `dry_run: true`.

## Manifest and CLI

The JSON manifest records registry version, request, candidate resolution, selected components, versions, dependency graph, conflicts, platform evidence, per-component integrity/security, destinations, proposed inert-file operations, eligibility, blockers, warnings, and explanation. `plan_id` is the SHA-256 of canonical plan data and excludes wall-clock time.

See [UAW installation planning guide](UAW_INSTALLATION_PLANNING_GUIDE.md) for commands and field meanings. `install ID --dry-run` remains available and preserves Phase 3.1 result fields while delegating to the richer engine.

## Performance and limits

On the current Windows host, adapter load including snapshot hashes took 1.7469 s for 16,425 records. Index construction plus exact physical resolution took 0.0544 s; the real root graph (zero edges) took 0.0022 s; complete planning including selected component integrity took 0.0755 s. These timings are a local measurement, not a guarantee.

The standard-library version parser implements the documented common PEP 440 subset, not every normalization edge case of `packaging`. Record platform metadata is not standardized by the Phase 2.1 schema, so absent or unfamiliar declarations remain unknown. The real registry has zero dependency edges and mostly unknown platform/version/security evidence. Synthetic fixtures cover non-empty graphs.
