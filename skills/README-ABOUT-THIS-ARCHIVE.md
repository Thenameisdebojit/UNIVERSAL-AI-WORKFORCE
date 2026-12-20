# Enterprise-communication skills: source snapshot

This archive contains the complete `enterprise-communication` category from [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates/tree/744d10fc89807f522da9a49f6f4c7a61f5f96afd/cli-tool/components/skills/enterprise-communication), fixed at commit `744d10fc89807f522da9a49f6f4c7a61f5f96afd`. It is a source snapshot, not a Git clone with history or a `.git` directory.

## Layout

- `skills/enterprise-communication/<skill-name>/` contains 33 original skill folders, including all 124 source files, with nested Markdown, scripts, examples, assets and individual licenses where provided.
- `LICENSE` is the source repository's root MIT license; `skills/ANTHROPIC_ATTRIBUTION.md` is its skills-level attribution notice. Five skills also contain their own `LICENSE.txt`; do not assume the root license overrides third-party terms.
- `SOURCE-MANIFEST.json` lists each of the 126 original files, their original paths, Git blob SHA-1 identifiers, sizes and Git file modes. This README and the manifest are added explanatory files, not files from the source repository.

## Analysis and limitations

The category is broader than workplace messaging. It includes internal communications and writing, engineering handoffs and status updates, privacy and medical-device regulatory/quality-management guidance, chat-platform integrations, branding, GIF creation and spreadsheet analysis.

- `internal-comms-community/SKILL.md` refers to four `examples/` files that are absent from its source folder. Its `internal-comms` and `internal-comms-anthropic` siblings do contain examples. No files were copied between variants, to preserve the source faithfully.
- Several regulatory and quality-management skills list additional scripts, references and assets that are not present in their folders; some shipped resources are explicitly labeled examples or placeholders. For example, `capa-officer` lists a CAPA tracker and investigation guides that are not present, while `references/api_reference.md` calls itself a placeholder. Inspect dependencies before use.
- The root repository license and attribution notice are included, as are the five individual license files present in this category. Some skill frontmatter cites other origins or licenses without including separate license files. Review the relevant terms and third-party material before redistribution or commercial use; this snapshot does not establish rights for every file.
- Medical, regulatory, security and legal guidance should be checked for accuracy and current requirements by a qualified professional. Packaging verifies the source files, not the correctness, security, legal status or operational readiness of their instructions and scripts.

## Verification

Every original source file, including the repository-level license and attribution notice, was checked against its Git blob SHA-1 and size from the pinned repository tree, then checked again inside the generated ZIP. Git executable modes were preserved in the ZIP. No source file was modified or executed. The collection was compared to the site's 33-item category listing.
