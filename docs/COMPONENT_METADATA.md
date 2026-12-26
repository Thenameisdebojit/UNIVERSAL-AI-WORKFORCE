# Component metadata

Each canonical record contains a physical UAW `id`, Phase 1 `logical_id`, type, name, category, description, physical source paths, upstream identity, provenance, licence evidence, component version, dependencies, platform compatibility, security review state, complete SHA-256 tree integrity, discovery timestamp, and schema version.

`id` is unique per physical path. `logical_id` is preserved from the Phase 1 inventory and can repeat across copies. `physical.files` retains the Phase 1 file list. `integrity.files` is the recalculated list of every regular file in a directory component (or the primary file for a file-shaped component), with per-file SHA-256 and size. `integrity.sha256` remains as a compatibility field and equals the complete tree hash. No component files are modified.

Unknown optional values are JSON `null`; unavailable descriptions are empty strings. No source attribution or licence is inferred from directory ancestry. `original_metadata` preserves fields found by the Phase 1 scanner.

Types are skills, agents, commands, hooks, mcps, plugins, settings, mods, and loops. An empty verified type is still emitted as an empty category file. Schema version 1.1.1 uses the documented subset in [Schema validation](SCHEMA_VALIDATION.md); prior schemas are preserved under versioned `catalog/schemas/legacy-v*` directories.
