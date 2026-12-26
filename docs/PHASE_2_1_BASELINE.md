# Phase 2.1 baseline

Baseline captured before implementation changes on 2026-12-23.

- Existing test suite: **26 passed**, 0 failed (`python -m unittest discover -s tests -v`).
- Registry input baseline: 16,425 verified definitions and 58 retained review candidates.
- Current generated catalog: 35 JSON files, 62,823,769 bytes; historical snapshots 1.0.0 through 1.0.3.
- Current CLI registry validation: 16,425 records pass the existing partial validator.
- `jsonschema` is not installed. The repository requirements state standard-library-only operation, so Phase 2.1 will implement and disclose a supported JSON Schema subset.

## Findings

1. `registry.builder` hashes only the primary file, writes generated files directly into the live catalog, and checks the historical snapshot conflict after live files have already changed.
2. `registry.validator` uses handwritten field checks and reads a category schema for required-field names; it does not apply JSON Schema keywords.
3. `registry.compatibility` treats marker presence as `supported` without checking file validity or required structure.
4. `registry.dependency_resolver` detects basic missing references and cycles, but expands ambiguous logical IDs to every copy and does not evaluate dependency types or version constraints.
5. Security metadata contains only `unverified` and an empty findings list, with no review or trust policy to distinguish that from a completed static review.
6. Existing regression tests do not cover tree integrity, schemas, transactional rollback, or advanced dependency behaviour.

## Planned existing-file changes

- `registry/__init__.py`, `registry/builder.py`, `registry/validator.py`, `registry/compatibility.py`, and `registry/dependency_resolver.py`.
- `catalog/schemas/*.schema.json` through the staged builder commit.
- `catalog/catalog.json`, canonical records, metadata, indexes, stats, and new snapshot through the staged builder commit.
- `tests/test_registry.py`, `README.md`, and existing registry documentation as needed.

## Planned additions

- `registry/integrity.py`, `registry/schema_validator.py`, `registry/security_policy.py`.
- Versioned registry schemas under `schemas/registry/`.
- Six Phase 2.1 guides and the final `docs/PHASE_2_1_VERIFICATION_REPORT.md`.
- A compressed pre-change catalog backup at `backups/phase2.1/catalog-pre-hardening.zip`.

Imported component files and the corrected Phase 1 inventory are out of scope for modification.
