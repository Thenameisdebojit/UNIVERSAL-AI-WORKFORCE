"""Schema-backed record and generated-catalog validation."""
from __future__ import annotations

import json
from pathlib import Path

from .metadata import category_for, physical_id
from .schema_validator import SchemaDefinitionError, SchemaValidator


def _error(component_id, path, keyword, message):
    return {"component_id": component_id, "path": path, "keyword": keyword, "message": message}


def validate_record(record: dict, schema_dir: Path, schema_validator: SchemaValidator | None = None) -> list[dict]:
    kind = record.get("type") if isinstance(record, dict) else None
    component_id = record.get("id") if isinstance(record, dict) else None
    if not isinstance(record, dict):
        return [_error(None, "$", "type", "record must be an object")]
    validator = schema_validator or SchemaValidator(schema_dir)
    if not isinstance(kind, str):
        return [_error(component_id, "$.type", "type", "component type must be a string")]
    try:
        errors = validator.validate(record, f"{kind}.schema.json", expected_version=record.get("schema_version"))
    except (SchemaDefinitionError, OSError) as exc:
        return [_error(component_id, "$", "schema", str(exc))]
    result = [_error(component_id, e["path"], e["keyword"], e["message"]) for e in errors]
    if record.get("type") in {"skills", "agents", "commands", "hooks", "mcps", "plugins", "settings", "mods", "loops"} and isinstance(record.get("physical"), dict):
        try:
            expected_category = category_for({"type": kind, "path": record["physical"]["path"]})
            if record.get("category") != expected_category:
                result.append(_error(component_id, "$.category", "categoryConsistency", f"expected {expected_category!r} from physical path"))
            expected_id = physical_id(kind, record["physical"]["path"])
            if record.get("id") != expected_id:
                result.append(_error(component_id, "$.id", "stableIdentity", "id does not match type and physical path"))
        except (KeyError, TypeError, ValueError) as exc:
            result.append(_error(component_id, "$.physical.path", "path", str(exc)))
    return result


def validate_registry(records: list[dict], schema_dir: Path) -> list[dict]:
    errors = []
    ids = set()
    schema_validator = SchemaValidator(schema_dir)
    for i, record in enumerate(records):
        errors.extend(validate_record(record, schema_dir, schema_validator))
        if isinstance(record, dict):
            if record.get("id") in ids:
                errors.append(_error(record.get("id"), "$.id", "unique", "duplicate registry id"))
            ids.add(record.get("id"))
    return errors


def validate_catalog_files(catalog_dir: str | Path) -> list[dict]:
    root = Path(catalog_dir)
    errors = []
    for json_path in sorted(root.rglob("*.json")):
        try:
            json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(_error(None, f"$.{json_path.relative_to(root).as_posix()}", "json", f"malformed JSON: {exc}"))
    try:
        catalog = json.loads((root / "catalog.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [_error(None, "$.catalog", "json", f"catalog.json is invalid: {exc}")]
    try:
        errors.extend(_error(None, e["path"], e["keyword"], e["message"]) for e in SchemaValidator(root / "schemas").validate(catalog, "catalog.schema.json", expected_version=catalog.get("schema_version")))
    except (SchemaDefinitionError, OSError) as exc:
        errors.append(_error(None, "$.catalog", "schema", str(exc)))
    records = []
    for kind in catalog.get("component_types", []):
        relative = catalog.get("canonical_record_files", {}).get(kind)
        if not relative:
            errors.append(_error(None, "$.canonical_record_files", "required", f"missing canonical file mapping for {kind}")); continue
        try:
            rows = json.loads((root / relative).read_text(encoding="utf-8"))
            if not isinstance(rows, list): raise ValueError("canonical file must contain an array")
            if any(row.get("type") != kind for row in rows if isinstance(row, dict)):
                errors.append(_error(None, f"$.components.{kind}", "categoryConsistency", "record type differs from canonical file category"))
            records.extend(rows)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            errors.append(_error(None, f"$.components.{kind}", "json", f"invalid canonical file: {exc}"))
    if len(records) != catalog.get("component_count"):
        errors.append(_error(None, "$.component_count", "count", f"catalog says {catalog.get('component_count')}, files contain {len(records)}"))
    actual_counts = {kind: sum(r.get("type") == kind for r in records if isinstance(r, dict)) for kind in catalog.get("component_types", [])}
    if actual_counts != catalog.get("component_counts"):
        errors.append(_error(None, "$.component_counts", "count", "category counts do not match canonical records"))
    errors.extend(validate_registry(records, root / "schemas"))
    known = {r["id"] for r in records if isinstance(r, dict) and "id" in r}
    for index_name in ("search-index.json", "category-index.json", "source-index.json", "dependency-index.json"):
        path = root / "indexes" / index_name
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(_error(None, f"$.indexes.{index_name}", "json", f"index is invalid: {exc}")); continue
        refs = []
        if index_name == "search-index.json" and isinstance(data, list): refs = [x.get("id") for x in data if isinstance(x, dict)]
        elif isinstance(data, dict): refs = [ident for values in data.values() if isinstance(values, list) for ident in values]
        elif index_name == "dependency-index.json" and isinstance(data, list): refs = [x.get("component_id") for x in data if isinstance(x, dict)]
        bad = sorted(set(x for x in refs if x not in known))
        if bad: errors.append(_error(None, f"$.indexes.{index_name}", "reference", f"index contains unknown component ids: {bad[:5]}"))
        if index_name == "search-index.json" and set(refs) != known:
            errors.append(_error(None, "$.indexes.search-index.json", "coverage", "search index ids do not match canonical component ids"))
    return errors
