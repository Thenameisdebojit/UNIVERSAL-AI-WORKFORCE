# Schema validation

The environment has no `jsonschema` package and the repository preserves standard-library-only operation. UAW therefore implements a documented subset in `registry.schema_validator`; it does not claim complete Draft 2020-12 compliance.

Supported schema keywords: local `$ref` and JSON pointers, `allOf`, `type` (object, array, string, integer, number, boolean, null), `required`, `properties`, `additionalProperties` (boolean or schema), `enum`, `const`, `pattern`, `minLength`, `maxLength`, `minimum`, `maximum`, `minItems`, `maxItems`, `uniqueItems`, and `items`. Unsupported keywords or schema versions fail explicitly rather than being ignored.

Category schemas in `schemas/registry/` extend the component schema. Validation reports component ID, JSON path, keyword, and message. The catalog validator also parses all generated JSON, checks category counts and consistency, and checks that indexes reference canonical IDs. Previous schemas are retained in version-named directories under `catalog/schemas/legacy-v*`; `registry.migrations` provides an explicit in-memory 1.0.0 to current-schema migration that preserves physical and logical IDs and recalculates integrity.
