# Phase 3.2 implementation assessment

## Existing functionality

Phase 3.1's `plan` is a one-record dry-run helper. It resolves a name, logical ID, or physical ID by scanning the full list and returns ambiguity without candidate reasons. It calls Phase 2.1 `resolve_dependencies` for a root, checks integrity only for the requested component, reads one compatibility key, invokes the existing security gate, and builds a simple destination string. There is no plan command, graph manifest, target OS model, destination strategy, or explanation formatter. `registry.dependency_resolver` already handles required/optional edge labels, platform scopes, semver constraints, duplicate references, explicit conflicts, ambiguous logical IDs, and cycles, but its version parser accepts only three-part semver and a dependency logical ID with multiple physical copies remains ambiguous.

Canonical registry records expose physical `id`, `logical_id`, `type`, `name`, `category`, nullable `version`, `physical.path` / files, `dependencies`, per-platform compatibility evidence, provenance, licence, integrity manifest, security state, and `original_metadata`. No separate tags, platform contract, source preference, installation scope, or dependency selection field is guaranteed. The real registry currently has no dependency edges, and Python `packaging` is not an available project dependency.

## Missing functionality

- Indexed selector resolution and ranked candidate explanations, including explicit candidate choice.
- Version parsing/status and constraint selection for PEP 440-like and existing semver/caret/tilde forms without inventing versions.
- Multi-level graph traversal with optional inclusion, dependency deduplication, constraints across parents, cycle/conflict reports, and selected physical IDs.
- Target OS requirements and honest linkage to existing AI-platform compatibility evidence.
- Safe configurable destination strategies and collision checks.
- Deterministic manifest, human explanation, and `uaw plan` CLI integration.
- Synthetic multi-record fixtures for all graph/resolution behaviors.

## Architectural decisions

1. Add focused modules under `uaw/installer`: `component_resolver`, `versions`, `dependency_graph`, `destinations`, and `manifest`; retain `planner.plan` as the compatibility facade for Phase 3.1 `install --dry-run` and delegate to the richer engine.
2. Build one in-memory index per planning request. Exact physical IDs win. Other candidates are filtered by declared constraints and ranked deterministically by explicit source preference, platform evidence, provenance, verified integrity, security state, then stable ID. A tie at the best evidence tier remains ambiguous; no physical copy is chosen by iteration order. `--select` resolves a reported tie explicitly.
3. Version statuses are `known`, `unknown`, `invalid`, `incompatible`, or `multiple_valid`. Implement standard-library parsing for common PEP 440 release/pre/post/dev/local forms, wildcards and comparison/compatible-release ranges; retain Phase 2.1 semver/caret/tilde support. Unknown versions remain unknown and cannot satisfy a constrained edge by assumption.
4. Walk dependencies iteratively using indexes; report each edge and selected candidate. Optional edges are omitted unless requested. Platform-specific edges are filtered against normalized Windows/Linux/macOS targets. Missing, ambiguous, incompatible, cycle, explicit conflict, and destination collision findings carry stable IDs, severity and explanation.
5. OS compatibility uses only explicit platform metadata when present; absent metadata is `UNKNOWN`. Existing static compatibility records (Claude Code/Codex/Gemini/OpenCode/Cursor) remain separate evidence and are never treated as Windows/Linux/macOS proof.
6. Propose paths only. Destinations are normalized and checked for traversal/collisions without creating directories. Existing action policy supplies discovery, inert-file and execution gates; no trust transition or mutation is added.
7. The manifest excludes wall-clock time and derives its plan ID from canonical plan content, making repeated identical inputs deterministic. A plan is a proposal, never an authorization.

## Backward compatibility

Keep `python -m uaw install ID --dry-run` and its existing result fields. Add `plan` without changing Phase 2.1 records, IDs, schemas, snapshots, or resolver interfaces. Existing CLI commands remain available. All dependency-rich behavior is validated with temporary synthetic records; the real zero-edge registry is reported as such.
