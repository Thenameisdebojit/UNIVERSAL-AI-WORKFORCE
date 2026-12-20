# Plugins and marketplaces snapshot

This archive covers the two sections of [aitmpl.com/plugins](https://www.aitmpl.com/plugins/): **15 curated plugins** across seven categories and **38 separately listed collections** (23 labelled plugin and 15 marketplace).

- `plugins/curated/<category>/<name>/`: files at the catalog's pinned source commit. Five top-level license files are copied from their source-repository roots where the catalog supplies them. Three generated Stitch READMEs come from the site's file viewer and are not in the pinned source subdirectories.
- `plugins/collections/<site-type>/<slug>/`: the 38 listed GitHub repository snapshots at their default-branch commits observed on 2026-12-17T21:46:12.396Z. The catalog does not pin these collections, so the snapshots may be newer than its indexed metadata. Two pinned Git submodules are included at their parent paths.
- `ANALYSIS.md`, `TAGS.md`, and `INDEX.json`: descriptions, source links, tags, revisions, file and license information.
- `catalog/`: site indexes, curated source descriptors, and the catalog repository's own LICENSE. That license is not a blanket license for the included third-party projects.
- `SHA256SUMS.txt`: checksums for all archive files except itself.

## Scope and verification

These are source snapshots, not Git clones with history. The 38 marketplaces may point to other external plugin repositories: those separately referenced repositories are **not recursively included**, unless they are themselves one of the 53 listed items or one of the two Git submodules. Git LFS pointers, if present in an upstream snapshot, are preserved as pointers rather than resolved.

The source ZIPs were downloaded at recorded immutable commits. The site's 346 text files that exist in pinned source trees or their root licenses matched those sources exactly; three site-generated READMEs are identified above. Files and hashes are checked against their downloaded source archives, then the finished ZIP is verified against its checksum list. No plugin was executed, installed, or independently audited.

## Safety and license considerations

Each included upstream license and notice is preserved. Five collection repos have no root license file, and three have no license-like file in the downloaded repository snapshot: `ralph-wiggum-marketer`, `claude-review-loop`, and `claude-code-lsps`. Do not assume they are licensed for redistribution or use; check original owners and terms. Nested plugins and dependencies may have different licenses. Some projects use network, filesystem, shell, or third-party paid services.

Repository symbolic links are preserved as ZIP link entries; check link targets and use a symlink-aware extractor. Some paths can exceed Windows' traditional 260-character limit. Review code, permissions, provenance and historical scan reports before use.
