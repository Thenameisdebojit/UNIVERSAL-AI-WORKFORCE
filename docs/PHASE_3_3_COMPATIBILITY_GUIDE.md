# Phase 3.3 Compatibility Guide

Compatibility evidence is reported independently for operating systems, AI platforms, and runtime requirements. A finding in one dimension does not imply a finding in another. Specify only the target you want assessed; no target-specific claim is made for omitted targets.

## Operating systems

Supported targets are `windows`, `linux`, and `macos`. Evidence comes from explicit component metadata, an explicit `os` list in `package.json`, or an explicit platform-support declaration in supported documentation/configuration files. No declaration produces `UNKNOWN`. An explicit declaration that excludes the requested target produces `BLOCKED`. A declaration is static evidence, not proof that the component runs correctly on that OS.

## AI platforms

The checker reports evidence for Claude Code, OpenAI Codex, Gemini CLI, OpenCode, and Cursor. It reuses UAW's existing compatibility checker and registry evidence. Results distinguish verified structure, partial support, unverified structure, and incompatibility. Static structure does not validate behavior inside a live AI platform.

Aliases accepted by the CLI checker include `claude`/`claude_code`, `codex`/`openai_codex`, `gemini`/`gemini_cli`, `opencode`, and `cursor`.

## Runtime requirements

Declared runtime requirements are reported from component metadata. Requirements detected by existing static compatibility logic may also be included. Phase 3.3 does not install a runtime, resolve it from the network, or launch component code to validate it.

## Examples

```powershell
uaw compatibility check uaw:agents:example:abc123 --os windows --json
uaw compatibility check uaw:agents:example:abc123 --platform cursor --json
uaw compatibility check uaw:agents:example:abc123 --os linux --platform codex
```

Use `--json` for machine-readable results. The command writes its result to standard output and does not alter registry or component data.

