# UAW installation planning guide

Phase 3.2 creates non-authorizing plans. It does not install, copy, execute, activate, or configure components.

## Commands

```powershell
python -m uaw plan COMPONENT_ID
python -m uaw plan COMPONENT_ID --tree
python -m uaw plan COMPONENT_ID --json
python -m uaw plan COMPONENT_ID --explain
python -m uaw plan COMPONENT_ID --platform windows
python -m uaw plan COMPONENT_ID --include-optional
python -m uaw plan COMPONENT_ID --destination "$env:USERPROFILE\.uaw\components"
python -m uaw plan logical/component --category agents --version ">=1.2,<2" --source-preference https://example.invalid/repo
python -m uaw plan logical/component --select uaw:agents:physical-copy:0123456789ab
```

Use `--root PATH` before the command for another repository. `--platform` accepts `windows`, `linux`, or `macos`. `--category` accepts component type or category. `--version` is a constraint, not an assigned version. `--select` resolves an ambiguous logical/name selector to one physical ID. `--scope` accepts `user`, `project`, `workspace`, or `runtime`.

The Phase 3.1 entry point remains available:

```powershell
python -m uaw install COMPONENT_ID --dry-run
```

## Version constraints

Supported common PEP 440 forms include `==1.2.3`, `!=1.2.*`, `>=1.2,<2`, `~=1.4`, and `~=1.4.0`. Existing `^1.2.0` and `~1.2.0` forms remain supported. A component's version field can be unknown or invalid; no version is inferred. If a requested constraint cannot be proven against an unknown version, the plan reports the uncertainty and withholds inert-install eligibility.

## Plan outcomes

- **approved**: inert-file policy and known checks pass. This is still a proposal, not install permission.
- **conditional**: no hard blocker is known, but platform, static compatibility, optional dependency, or version evidence is incomplete.
- **blocked**: unresolved required dependencies, ambiguity, conflicts, integrity failure, incompatible declared platform, unsafe destination, or security policy prevents planning eligibility.

The manifest reports `eligibility.discoverable`, `eligibility.inert_installation`, and `eligibility.execution` separately. In this registry, `UNVERIFIED` is the current security state for every component. Static analysis, integrity success, or missing findings never promotes trust.

## Destinations and operations

Destination scopes propose locations under the user, project, workspace, or runtime root. A supplied `--destination` replaces the selected root's base path. The planner only normalizes/checks paths and reports existing targets/collisions. `operations` describe proposed inert file sets and always mark `performed: false`. The manifest carries `dry_run: true` and `authorization: false`.

## Synthetic dependency tests

The current registry has zero declared dependency edges. The multi-level graph, version constraints, missing/optional/platform edges, ambiguity, and cycles in automated tests come from temporary fixtures; they are not represented as real registry data.
