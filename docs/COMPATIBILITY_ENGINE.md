# Compatibility engine

The engine evaluates Claude Code, OpenAI Codex, Gemini CLI, OpenCode, and Cursor evidence. Results are `VERIFIED`, `PARTIALLY_SUPPORTED`, `UNVERIFIED`, or `INCOMPATIBLE`, with platform, evidence, missing requirements, unsupported features, detected runtime requirements, and a reason.

Recognized structures are checked for content: Claude plugin manifests and skill frontmatter, Codex `AGENTS.md`/`.codex` files, Gemini extension manifests, OpenCode JSON/component files, and Cursor `.mdc`/`.cursorrules`. Malformed identified configuration is incompatible. Missing content cannot be upgraded from a marker alone. Static structure yields at most `PARTIALLY_SUPPORTED`; the engine has no runtime execution evidence, so it does not claim `VERIFIED`. Runtime and dependency availability remain unknown unless explicitly supplied.
