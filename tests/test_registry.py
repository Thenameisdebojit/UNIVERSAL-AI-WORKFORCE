import json
import shutil
import tempfile
import unittest
from pathlib import Path

from registry import SCHEMA_VERSION
from registry.compatibility import compatibility
from registry.builder import build
from registry.dependency_resolver import resolve_dependencies
from registry.metadata import category_for, physical_id
from registry.provenance import extract_provenance
from registry.security_policy import new_security_record
from registry.search import search
from registry.validator import validate_record, validate_registry


def record(ident="one", **updates):
    path = f"agents/agents/tools/{ident}.md"
    compat = compatibility([])
    row = {
        "id": physical_id("agents", path), "logical_id": f"agents/{ident}",
        "type": "agents", "name": ident, "category": "tools", "description": "React specialist",
        "physical": {"path": path, "primary_file": path, "files": [path], "collection_origin": "top_level_collection"},
        "upstream_identity": {"repository": None, "commit": None, "author": None},
        "provenance": {"verification_status": "unknown", "source_repository": None, "source_path": path, "original_author": None, "source_commit": None, "license_declaration": None, "license_files": [], "attribution": None, "import_origin": "top_level_collection"},
        "license": {"status": "unknown", "declaration": None, "direct_files": [], "ancestor_candidates": []},
        "version": None, "dependencies": [], "compatibility": {"cursor": {"status": "unverified", "evidence": []}},
        "security": new_security_record(),
        "integrity": {"algorithm": "sha256", "sha256": "a" * 64, "tree_hash": "a" * 64, "files": [{"path": "one.md", "sha256": "a" * 64, "size": 1}], "file_count": 1, "total_size": 1, "generated_at": "2026-01-01T00:00:00Z"},
        "original_metadata": {}, "discovered_at": "2026-01-01T00:00:00Z", "schema_version": SCHEMA_VERSION,
    }
    row["compatibility"] = compat
    row.update(updates)
    return row


class RegistryTests(unittest.TestCase):
    def test_physical_id_is_stable_and_distinguishes_copies(self):
        path = "plugins/plugins/a/agents/reviewer.md"
        self.assertEqual(physical_id("agents", path), physical_id("agents", path))
        self.assertNotEqual(physical_id("agents", path), physical_id("agents", "companies/a/agents/reviewer.md"))

    def test_category_extraction(self):
        self.assertEqual(category_for({"type": "agents", "path": "agents/agents/security/reviewer.md"}), "security")
        self.assertEqual(category_for({"type": "agents", "path": "plugins/plugins/example/agents/agents/security/reviewer.md"}), "security")
        self.assertEqual(category_for({"type": "loops", "path": "loops"}), "uncategorized")

    def test_validation_accepts_record_and_rejects_bad_status(self):
        schema_dir = Path(__file__).resolve().parents[1] / "schemas" / "registry"
        self.assertEqual(validate_record(record(), schema_dir), [])
        bad = record(provenance={"verification_status": "trusted"})
        self.assertTrue(validate_record(bad, schema_dir))
        self.assertFalse(validate_registry([record(), record("two")], schema_dir))
        self.assertTrue(validate_registry([record(), record()], schema_dir))

    def test_provenance_keeps_absent_facts_unknown(self):
        provenance = extract_provenance({"metadata": {}, "files": [], "primary_file": "x.md"}, Path("."))
        self.assertEqual(provenance["verification_status"], "unknown")
        self.assertIsNone(provenance["source_repository"])
        self.assertEqual(provenance["license_files"], [])

    def test_compatibility_requires_platform_evidence(self):
        result = compatibility(["skills/guide/SKILL.md"])
        self.assertTrue(all(x["status"] == "UNVERIFIED" for x in result.values()))

    def test_dependency_resolution_missing_duplicate_and_cycle(self):
        a = record("a", dependencies=[{"target": "agents/b"}, {"target": "agents/absent"}])
        b = record("b", dependencies=[{"target": "agents/a"}, {"target": "agents/a"}])
        result = resolve_dependencies([a, b])
        self.assertEqual(len(result["missing"]), 1)
        self.assertTrue(result["duplicates"])
        self.assertTrue(result["cycles"])

    def test_search_ranking_and_filters(self):
        rows = [record("other", name="React specialist"), record("react", name="React")]
        results = search(rows, "react", type="agents", category="tools")
        self.assertEqual(results[0]["component"]["name"], "React")
        self.assertIn("name", results[0]["matching_reasons"])
        self.assertEqual(search(rows, "react", type="skills"), [])

    def test_build_is_deterministic_and_preserves_snapshot_and_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inventory_dir = root / "audit-verification"
            inventory_dir.mkdir()
            (root / "catalog" / "schemas").mkdir(parents=True)
            schema_source = Path(__file__).resolve().parents[1] / "catalog" / "schemas"
            for schema in schema_source.glob("*.schema.json"):
                shutil.copy2(schema, root / "catalog" / "schemas" / schema.name)
            source_file = root / "agents" / "agents" / "tools" / "sample.md"
            source_file.parent.mkdir(parents=True)
            source_file.write_text("# Sample agent\n", encoding="utf-8")
            source = {
                "id": "agents/tools/sample", "type": "agents", "name": "sample", "path": "agents/agents/tools/sample.md",
                "primary_file": "agents/agents/tools/sample.md", "description": "Sample", "metadata": {"name": "sample", "description": "Sample"},
                "files": ["agents/agents/tools/sample.md"], "content_hash": "0" * 64, "source_repository": None,
                "license": None, "provenance": "top_level_collection",
            }
            (inventory_dir / "CORRECTED_INVENTORY.json").write_text(json.dumps({"status": "verified_lower_bound", "verified_component_count": 1, "verified_components": [source], "unverified_candidates": [{}]}), encoding="utf-8")
            first = build(root)
            catalog_path = root / "catalog" / "catalog.json"
            components_path = root / "catalog" / "components" / "agents.json"
            first_catalog = catalog_path.read_bytes()
            first_records = components_path.read_bytes()
            source_bytes = source_file.read_bytes()
            first_snapshots = sorted(p.name for p in (root / "catalog" / "snapshots").glob("*.json"))
            second = build(root)
            self.assertEqual(first["catalog"], second["catalog"])
            self.assertEqual(first_catalog, catalog_path.read_bytes())
            self.assertEqual(first_records, components_path.read_bytes())
            self.assertEqual(first_snapshots, sorted(p.name for p in (root / "catalog" / "snapshots").glob("*.json")))
            self.assertEqual(source_bytes, source_file.read_bytes())
            self.assertEqual(first["stats"]["component_count"], 1)


if __name__ == "__main__":
    unittest.main()
