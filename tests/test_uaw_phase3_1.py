import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from registry.builder import build
from registry.metadata import physical_id
from registry.security_policy import new_security_record
from uaw.cli.main import main
from uaw.installer.planner import plan
from uaw.registry.adapter import RegistryAdapter, RegistryError
from uaw.registry.discovery import search, statistics
from uaw.runtime.environment import doctor


REPO = Path(__file__).resolve().parents[1]


def fixture(root: Path, *, dependencies=None, security=None, license_status="declared"):
    (root / "catalog" / "schemas").mkdir(parents=True)
    for path in (REPO / "catalog" / "schemas").glob("*.schema.json"):
        shutil.copy2(path, root / "catalog" / "schemas" / path.name)
    source = root / "agents" / "agents" / "tools" / "sample.md"
    source.parent.mkdir(parents=True)
    source.write_text("# Sample agent\n", encoding="utf-8")
    row = {"id": "agents/tools/sample", "type": "agents", "name": "sample", "path": "agents/agents/tools/sample.md", "primary_file": "agents/agents/tools/sample.md", "description": "Python React specialist", "metadata": {"name": "sample", "description": "Python React specialist", "author": "Ada"}, "files": ["agents/agents/tools/sample.md"], "content_hash": "0" * 64, "source_repository": "https://example.invalid/sample", "license": "MIT", "provenance": "fixture"}
    if dependencies is not None: row["metadata"]["dependencies"] = dependencies
    inventory = {"status": "verified_lower_bound", "verified_component_count": 1, "verified_components": [row], "unverified_candidates": []}
    inventory_dir = root / "audit-verification"; inventory_dir.mkdir()
    (inventory_dir / "CORRECTED_INVENTORY.json").write_text(json.dumps(inventory), encoding="utf-8")
    build(root)
    catalog_path = root / "catalog" / "catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    records_path = root / "catalog" / "components" / "agents.json"
    records = json.loads(records_path.read_text(encoding="utf-8"))
    if security is not None or license_status != "declared":
        record = records[0]
        if security is not None: record["security"] = security
        record["license"]["status"] = license_status
        records_path.write_text(json.dumps(records), encoding="utf-8")
    return root


class UawPhase31Tests(unittest.TestCase):
    def test_adapter_loads_fixture_and_preserves_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp)); adapter = RegistryAdapter(root); rows = adapter.load()
            self.assertEqual(rows[0]["id"], physical_id("agents", "agents/agents/tools/sample.md"))
            self.assertEqual(adapter.catalog["component_count"], 1)

    def test_missing_registry_and_invalid_json_are_diagnostic(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RegistryError): RegistryAdapter(tmp).load()
            (Path(tmp) / "catalog").mkdir()
            (Path(tmp) / "catalog" / "catalog.json").write_text("{bad", encoding="utf-8")
            with self.assertRaises(RegistryError) as caught: RegistryAdapter(tmp).load()
            self.assertIn("Cannot read", str(caught.exception))

    def test_snapshot_integrity_detects_modified_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp)); path = root / "catalog" / "components" / "agents.json"
            path.write_text(path.read_text(encoding="utf-8") + " ", encoding="utf-8")
            with self.assertRaises(RegistryError) as caught: RegistryAdapter(root).load()
            self.assertTrue(any("hash differs" in d.get("error", "") for d in caught.exception.diagnostics))

    def test_snapshot_integrity_detects_unlisted_generated_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp)); (root / "catalog" / "unexpected.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(RegistryError) as caught: RegistryAdapter(root).load()
            self.assertTrue(any("not listed in snapshot" in d.get("error", "") for d in caught.exception.diagnostics))

    def test_duplicate_id_and_category_mismatch_are_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp)); path = root / "catalog" / "components" / "agents.json"
            row = json.loads(path.read_text(encoding="utf-8"))[0]; row["category"] = "wrong"
            path.write_text(json.dumps([row, row]), encoding="utf-8")
            with self.assertRaises(RegistryError) as caught: RegistryAdapter(root).load(verify_snapshot=False)
            messages = " ".join(str(d) for d in caught.exception.diagnostics)
            self.assertIn("duplicate component ID", messages); self.assertIn("expected", messages)

    def test_search_filters_pagination_and_stats_use_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = RegistryAdapter(fixture(Path(tmp))).load()
            self.assertEqual(len(search(rows, "react", category="tools", author="Ada")), 1)
            self.assertEqual(len(search(rows, "Ada")), 1)
            self.assertEqual(len(search(rows, "absent")), 0)
            self.assertEqual(statistics(rows)["total_components"], 1)
            self.assertEqual(statistics(rows)["categories"], {"agents": 1})

    def test_dry_run_detects_missing_dependency_and_never_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp), dependencies=[{"target": "skills/missing"}]); rows = RegistryAdapter(root).load()
            before = (root / "catalog" / "components" / "agents.json").read_bytes()
            result = plan(rows, rows[0]["id"], root)
            self.assertTrue(result["dry_run"]); self.assertEqual(result["dependencies"]["missing"][0]["target"], "skills/missing")
            self.assertFalse(result["eligible_for_inert_file_installation"]); self.assertEqual(result["actions_performed"], [])
            self.assertEqual(before, (root / "catalog" / "components" / "agents.json").read_bytes())

    def test_unverified_and_uncertain_compatibility_are_not_eligible(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp), license_status="unknown"); rows = RegistryAdapter(root).load(verify_snapshot=False)
            result = plan(rows, rows[0]["id"], root, platform="cursor")
            self.assertEqual(rows[0]["security"]["status"], "UNVERIFIED")
            self.assertFalse(result["eligible_for_execution"]); self.assertFalse(result["eligible_for_inert_file_installation"])
            self.assertIn("platform compatibility is UNVERIFIED", result["blockers"])

    def test_blocked_components_are_excluded_from_discovery_and_listing(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = new_security_record(); state["status"] = "BLOCKED"
            root = fixture(Path(tmp), security=state); rows = RegistryAdapter(root).load(verify_snapshot=False)
            self.assertEqual(search(rows, "sample"), [])
            from uaw.registry.discovery import list_categories
            self.assertEqual(list_categories(rows), [])

    def test_json_output_and_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = fixture(Path(tmp)); output = io.StringIO()
            with contextlib.redirect_stdout(output): code = main(["--root", tmp, "stats", "--json"])
            self.assertEqual(code, 0); self.assertEqual(json.loads(output.getvalue())["total_components"], 1)
            with contextlib.redirect_stdout(io.StringIO()): code = main(["--root", tmp, "info", "missing"])
            self.assertEqual(code, 1)
            output = io.StringIO()
            with contextlib.redirect_stdout(output): code = main(["--root", tmp, "install", "agents/tools/sample", "--scope", "project"])
            self.assertEqual(code, 0); self.assertIn("State: DRY_RUN", output.getvalue())
            self.assertFalse((Path(tmp) / ".uaw").exists())

    def test_doctor_is_diagnostic(self):
        with tempfile.TemporaryDirectory() as tmp:
            before = sorted(str(p.relative_to(tmp)) for p in Path(tmp).rglob("*"))
            result = doctor(tmp)
            after = sorted(str(p.relative_to(tmp)) for p in Path(tmp).rglob("*"))
            self.assertIn("python", result); self.assertIn("sqlite", result); self.assertEqual(before, after)


if __name__ == "__main__": unittest.main()
