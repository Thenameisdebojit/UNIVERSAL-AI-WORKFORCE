import copy
import tempfile
import unittest
import contextlib
import io
import json
from unittest.mock import patch
from pathlib import Path

from registry.compatibility import compatibility
from registry.integrity import generate_integrity_manifest
from registry.security_policy import new_security_record
from uaw.installer.component_resolver import ComponentResolver
from uaw.installer.dependency_graph import build_dependency_graph
from uaw.installer.destinations import DestinationError, component_destination, destination_collisions
from uaw.installer.planner import create_plan
from uaw.installer.versions import Version, assess_version, satisfies
from uaw.cli.main import main


def component(root, ident, logical, name, *, version=None, dependencies=None, source=None, platform=None, status="UNVERIFIED"):
    path = root / "agents" / (name + ".md"); path.parent.mkdir(parents=True, exist_ok=True); path.write_text("# inert fixture\n", encoding="utf-8")
    rel = path.relative_to(root).as_posix()
    integrity = generate_integrity_manifest(ident, path.parent, [path.name])
    security = new_security_record("verified", "declared"); security["status"] = status
    return {"id": ident, "logical_id": logical, "name": name, "type": "agents", "category": "tools", "version": version, "dependencies": dependencies or [], "physical": {"path": rel, "primary_file": rel, "files": [rel], "collection_origin": "fixture"}, "integrity": integrity, "compatibility": compatibility([]), "security": security, "license": {"status": "declared", "declaration": "MIT", "direct_files": [], "ancestor_candidates": []}, "provenance": {"verification_status": "verified", "source_repository": source, "original_author": "Fixture", "license_declaration": "MIT"}, "original_metadata": ({"platforms": platform} if platform is not None else {})}


class VersionTests(unittest.TestCase):
    def test_pep440_versions_and_common_specifiers(self):
        self.assertLess(Version.parse("1.0rc1"), Version.parse("1.0"))
        self.assertLess(Version.parse("1.0.dev1"), Version.parse("1.0a1"))
        self.assertTrue(satisfies("1.4.7", ">=1.4,<2"))
        self.assertTrue(satisfies("1.4.7", "==1.4.7"))
        self.assertTrue(satisfies("1.4.7", "<=1.4.7"))
        self.assertTrue(satisfies("1.4.9", "~=1.4"))
        self.assertFalse(satisfies("1.5", "~=1.4.0"))
        self.assertTrue(satisfies("1.2.8", "==1.2.*"))
        self.assertTrue(satisfies("1.9.0", "^1.2.0"))
        self.assertTrue(satisfies("1.2.9", "~1.2.0"))
        self.assertFalse(satisfies("1.3.0", "~1.2.0"))
        self.assertEqual(assess_version(None, ">=1")["status"], "unknown")
        self.assertEqual(assess_version("not-a-version")["status"], "invalid")


class ResolverTests(unittest.TestCase):
    def test_exact_physical_and_logical_ambiguity_explicit_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); first = component(root, "uaw:agents:copy-a", "logical/app", "app", version="1.0.0", source="https://a.invalid")
            second = copy.deepcopy(first); second.update({"id": "uaw:agents:copy-b", "physical": {**first["physical"], "path": "agents/app-copy.md", "primary_file": "agents/app-copy.md"}}); second["provenance"]["source_repository"] = "https://b.invalid"
            # Identical evidence must remain ambiguous until an explicit physical ID is selected.
            resolver = ComponentResolver([first, second], integrity_check=lambda row: True)
            self.assertEqual(resolver.resolve("logical/app")["status"], "ambiguous")
            self.assertEqual(resolver.resolve("uaw:agents:copy-a")["selected"]["component_id"], first["id"])
            chosen = resolver.resolve("logical/app", selected_id=second["id"])
            self.assertEqual(chosen["selected"]["component_id"], second["id"])
            preferred = resolver.resolve("logical/app", source_preference="https://b.invalid")
            self.assertEqual(preferred["selected"]["component_id"], second["id"])

    def test_platform_provenance_integrity_and_security_rank_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); weak = component(root, "uaw:agents:weak", "logical/tool", "tool", version="1.0.0")
            strong = copy.deepcopy(weak); strong.update({"id": "uaw:agents:strong", "physical": {**weak["physical"], "path": "agents/strong.md", "primary_file": "agents/strong.md"}, "version": "1.0.0", "original_metadata": {"platforms": ["windows"]}})
            strong["provenance"]["verification_status"] = "verified"; strong["security"]["status"] = "TRUSTED"
            result = ComponentResolver([weak, strong], integrity_check=lambda row: {"valid": True}).resolve("logical/tool", platform="windows")
            self.assertEqual(result["selected"]["component_id"], strong["id"])
            integrity_ranked = ComponentResolver([weak, strong], integrity_check=lambda row: {"valid": row["id"] == weak["id"]}).resolve("logical/tool")
            self.assertEqual(integrity_ranked["selected"]["component_id"], weak["id"])

    def test_version_constraint_selects_compatible_copy_and_unknown_stays_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); a = component(root, "uaw:agents:a", "logical/lib", "lib", version="1.0.0"); b = copy.deepcopy(a); b.update({"id": "uaw:agents:b", "version": "2.1.0"})
            resolver = ComponentResolver([a, b], integrity_check=lambda row: True)
            result = resolver.resolve("logical/lib", constraint=">=2,<3")
            self.assertEqual(result["selected"]["component_id"], "uaw:agents:b")
            self.assertEqual(resolver.resolve("logical/lib", constraint=">=3")["status"], "not_found")
            multiple = resolver.resolve("logical/lib")
            self.assertEqual(multiple["status"], "ambiguous"); self.assertEqual(multiple["version_status"], "multiple_valid")
            unknown = copy.deepcopy(a); unknown.update({"id": "uaw:agents:unknown", "version": None})
            self.assertEqual(ComponentResolver([unknown], integrity_check=lambda row: True).resolve("logical/lib", constraint=">=1")["selected"]["version"]["status"], "unknown")


