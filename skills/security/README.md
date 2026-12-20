# Security skills collection

This archive contains the 51 security-category skills shown by Claude Code Templates on 2026-12-17, organized as `skills/security/<skill>/`. It is a source snapshot, not a Git working clone and does not install or execute the skills.

## Sources and verification

- Catalog source snapshot: https://github.com/davila7/claude-code-templates/tree/f03154597224a79e3f1cc19b83858800702f60d2/cli-tool/components/skills/security
- `cloudflare-security-audit` is an external source, pinned by its `source.json` to https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit . The catalog lists 18 files; the complete upstream directory contains 20, including two test files, all preserved here. Its upstream root LICENSE is copied into that skill folder.
- The 90 files in the catalog source tree, all 20 Cloudflare skill files, and Cloudflare's license were individually compared by SHA-256 with the downloaded, pinned source archives. `SHA256SUMS.txt` records hashes of all package files except itself. The final ZIP was checked file-by-file against the package. These checks verify copy integrity, not safety, correctness or legal rights.
- `SKILL-INDEX.md` lists each catalog entry and points to its local folder. `CATALOG.json` preserves the catalog URLs.

## Analysis

The skills cover source-code vulnerability review, security best practices and threat modeling; web/API and cloud testing; identity and authorization; penetration-testing workflows and tools; dependency and supply-chain checks; cryptography; and EU vulnerability and incident-reporting obligations. Several contain scripts or instruct agents to invoke tools, connect to external services, or make network requests. Files were not executed or independently security-tested. Obtain explicit authorization and define the scope before testing any system. Review scripts, prompts, third-party services and data handling before use.

Specific limitations:
- `security-audit` and `cloudflare-security-audit` both declare the internal name `security-audit`; a loader may collide or shadow one. Their source files are unchanged.
- `security-audit` refers to other skills such as `security-scanning-security-sast`, `security-scanning-security-dependencies`, `security-scanning-security-hardening`, and `reporting-standards`, which are not in this filtered security package.
- `supply-chain-guard` says its indicator database is dated 2026-03-31. It cannot detect compromises added after that snapshot merely by using its bundled indicators.
- The three Ansvar regulatory skills require the Ansvar Gateway MCP service; review what information is sent to that third party and verify time-sensitive legal conclusions with qualified professionals.

## Licensing and attribution

Licenses are mixed. The catalog repository's MIT license is in `licenses/catalog-repository-LICENSE.txt`, but the repository states that included components retain their original terms. Do not assume that every skill is MIT.

- Cloudflare's upstream MIT LICENSE is in its folder. `security-best-practices`, `security-ownership-map`, `security-threat-model`, and `webapp-testing` have their original Apache-2.0 LICENSE.txt files in place.
- `cra-vulnerability-obligations`, `incident-reporting-navigator` and `regulatory-threat-model` identify Ansvar Systems AB as author and declare CC BY 4.0. The official legal code is in `licenses/CC-BY-4.0-legalcode.txt` and at https://creativecommons.org/licenses/by/4.0/ . The files retain their original metadata and have not been modified.
- The two Google Cloud skills identify `google/skills (Apache 2.0)` as their source. `licenses/google-skills-LICENSE.txt` is the license from https://github.com/google/skills/blob/main/LICENSE, retrieved 2026-12-17.
- Some skills were imported from the repository now called Agentic Awesome Skills. Its current code license, content notice and attribution ledger are included under `licenses/` for context. They do not establish the historical license of every imported file; upstream says third-party terms can apply. Its attribution ledger identifies HackTricks as a source for active-directory-attacks and cloud-penetration-testing and PortSwigger for burp-suite-testing. https://github.com/sickn33/agentic-awesome-skills/blob/main/docs/sources/sources.md
- Some individual skill folders do not state license terms. Check original sources and applicable notices before reuse or redistribution; no blanket rights determination is implied by this package.
