# Registry API and CLI

All commands use Python's standard library:

```text
python -m registry.builder build [--root REPOSITORY] [--output DIRECTORY]
python -m registry.builder validate [--root REPOSITORY] [--output DIRECTORY]
python -m registry.builder search "React" [--type agents] [--category frontend]
python -m registry.builder info frontend-react-expert
python -m registry.builder stats
python -m registry.builder export
python -m registry.builder verify-integrity UAW_COMPONENT_ID
```

Python entry points are `registry.builder.build`, `registry.builder.validate`, `registry.loader.load_registry`, `registry.search.search`, and `registry.integrity.verify_component_integrity`. Search accepts case-insensitive name/description/type/category/source/compatibility/licence/security text filters and returns scores plus matching field names. It never loads or runs component code. The CLI retains build/validate/search/info/stats/export and adds read-only integrity verification.

Generated indexes map search terms or categories to canonical UAW IDs. Read full data from the category component files, not from indexes.