class DependencyGraphTests(unittest.TestCase):
    def test_multilevel_optional_platform_edges_and_deduplication(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            app = component(root, "uaw:agents:app", "logical/app", "app", dependencies=[{"target": "logical/lib", "type": "required", "version_constraint": ">=1,<2"}, {"target": "logical/optional", "type": "optional"}, {"target": "logical/lib", "type": "required"}, {"target": "logical/win", "type": "platform", "platforms": ["windows"]}])
            lib = component(root, "uaw:agents:lib", "logical/lib", "lib", version="1.2.0", dependencies=[{"target": "logical/leaf"}])
            leaf = component(root, "uaw:agents:leaf", "logical/leaf", "leaf", version="1.0.0")
            win = component(root, "uaw:agents:win", "logical/win", "win", version="1.0.0")
            optional = component(root, "uaw:agents:optional", "logical/optional", "optional", version="1.0.0")
            rows = [app, lib, leaf, win, optional]; resolver = ComponentResolver(rows, integrity_check=lambda row: True)
            graph = build_dependency_graph(app, resolver, platform="windows")
            self.assertEqual({n["component_id"] for n in graph["nodes"]}, {app["id"], lib["id"], leaf["id"], win["id"]})
            self.assertEqual(len([e for e in graph["edges"] if e["from"] == app["id"] and e["to"] == lib["id"]]), 1)
            self.assertTrue(any(c["category"] == "duplicate_dependency" for c in graph["conflicts"]))
            self.assertTrue(any(w["category"] == "optional_dependency_omitted" for w in graph["warnings"]))
            included = build_dependency_graph(app, resolver, platform="linux", include_optional=True)
            self.assertFalse(any(e["to"] == win["id"] for e in included["edges"]))
            self.assertTrue(any(e["to"] == optional["id"] for e in included["edges"]))

    def test_missing_ambiguous_cycle_and_explicit_conflicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = component(root, "uaw:agents:a", "logical/a", "a", dependencies=[{"target": "logical/b"}, {"target": "logical/missing"}, {"target": "logical/amb"}])
            b = component(root, "uaw:agents:b", "logical/b", "b", dependencies=[{"target": a["id"]}])
            c = component(root, "uaw:agents:c", "logical/amb", "c"); d = copy.deepcopy(c); d.update({"id": "uaw:agents:d", "physical": {**c["physical"], "path": "agents/d.md", "primary_file": "agents/d.md"}})
            rows = [a, b, c, d]; graph = build_dependency_graph(a, ComponentResolver(rows, integrity_check=lambda row: True))
            cats = {x["category"] for x in graph["conflicts"]}
            self.assertIn("dependency_cycle", cats); self.assertIn("missing_dependency", cats); self.assertIn("ambiguous_dependency", cats)

    def test_registry_declared_conflict_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = component(root, "uaw:agents:a", "logical/a", "a", dependencies=[{"target": "logical/b", "conflicts": ["logical/c"]}, {"target": "logical/c"}])
            b = component(root, "uaw:agents:b", "logical/b", "b"); c = component(root, "uaw:agents:c", "logical/c", "c")
            graph = build_dependency_graph(a, ComponentResolver([a, b, c], integrity_check=lambda row: True))
            self.assertIn("declared_component_conflict", {x["category"] for x in graph["conflicts"]})

    def test_duplicate_parent_constraints_report_version_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            app = component(root, "uaw:agents:app", "logical/app", "app", dependencies=[{"target": "logical/lib", "version_constraint": ">=1,<2"}, {"target": "logical/lib", "version_constraint": ">=2,<3"}])
            lib = component(root, "uaw:agents:lib", "logical/lib", "lib", version="1.5.0")
            graph = build_dependency_graph(app, ComponentResolver([app, lib], integrity_check=lambda row: True))
            categories = {x["category"] for x in graph["conflicts"]}
            self.assertIn("duplicate_dependency", categories); self.assertIn("version_conflict", categories)


class PlanTests(unittest.TestCase):
    def test_deterministic_manifest_platform_security_and_non_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); app = component(root, "uaw:agents:app", "logical/app", "app", version="1.0.0", platform=["windows"])
            before = (root / "agents" / "app.md").read_bytes()
            one = create_plan([app], app["id"], root, registry_version="1.1.1", target_platform="windows")
            two = create_plan([app], app["id"], root, registry_version="1.1.1", target_platform="windows")
            self.assertEqual(one["plan_id"], two["plan_id"])
            self.assertEqual(one["compatibility"]["target_status"], "SUPPORTED")
            self.assertFalse(one["authorization"]); self.assertFalse(one["operations"][0]["performed"])
            self.assertEqual(before, (root / "agents" / "app.md").read_bytes())

    def test_declared_platform_mismatch_blocks_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row = component(root, "uaw:agents:app", "logical/app", "app", platform=["windows"])
            plan = create_plan([row], row["id"], root, target_platform="linux")
            self.assertEqual(plan["compatibility"]["target_status"], "INCOMPATIBLE")
            self.assertTrue(any(x["category"] == "platform_incompatible" for x in plan["conflicts"]))

    def test_plan_keeps_equal_physical_candidates_ambiguous(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); first = component(root, "uaw:agents:first", "logical/app", "app", version="1.0.0")
            second = copy.deepcopy(first); second["id"] = "uaw:agents:second"
            result = create_plan([first, second], "logical/app", root)
            self.assertEqual(result["resolution"]["status"], "ambiguous")
            self.assertIn("ambiguous_component", {x["category"] for x in result["conflicts"]})

    def test_destination_traversal_collision_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row = component(root, "uaw:agents:app", "logical/app", "app")
            self.assertEqual(component_destination(row, scope="project", project_root=root)["scope"], "project")
            with self.assertRaises(DestinationError): component_destination(row, override=str(root / ".." / "escape"))
            collisions = destination_collisions([{"path": str(root / "same"), "component_id": "a"}, {"path": str(root / "same"), "component_id": "b"}])
            self.assertEqual(len(collisions), 1)
            with self.assertRaises(DestinationError): component_destination(row, override=str(root / "invalid?name"))
            with self.assertRaises(DestinationError): component_destination(row, override=str(root / "CON"))

    def test_existing_destination_is_a_conflict_and_planner_does_not_create_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row = component(root, "uaw:agents:app", "logical/app", "app")
            destination = component_destination(row, scope="project", project_root=root)["path"]
            self.assertFalse(Path(destination).exists())
            Path(destination).mkdir(parents=True)
            result = create_plan([row], row["id"], root, scope="project")
            self.assertTrue(any(c["category"] == "destination_exists" for c in result["conflicts"]))
            self.assertTrue(Path(destination).is_dir())

    def test_windows_linux_macos_and_integrity_failure_are_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row = component(root, "uaw:agents:app", "logical/app", "app", platform=["windows", "linux", "macos"])
            for target in ("windows", "linux", "macos"):
                plan = create_plan([row], row["id"], root, target_platform=target)
                self.assertEqual(plan["compatibility"]["target_status"], "SUPPORTED")
            (root / row["physical"]["path"]).write_text("tampered", encoding="utf-8")
            plan = create_plan([row], row["id"], root, target_platform="windows")
            self.assertEqual(plan["status"], "blocked")
            self.assertIn("integrity_failure", {x["category"] for x in plan["conflicts"]})

    def test_plan_cli_json_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); row = component(root, "uaw:agents:app", "logical/app", "app", version="1.0.0", platform=["windows"])
            class Adapter:
                catalog = {"registry_version": "1.1.1"}
                def __init__(self, _root): pass
                def load(self, **_kwargs): return [row]
            output = io.StringIO()
            with patch("uaw.cli.main.RegistryAdapter", Adapter), contextlib.redirect_stdout(output):
                code = main(["--root", tmp, "plan", row["id"], "--platform", "windows", "--json"])
            parsed = json.loads(output.getvalue())
            self.assertEqual(code, 0); self.assertEqual(parsed["registry_version"], "1.1.1")
            self.assertTrue(parsed["plan_id"].startswith("uaw-plan:")); self.assertFalse(parsed["authorization"])


if __name__ == "__main__": unittest.main()
