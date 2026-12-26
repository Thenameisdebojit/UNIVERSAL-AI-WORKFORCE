# Compatibility guide

Compatibility is tracked for Claude Code, OpenAI Codex, Gemini CLI, OpenCode, and Cursor. Schema 1.1 uses `VERIFIED`, `PARTIALLY_SUPPORTED`, `UNVERIFIED`, and `INCOMPATIBLE`.

The engine checks platform-specific file structure and configuration content. Marker presence without readable evidence remains `UNVERIFIED`; malformed identified configuration is `INCOMPATIBLE`. Static structure produces at most `PARTIALLY_SUPPORTED`. Runtime version, dependency availability, installation target, and feature behavior are reported as unknown or missing unless explicitly established. Markdown format alone is not compatibility evidence.
