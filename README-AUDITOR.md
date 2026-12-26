# Repository Auditor

The `auditor` package performs read only discovery and static checks for the repository's component collections. It never imports or executes component code. It uses the Python standard library only.

Run commands from the repository root:

```powershell
python -m auditor.main scan
python -m auditor.main validate
python -m auditor.main duplicates
python -m auditor.main security
python -m auditor.main licenses
python -m auditor.main compare
python -m auditor.main full-audit --output audit-reports
```

Use `--root PATH` to scan another repository and `--offline` to skip the official catalogue request. `scan` prints the discovered inventory as JSON. `full-audit` writes eight reports; it refuses to overwrite any report file already present in the output directory.

Discovery covers skills, agents, hooks, commands, MCP configurations, plugins, settings, mods, and loop-like components in the top level collections and company collections. Markdown is considered a skill only when named `SKILL.md`. Catalogue comparison follows the public AITMPL Catalog API v1 envelope and reports unavailable network data as such. A catalogue entry is considered modified only where local identity maps to an official ID and the available metadata supports that conclusion; content hashes are not assumed to be interoperable.

Run tests with `python -m unittest discover -s tests -v`.
