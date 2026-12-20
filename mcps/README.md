# MCP catalog snapshot

This package contains all **197 MCP configuration files** in the 16 category folders shown by [aitmpl.com](https://www.aitmpl.com/mcps/). Folder layout: `mcps/<category>/<entry>.json`.

- `ANALYSIS.md`: category counts and per-entry descriptions, connection types, declared environment names, and package-license status.
- `INDEX.json`: machine-readable per-entry inventory.
- `CATALOG-API.json`: official catalog API response saved on 2026-12-17T21:21:52.929Z; generated at 2026-12-17T04:31:10Z.
- `THIRD-PARTY-LICENSE-METADATA.json`: license declarations and source links reported by npm/PyPI for identifiable pinned packages. These declarations are not copies of their license files and do not establish the license of remote services.
- `LICENSE`: original upstream catalog repository license. It does not automatically license the third-party MCP server implementations, services, or dependencies.
- `SHA256SUMS.txt`: checksums of files in this package (excluding itself).

## Source and verification

Upstream repository: https://github.com/davila7/claude-code-templates

Source path: `cli-tool/components/mcps/` at commit [f03154597224a79e3f1cc19b83858800702f60d2](https://github.com/davila7/claude-code-templates/commit/f03154597224a79e3f1cc19b83858800702f60d2). This is a filtered source snapshot, not a Git clone with history.

The 197 paths match the official catalog API and all 197 configuration file contents matched the live site byte for byte on 2026-12-17T21:21:52.929Z. Files are unchanged from the upstream snapshot. Each JSON file was parsed successfully. Checksums support later integrity checks.

## Important limitations and use

These are configuration snippets, **not** complete copies of the third-party MCP servers, their dependencies, source repositories, or their individual license files. Some services are remote or proprietary and may have no publicly available source. Their license status is unknown unless independently established; review their original sources and terms before use. The included MIT license is the catalog repository license only.

No server was installed, run, security-audited, or tested. An upstream scan value is historical metadata, not a security guarantee. Review configuration commands, permissions, URLs, and environment placeholders, and obtain any needed credentials separately. Some integrations can incur charges. Do not paste real credentials into these template files. Follow the component's catalog page and your MCP client's configuration instructions before use.
