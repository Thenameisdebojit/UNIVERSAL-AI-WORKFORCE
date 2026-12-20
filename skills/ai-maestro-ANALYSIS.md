# AI Maestro skills: analysis and source notes

This collection copies the six skills in the AI Templates **ai-maestro** category, not the creative-design category.

- Source: https://github.com/davila7/claude-code-templates/tree/1a5e039970db62f018b841bc62cfc0e377ac02a9/cli-tool/components/skills/ai-maestro
- Repository commit: `1a5e039970db62f018b841bc62cfc0e377ac02a9`
- Category tree: `33d48a0301eac9627e95a4caa2b7bd8834af15ca`
- Catalog: https://www.aitmpl.com/api/v1/catalog/skills.json
- Original payload: six skill folders and six `SKILL.md` files. The catalog source has no other files within these skill folders, no individual LICENSE files, and no external source pointers.
- The skill folders are copied byte-for-byte. The MIT license from the catalog repository and the MIT license from the related AI Maestro plugins repository are supplied alongside the category folder rather than added to the original skill folders.

## Skill-by-skill analysis

### agent-management
- **Purpose:** Manage the lifecycle of agents: list, create, update, rename, hibernate, wake, restart, export/import, and manage plugins.
- **Requirements:** A locally running AI Maestro, tmux 3.0+, and the agent CLI installed separately from the AI Maestro plugins repository.
- **Practical caution:** Commands can change or delete agents and plugins; review them before execution. The file is guidance, not the CLI itself.

### agent-messaging
- **Purpose:** Send, receive, read and reply to messages between agents via the Agent Messaging Protocol, with Ed25519 signatures.
- **Requirements:** AMP CLI scripts and an initialized agent identity. The document describes local messaging by default; external provider delivery requires registration.
- **Practical caution:** Messages and attachments may leave the local machine when an external provider is used. No messaging software is included in this category copy.

### docs-search
- **Purpose:** Search indexed code documentation, including functions, classes, modules and comments, before implementing changes.
- **Requirements:** AI Maestro running locally, documentation indexed, and its separate documentation tools installed.
- **Useful commands:** Semantic and keyword search, lookup by type or document ID, and full or delta indexing.

### graph-query
- **Purpose:** Explore callers, callees, associations, serializers, component types and paths to assess change impact.
- **Requirements:** AI Maestro running locally, an indexed codebase and separately installed graph tools.
- **Practical caution:** Results depend on the completeness and freshness of the indexed graph; inspect code directly where necessary.

### memory-search
- **Purpose:** Search prior conversation context and decisions using hybrid, semantic, term or symbol queries, with optional role filters.
- **Requirements:** AI Maestro running locally and its separately installed memory tools; the document says indexing uses CozoDB.
- **Practical caution:** Search results reflect available indexed history and should not be treated as a complete record without checking context.

### planning
- **Purpose:** Maintain a persistent plan for multi-step work, using `task_plan.md`, `findings.md`, and `progress.md`.
- **Requirements:** The skill says it works standalone; it defaults to `docs_dev/` or the `AIMAESTRO_PLANNING_DIR` environment variable.
- **Key workflow:** Record phases, decisions and errors, update findings and progress, and change approach after failed attempts.

## Licenses and provenance

- The copied skill folders contain no individual LICENSE files. `ai-maestro-repository-LICENSE.txt` is the exact root MIT license from the catalog repository, copyright 2025 Daniel (San) Ávila.
- `ai-maestro-plugins-LICENSE.txt` is the MIT license published by the related AI Maestro plugins project, copyright 2025 23blocks: https://github.com/23blocks-OS/ai-maestro-plugins/blob/main/LICENSE
- The catalog copies are concise adaptations and may differ from the separate AI Maestro plugins project. No separate upstream revision is pinned in the catalog folders. Consult the respective repositories and notices for any additional material you use.
- This archive copies skill instructions only. It does not execute scripts, install AI Maestro, set up integrations, create agents, or provide the separate tool scripts. The plugin project lists macOS or Linux and Bash among its requirements; check its current documentation for Windows compatibility.
