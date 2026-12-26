"""Build, validate, search, inspect and export the Universal AI Workforce registry."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from pathlib import PurePosixPath

from . import SCHEMA_VERSION, __version__
from .compatibility import compatibility
from .dependency_resolver import resolve_dependencies
from .integrity import IntegrityError, generate_integrity_manifest, verify_component_integrity
from .loader import load_registry
from .metadata import category_for, physical_id
from .provenance import extract_provenance
from .schema_validator import SchemaDefinitionError
from .search import search as search_records
from .security_policy import new_security_record
from .validator import validate_catalog_files, validate_registry
from auditor.license_analyzer import nearest_ancestor_licenses

KINDS = ("skills", "agents", "commands", "hooks", "mcps", "plugins", "settings", "mods", "loops")
SCHEMA_SOURCE = Path(__file__).resolve().parents[1] / "schemas" / "registry"


def canonical_json(value) -> bytes:
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def source_fingerprint(inventory: dict) -> str:
    digest = hashlib.sha256()
    for row in inventory["verified_components"]:
        digest.update(row["type"].encode()); digest.update(b"\0")
        digest.update(row["path"].replace("\\", "/").encode()); digest.update(b"\0")
        digest.update(row.get("content_hash", "").encode()); digest.update(b"\n")
    return digest.hexdigest()


def _timestamp(inventory_path: Path) -> str:
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    seconds = int(epoch) if epoch else int(inventory_path.stat().st_mtime)
    return datetime.fromtimestamp(seconds, timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _component_path(root: Path, relative: str) -> Path:
    raw = relative.replace("\\", "/")
    posix = PurePosixPath(raw)
    if posix.is_absolute() or any(part == ".." for part in posix.parts) or (len(raw) > 1 and raw[1] == ":"):
        raise IntegrityError(f"unsafe component path: {relative}")
    path = root.joinpath(*posix.parts)
    try:
        path.resolve(strict=False).relative_to(root)
    except ValueError as exc:
        raise IntegrityError(f"component path escapes repository root: {relative}") from exc
    return path


def _component(source: dict, root: Path, discovered_at: str, license_directory_cache: dict) -> dict:
    kind, path = source["type"], source["path"].replace("\\", "/")
    primary = source["primary_file"].replace("\\", "/")
    component_path = _component_path(root, path)
    if component_path.is_symlink():
        raise IntegrityError(f"component root is a symlink: {path}")
    if component_path.is_dir():
        tree_root, explicit_files = component_path, None
    else:
        primary_path = _component_path(root, primary)
        if not primary_path.is_file() or primary_path.is_symlink():
            raise IntegrityError(f"component primary file is missing or unsafe: {primary}")
        tree_root, explicit_files = primary_path.parent, [primary_path.name]
    manifest = generate_integrity_manifest(physical_id(kind, path), tree_root, explicit_files, discovered_at)
    metadata = source.get("metadata") or {}
    provenance = extract_provenance(source, root)
    direct = provenance["license_files"]
    license_status = "declared" if provenance["license_declaration"] else "license_file_only" if direct else "unknown"
    deps = metadata.get("dependencies", []) if isinstance(metadata.get("dependencies", []), list) else []
    return {
        "id": physical_id(kind, path), "logical_id": source["id"], "type": kind,
        "name": source["name"], "category": category_for(source),
        "description": source.get("description") or "",
        "physical": {"path": path, "primary_file": primary, "files": source.get("files", []), "collection_origin": source.get("provenance", "unknown")},
        "upstream_identity": {"repository": provenance["source_repository"], "commit": provenance["source_commit"], "author": provenance["original_author"]},
        "provenance": provenance,
        "license": {"status": license_status, "declaration": provenance["license_declaration"], "direct_files": direct, "ancestor_candidates": nearest_ancestor_licenses(source, root, license_directory_cache)},
        "version": str(metadata["version"]) if isinstance(metadata.get("version"), (str, int, float)) and not isinstance(metadata.get("version"), bool) else None,
        "dependencies": deps,
        "compatibility": compatibility(source.get("files", []), root, deps),
        "security": new_security_record(provenance["verification_status"], license_status),
        "integrity": {"algorithm": "sha256", "sha256": manifest["tree_hash"], "tree_hash": manifest["tree_hash"], "files": manifest["files"], "file_count": manifest["file_count"], "total_size": manifest["total_size"], "generated_at": manifest["generated_at"]},
        "original_metadata": metadata,
        "discovered_at": discovered_at, "schema_version": SCHEMA_VERSION,
    }


def _atomic_json(path: Path, value):
    temp = path.with_name(path.name + ".tmp")
    try:
        temp.write_bytes(canonical_json(value))
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def _safe_child(parent: Path, candidate: str) -> Path:
    path = Path(candidate).resolve()
    try:
        path.relative_to(parent.resolve())
    except ValueError as exc:
        raise ValueError("transaction journal path escapes output directory") from exc
    return path


def recover_transaction(output: str | Path) -> dict:
    output = Path(output).resolve()
    journal = output / ".registry-build-journal.json"
    if not journal.exists():
        return {"recovered": False}
    state = json.loads(journal.read_text(encoding="utf-8"))
    live = output / "catalog"
    backup = _safe_child(output, state["backup"])
    stage = _safe_child(output, state["stage"])
    if not live.exists() and backup.exists():
        os.replace(backup, live)
    elif live.exists() and backup.exists():
        shutil.rmtree(backup)
    if stage.parent.exists():
        shutil.rmtree(stage.parent)
    journal.unlink(missing_ok=True)
    return {"recovered": True, "state": state.get("state")}


def _commit_catalog(output: Path, staged_catalog: Path, staging_parent: Path):
    live = output / "catalog"
    backup = output / f".catalog-rollback-{staging_parent.name.rsplit('-', 1)[-1]}"
    journal = output / ".registry-build-journal.json"
    state = {"stage": str(staged_catalog), "backup": str(backup), "state": "prepared"}
    _atomic_json(journal, state)
    moved_old = False
    try:
        if live.exists():
            os.replace(live, backup)
            moved_old = True
            state["state"] = "old_moved"; _atomic_json(journal, state)
        os.replace(staged_catalog, live)
        state["state"] = "new_committed"; _atomic_json(journal, state)
    except Exception:
        if live.exists():
            os.replace(live, staged_catalog)
        if moved_old and backup.exists():
            os.replace(backup, live)
        journal.unlink(missing_ok=True)
        raise
    cleanup_pending = False
    try:
        if backup.exists(): shutil.rmtree(backup)
        journal.unlink(missing_ok=True)
    except OSError:
        cleanup_pending = True
    return cleanup_pending


def build(repository_root: str | Path = ".", output_dir: str | Path | None = None) -> dict:
    started = time.perf_counter()
    root = Path(repository_root).resolve()
    output = Path(output_dir).resolve() if output_dir else root
    output.mkdir(parents=True, exist_ok=True)
    recovered = recover_transaction(output)
    inventory_path = root / "audit-verification" / "CORRECTED_INVENTORY.json"
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    if inventory.get("status") != "verified_lower_bound":
        raise ValueError("Phase 1 inventory is not marked verified_lower_bound")
    for field in ("verified_components", "unverified_candidates"):
        if not isinstance(inventory.get(field), list):
            raise ValueError(f"Phase 1 inventory field {field} must be an array")
    if len(inventory["verified_components"]) != inventory.get("verified_component_count"):
        raise ValueError("verified component count does not match the inventory records")
    fingerprint = source_fingerprint(inventory)
    discovered_at = _timestamp(inventory_path)
    license_directory_cache = {}
    records = [_component(c, root, discovered_at, license_directory_cache) for c in inventory["verified_components"]]
    records.sort(key=lambda r: (r["type"], r["id"]))
    errors = validate_registry(records, SCHEMA_SOURCE)
    if errors:
        raise ValueError("Generated registry failed schema validation: " + json.dumps(errors[:10], ensure_ascii=False))
    stage_parent = Path(tempfile.mkdtemp(prefix=".registry-stage-", dir=output))
    out_catalog = stage_parent / "catalog"
    try:
        if (output / "catalog").exists(): shutil.copytree(output / "catalog", out_catalog)
        else: out_catalog.mkdir()
        schema_dest = out_catalog / "schemas"
        if schema_dest.exists():
            component_schema = schema_dest / "component.schema.json"
            old_version = None
            if component_schema.exists():
                try: old_version = json.loads(component_schema.read_text(encoding="utf-8")).get("x-schema-version")
                except (json.JSONDecodeError, OSError): old_version = None
            legacy_schema_dir = schema_dest / f"legacy-v{old_version or '1.0'}"
            if not legacy_schema_dir.exists() and old_version != SCHEMA_VERSION:
                legacy_schema_dir.mkdir(parents=True)
                for old_schema in schema_dest.glob("*.schema.json"):
                    shutil.copy2(old_schema, legacy_schema_dir / old_schema.name)
            for old_item in list(schema_dest.iterdir()):
                if old_item.is_dir() and old_item.name.startswith("legacy-v"):
                    continue
                if old_item != legacy_schema_dir:
                    shutil.rmtree(old_item) if old_item.is_dir() else old_item.unlink()
        shutil.copytree(SCHEMA_SOURCE, schema_dest, dirs_exist_ok=True)
        component_dir = out_catalog / "components"; metadata_dir = out_catalog / "metadata"; index_dir = out_catalog / "indexes"; snapshot_dir = out_catalog / "snapshots"
        for directory in (component_dir, metadata_dir, index_dir, snapshot_dir): directory.mkdir(parents=True, exist_ok=True)
        by_kind = {kind: [r for r in records if r["type"] == kind] for kind in KINDS}
        for kind, rows in by_kind.items():
            (component_dir / f"{kind}.json").write_bytes(canonical_json(rows))
        counts = {kind: len(rows) for kind, rows in by_kind.items()}
        cat = {"registry_version": __version__, "schema_version": SCHEMA_VERSION, "build_timestamp": discovered_at, "source_inventory_fingerprint": fingerprint, "component_count": len(records), "review_candidate_count": len(inventory["unverified_candidates"]), "component_counts": counts, "component_types": list(KINDS), "canonical_record_files": {kind: f"components/{kind}.json" for kind in KINDS}, "build_tool_version": __version__}
        (out_catalog / "catalog.json").write_bytes(canonical_json(cat))
        categories = defaultdict(list); sources = defaultdict(list); dependency_entries = []
        for row in records:
            categories[row["category"]].append(row["id"])
            sources[row["provenance"]["source_repository"] or "unknown"].append(row["id"])
            for dep in row["dependencies"]:
                dependency_entries.append({"component_id": row["id"], "dependency": dep})
        search_index = [{"id": r["id"], "tokens": sorted(set((r["name"] + " " + r["description"] + " " + r["type"] + " " + r["category"] + " " + str(r["provenance"]["source_repository"] or "") + " " + " ".join(v["status"] for v in r["compatibility"].values()) + " " + r["license"]["status"] + " " + r["security"]["status"]).casefold().split()))} for r in records]
        (index_dir / "search-index.json").write_bytes(canonical_json(search_index))
        (index_dir / "category-index.json").write_bytes(canonical_json(dict(sorted(categories.items()))))
        (index_dir / "source-index.json").write_bytes(canonical_json(dict(sorted(sources.items()))))
        (index_dir / "dependency-index.json").write_bytes(canonical_json(dependency_entries))
        provenance_counts = Counter(r["provenance"]["verification_status"] for r in records)
        license_counts = Counter(r["license"]["status"] for r in records)
        compatibility_counts = {p: dict(Counter(r["compatibility"][p]["status"] for r in records)) for p in records[0]["compatibility"]} if records else {}
        dependency_result = resolve_dependencies(records)
        stats = {"component_count": len(records), "review_candidate_count": len(inventory["unverified_candidates"]), "component_counts": counts, "metadata_completeness": {"description_present": sum(bool(r["description"]) for r in records), "version_known": sum(r["version"] is not None for r in records), "source_repository_known": sum(bool(r["provenance"]["source_repository"]) for r in records), "author_known": sum(bool(r["provenance"]["original_author"]) for r in records)}, "provenance": dict(provenance_counts), "licenses": {**dict(license_counts), "ancestor_file_candidates": sum(bool(r["license"]["ancestor_candidates"]) for r in records)}, "compatibility": compatibility_counts, "dependencies": {"declared": sum(len(r["dependencies"]) for r in records), "resolved_edges": len(dependency_result["edges"]), "missing": len(dependency_result["missing"]), "optional_missing": len(dependency_result["optional_missing"]), "ambiguous": len(dependency_result["ambiguous"]), "incompatible_versions": len(dependency_result["incompatible_versions"]), "conflicts": len(dependency_result["conflicts"]), "invalid": len(dependency_result["invalid"]), "duplicates": len(dependency_result["duplicates"]), "cycles": len(dependency_result["cycles"])}, "security_status": dict(Counter(r["security"]["status"] for r in records))}
        (metadata_dir / "sources.json").write_bytes(canonical_json({k: v for k, v in sources.items() if k != "unknown"}))
        (metadata_dir / "licenses.json").write_bytes(canonical_json(dict(license_counts)))
        (metadata_dir / "categories.json").write_bytes(canonical_json({k: len(v) for k, v in sorted(categories.items())}))
        (metadata_dir / "compatibility.json").write_bytes(canonical_json(compatibility_counts))
        (metadata_dir / "dependencies.json").write_bytes(canonical_json(dependency_entries))
        (metadata_dir / "security.json").write_bytes(canonical_json(stats["security_status"]))
        (out_catalog / "stats.json").write_bytes(canonical_json(stats))
        snapshot_path = snapshot_dir / f"{__version__}-{fingerprint[:16]}.json"
        generated_hashes = {}
        for item in sorted(out_catalog.rglob("*")):
            if item.is_file() and "snapshots" not in item.relative_to(out_catalog).parts:
                generated_hashes[item.relative_to(out_catalog).as_posix()] = hashlib.sha256(item.read_bytes()).hexdigest()
        snapshot_bytes = canonical_json({"catalog": cat, "stats": stats, "generated_file_hashes": generated_hashes})
        if snapshot_path.exists() and snapshot_path.read_bytes() != snapshot_bytes:
            raise FileExistsError(f"Historical snapshot exists with different content: {snapshot_path}")
        if not snapshot_path.exists(): snapshot_path.write_bytes(snapshot_bytes)
        validation_errors = validate_catalog_files(out_catalog)
        if validation_errors:
            raise ValueError("Staged catalog validation failed: " + json.dumps(validation_errors[:20], ensure_ascii=False))
        output_hashes = {}
        for item in sorted(out_catalog.rglob("*")):
            if item.is_file(): output_hashes[item.relative_to(out_catalog).as_posix()] = hashlib.sha256(item.read_bytes()).hexdigest()
        recovery_pending = _commit_catalog(output, out_catalog, stage_parent)
        elapsed = round(time.perf_counter() - started, 3)
        return {"catalog": cat, "stats": stats, "output_hashes": output_hashes, "elapsed_seconds": elapsed, "output": str(output), "recovered_interrupted_build": recovered["recovered"], "recovery_cleanup_pending": recovery_pending}
    finally:
        if stage_parent.exists(): shutil.rmtree(stage_parent, ignore_errors=True)


def validate(repository_root=".", output_dir=None):
    output = Path(output_dir).resolve() if output_dir else Path(repository_root).resolve()
    errors = validate_catalog_files(output / "catalog")
    catalog = json.loads((output / "catalog" / "catalog.json").read_text(encoding="utf-8"))
    return {"valid": not errors, "records": catalog.get("component_count", 0), "errors": errors}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "validate", "search", "info", "stats", "export", "verify-integrity"))
    parser.add_argument("query", nargs="?")
    parser.add_argument("--root", default=".")
    parser.add_argument("--output")
    parser.add_argument("--type")
    parser.add_argument("--category")
    args = parser.parse_args(argv)
    if args.command == "build":
        result = build(args.root, args.output); print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.command == "validate":
        result = validate(args.root, args.output); print(json.dumps(result, indent=2)); return 0 if result["valid"] else 1
    elif args.command == "stats":
        path = (Path(args.output) if args.output else Path(args.root)) / "catalog" / "stats.json"
        print(path.read_text(encoding="utf-8"))
    elif args.command == "export":
        rows = load_registry(Path(args.output) if args.output else Path(args.root)); print(json.dumps(rows, indent=2, ensure_ascii=False))
    elif args.command == "verify-integrity":
        root = Path(args.root).resolve()
        rows = load_registry(Path(args.output) if args.output else root)
        matches = [r for r in rows if r["id"] == args.query or r["logical_id"] == args.query or r["name"] == args.query]
        results = []
        for row in matches:
            physical = row["physical"]
            source = _component_path(root, physical["path"])
            if source.is_dir():
                tree_root, selected = source, None
            else:
                primary = _component_path(root, physical["primary_file"])
                tree_root, selected = primary.parent, [x["path"] for x in row["integrity"]["files"]]
            results.append(verify_component_integrity(tree_root, {**row["integrity"], "component_id": row["id"]}, selected))
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0 if results and all(x["valid"] for x in results) else 1
    else:
        rows = load_registry(Path(args.output) if args.output else Path(args.root))
        if args.command == "info":
            matches = [r for r in rows if r["id"] == args.query or r["logical_id"] == args.query or r["name"] == args.query]
            print(json.dumps(matches, indent=2, ensure_ascii=False))
        else:
            found = search_records(rows, args.query or "", type=args.type, category=args.category)
            print(json.dumps(found, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
