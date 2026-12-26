"""Validator for the documented UAW JSON Schema subset.

Supported keywords: $schema, $id, $ref (local files and JSON pointers), allOf,
type, required, properties, additionalProperties, enum, const, pattern,
minLength, maxLength, minimum, maximum, minItems, maxItems, uniqueItems, and
items. Unsupported keywords raise SchemaDefinitionError instead of being ignored.
This is intentionally not advertised as complete Draft 2020-12 compliance.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

SUPPORTED = {"$schema", "$id", "$defs", "title", "description", "$ref", "allOf", "type", "required", "properties", "additionalProperties", "enum", "const", "pattern", "minLength", "maxLength", "minimum", "maximum", "minItems", "maxItems", "uniqueItems", "items", "x-schema-version"}


class SchemaDefinitionError(ValueError):
    pass


def _type_matches(value, expected: str) -> bool:
    return {
        "object": lambda: isinstance(value, dict),
        "array": lambda: isinstance(value, list),
        "string": lambda: isinstance(value, str),
        "integer": lambda: isinstance(value, int) and not isinstance(value, bool),
        "number": lambda: isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": lambda: isinstance(value, bool),
        "null": lambda: value is None,
    }.get(expected, lambda: False)()


class SchemaValidator:
    def __init__(self, schema_dir: str | Path):
        self.schema_dir = Path(schema_dir).resolve()
        self.cache: dict[str, dict] = {}

    def load(self, filename: str) -> dict:
        path = (self.schema_dir / filename).resolve()
        try:
            path.relative_to(self.schema_dir)
        except ValueError as exc:
            raise SchemaDefinitionError("schema reference escapes schema directory") from exc
        key = path.name
        if key not in self.cache:
            try:
                schema = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise SchemaDefinitionError(f"cannot load schema {key}: {exc}") from exc
            if not isinstance(schema, dict):
                raise SchemaDefinitionError(f"schema {key} must be a JSON object")
            self._check_schema_keywords(schema, key)
            self.cache[key] = schema
        return self.cache[key]

    def _check_schema_keywords(self, schema: dict, label: str):
        unknown = set(schema) - SUPPORTED
        if unknown:
            raise SchemaDefinitionError(f"unsupported schema keywords in {label}: {sorted(unknown)}")

    def _ref(self, reference: str, current_file: str):
        if not isinstance(reference, str) or not reference or reference.startswith(("http:", "https:", "/")):
            raise SchemaDefinitionError(f"only local schema references are supported: {reference!r}")
        file_name, _, fragment = reference.partition("#")
        if not file_name:
            file_name = current_file
        current = self.load(file_name)
        if fragment:
            if not fragment.startswith("/"):
                raise SchemaDefinitionError(f"unsupported schema pointer: {fragment}")
            for token in fragment[1:].split("/"):
                key = token.replace("~1", "/").replace("~0", "~")
                current = current[key]
        return current, file_name

    def validate(self, value, schema_name: str, expected_version: str | None = None) -> list[dict]:
        schema = self.load(schema_name)
        schema_version = schema.get("x-schema-version")
        if expected_version is not None and schema_version != expected_version:
            raise SchemaDefinitionError(f"unsupported schema version {expected_version}; {schema_name} supports {schema_version!r}")
        return self._walk(value, schema, "$", schema_name)

    def _walk(self, value, schema: dict, path: str, current_file: str) -> list[dict]:
        self._check_schema_keywords(schema, current_file)
        errors = []
        if "$ref" in schema:
            target, file_name = self._ref(schema["$ref"], current_file)
            errors.extend(self._walk(value, target, path, file_name))
        for branch in schema.get("allOf", []):
            errors.extend(self._walk(value, branch, path, current_file))
        expected = schema.get("type")
        if expected is not None:
            alternatives = expected if isinstance(expected, list) else [expected]
            if not any(_type_matches(value, t) for t in alternatives):
                errors.append({"path": path, "keyword": "type", "message": f"expected {' or '.join(alternatives)}"})
                return errors
        if "const" in schema and value != schema["const"]:
            errors.append({"path": path, "keyword": "const", "message": f"must equal {schema['const']!r}"})
        if "enum" in schema and value not in schema["enum"]:
            errors.append({"path": path, "keyword": "enum", "message": "value is not in the allowed set"})
        if isinstance(value, str):
            if len(value) < schema.get("minLength", 0):
                errors.append({"path": path, "keyword": "minLength", "message": "string is too short"})
            if "maxLength" in schema and len(value) > schema["maxLength"]:
                errors.append({"path": path, "keyword": "maxLength", "message": "string is too long"})
            if "pattern" in schema and re.search(schema["pattern"], value) is None:
                errors.append({"path": path, "keyword": "pattern", "message": "string does not match required pattern"})
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if "minimum" in schema and value < schema["minimum"]:
                errors.append({"path": path, "keyword": "minimum", "message": "number is below minimum"})
            if "maximum" in schema and value > schema["maximum"]:
                errors.append({"path": path, "keyword": "maximum", "message": "number is above maximum"})
        if isinstance(value, list):
            if len(value) < schema.get("minItems", 0):
                errors.append({"path": path, "keyword": "minItems", "message": "array has too few items"})
            if "maxItems" in schema and len(value) > schema["maxItems"]:
                errors.append({"path": path, "keyword": "maxItems", "message": "array has too many items"})
            if schema.get("uniqueItems") and len({json.dumps(x, sort_keys=True, ensure_ascii=False) for x in value}) != len(value):
                errors.append({"path": path, "keyword": "uniqueItems", "message": "array contains duplicate items"})
            if "items" in schema:
                errors.extend(err for i, item in enumerate(value) for err in self._walk(item, schema["items"], f"{path}[{i}]", current_file))
        if isinstance(value, dict):
            for key in schema.get("required", []):
                if key not in value:
                    errors.append({"path": path, "keyword": "required", "message": f"missing property {key!r}"})
            props = schema.get("properties", {})
            for key, child in value.items():
                child_path = f"{path}.{key}"
                if key in props:
                    errors.extend(self._walk(child, props[key], child_path, current_file))
                elif schema.get("additionalProperties") is False:
                    errors.append({"path": child_path, "keyword": "additionalProperties", "message": "property is not allowed"})
                elif isinstance(schema.get("additionalProperties"), dict):
                    errors.extend(self._walk(child, schema["additionalProperties"], child_path, current_file))
        return errors
