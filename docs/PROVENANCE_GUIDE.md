# Provenance guide

The registry records source repository, physical source path, author, commit, licence declaration, direct licence files, attribution, import origin, and verification status. Unknown values remain null.

Statuses are `verified`, `partially_verified`, `unverified`, and `unknown`. A source repository, author, commit, or licence is recorded only when present in component metadata. Licence files are direct evidence only when they belong to the component's inventoried files. Ancestor licence candidates are not inherited automatically.

The Phase 1 inventory classifies physical collection origin (`top_level_collection`, `company_collection_copy`, or `plugin_collection_or_embedded_component`). This describes where a copy is stored; it does not prove the original upstream repository.
