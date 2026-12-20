# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.1.1] - 2026-12-15

### Added
- Plugin icon (`.claude-plugin/icon.png`) and a social preview image (`docs/social-preview.png`), shown at the top of the README.
- `network.hosts: []` in `plugin.json`: declares that the plugin contacts no network hosts (the hooks only read and write files in your project).

### Changed
- Version bumped to 0.1.1 in `plugin.json` and `package.json`.

## [0.1.0] - 2026-12-15

### Added
- SessionStart hook: injects a resume briefing (STATE.md, last log entries, recent decisions, staleness warnings) as `additionalContext` when `.nextshift/STATE.md` exists.
- PreCompact hook: appends an `[auto]` checkpoint line to LOG.md and passes instructions to the compaction summary.
- Stop hook: a throttled, one-shot reminder to checkpoint when STATE.md is stale in a long session (`NEXTSHIFT_STOP_REMIND_MINUTES`, default 45, `0` = off).
- SessionEnd hook: logs the end reason, flagged when STATE.md was not updated during the session.
- Skills: `/nextshift:init`, `/nextshift:checkpoint`, `/nextshift:status`, and the model-invoked `long-run-discipline` skill.
- Helper scripts `init.js`, `log.js`, `status.js`; templates for STATE, LOG, DECISIONS and the CLAUDE.md snippet.
- Single-plugin marketplace manifest and a `node:test` suite that runs every hook as a child process.
