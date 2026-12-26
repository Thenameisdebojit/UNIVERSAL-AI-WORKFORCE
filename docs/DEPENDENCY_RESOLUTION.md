# Dependency resolution

The resolver analyzes metadata only. It never downloads, installs, imports, or executes dependencies. It accepts physical IDs and logical IDs; a logical ID with multiple physical copies is reported as ambiguous and is not expanded to every copy.

Dependency objects support `target`, `type` (`required`, `optional`, `development`, `platform`), `optional`, `platform`/`platforms`, `version_constraint` (or `constraint`/`version`), and `conflicts`. Optional missing references are reported separately. Platform-scoped dependencies are skipped when resolving for another platform. Reports include missing/optional-missing, ambiguous, invalid, duplicate, incompatible-version, conflict, and cycle results, plus a sorted graph.

Supported constraints: exact `1.2.3`, `=1.2.3`, `==1.2.3`, `<`, `<=`, `>`, `>=`, caret `^1.2.3`, tilde `~1.2.3`, and comma-separated conjunctions. Versions require three numeric core fields. Prerelease/build suffixes are accepted but ordering uses the numeric core only. There is no registry-wide package selection or installation. The verified Phase 1 inventory has zero declared dependency edges; synthetic fixtures cover resolver behavior.
