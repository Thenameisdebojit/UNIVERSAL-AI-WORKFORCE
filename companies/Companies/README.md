# Companies component collection

Snapshot of all 14 publicly listed company pages at https://www.aitmpl.com/companies/, collected 20 December 2026. The site listed 263 company-component associations representing 260 distinct component IDs. A component associated with multiple companies is intentionally included in each company folder.

## Layout

Companies/<Company>/<Official or Community>/<component type>/<original catalog category>/<component>/

Single-file components are stored as their original Markdown or JSON file in the original category folder. Directory-based components retain all files and subfolders, including dotfiles and their original licenses. Component types include agents, commands, hooks, MCPs, mods, plugins, settings, and skills. Official and Community reflect the website's own section labels, not an independent authorship or security assessment.

The repository snapshot is pinned at https://github.com/davila7/claude-code-templates/tree/1700a93c87f85bd3a2902ef1d6e27a63bd8ac8d1 . Seven source.json pointers (five plugins and two skills) are retained and supplemented with their complete upstream component directories at the commits recorded in those pointers. This is a collection of source snapshots, not Git history or a runnable installation.

MANIFEST.json lists every company association, its site page, source repository and commit, individual file paths and SHA-256 checksums. LICENSES/ contains the catalog's root license and applicable root/ancestor license or notice files from the repositories behind the seven pointers. Additional original licenses remain alongside their components. License metadata may be absent or incomplete; consult each component and its upstream source before reuse, and do not assume one license covers the entire archive.

Contents are third-party code and instructions and have not been security-audited. Review before running, installing, or providing credentials.