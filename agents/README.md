# Accessibility agents collection

This archive contains the one agent listed by the Claude Code Templates Agents > accessibility filter on 2026-12-18. It preserves the complete source category under `agents/accessibility/`.

- `agents/accessibility/accessibility-tester.md`
- `LICENSE-claude-code-templates`: source repository root license, copied unchanged
- `README.md`: this overview

Source: https://github.com/davila7/claude-code-templates/tree/f03154597224a79e3f1cc19b83858800702f60d2/cli-tool/components/agents/accessibility
Source commit: f03154597224a79e3f1cc19b83858800702f60d2

## Agent analysis

`accessibility-tester` is an assessment and reporting agent for web accessibility and WCAG 2.2. Its instructions combine automated scans (axe-core, Lighthouse and pa11y), scripted interaction testing when available, and manual checks such as keyboard navigation, focus, screen-reader behavior, zoom and contrast. It requests findings mapped to WCAG criteria with severity, affected elements, remediation and verification, plus a summary scorecard. Its metadata specifies `sonnet` and permits Read, Grep, Glob, Bash, WebFetch and WebSearch.

Limits: automated scans cannot establish full accessibility; manual assistive-technology testing and evidence remain important. The agent's legal and technical claims may age, and its output is not a legal compliance certification. Verify current applicable standards and deadlines independently. Its instructions may invoke command-line tools through `npx`; check dependencies, network access and permissions before use. The agent was not run or security-audited.

## License and verification

The category folder has no separate agent-specific license file. The repository-level MIT license is included as `LICENSE-claude-code-templates`. The repository notes that imported components retain their original licenses and attribution; the agent itself does not declare its own license in the file. Confirm applicable terms before redistribution.

The agent filename was compared to the live accessibility filter. Every file under the source category (one Markdown file) and the included root license were checked byte-for-byte using SHA-256 against the pinned source archive. This ZIP is a source snapshot, not a Git clone; Git history is not included.