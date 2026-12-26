import json
import os
import tempfile
import unittest
import hashlib
from pathlib import Path
from unittest import mock

from registry import __version__
from registry.compatibility import compatibility
from registry.builder import build, recover_transaction
from registry.dependency_resolver import parse_version, resolve_dependencies, satisfies
from registry.integrity import (
    IntegrityError,
    calculate_file_hash,
    calculate_tree_hash,
    compare_integrity_manifests,
    generate_integrity_manifest,
    verify_component_integrity,
)
from registry.migrations import migrate_legacy_record
from registry.security_policy import action_policy, classify_risk, new_security_record, transition_security_status
from registry.schema_validator import SchemaDefinitionError, SchemaValidator
from registry.validator import validate_record


ROOT = Path(__file__).resolve().parents[1]


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "component"
        (self.root / "scripts").mkdir(parents=True)
        (self.root / "config").mkdir()
        (self.root / "README.md").write_text("component", encoding="utf-8")
        (self.root / "scripts" / "run.py").write_bytes(b"print('static only')")
        (self.root / "config" / "settings.json").write_text("{}", encoding="utf-8")
        (self.root / "empty-directory").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def test_complete_tree_hash_and_manifest_are_deterministic(self):
        first = generate_integrity_manifest("uaw:test:sample", self.root, generated_at="fixed")
        second = generate_integrity_manifest("uaw:test:sample", self.root, generated_at="fixed")
        self.assertEqual(first, second)
        self.assertEqual(first["file_count"], 3)
        self.assertEqual(first["tree_hash"], calculate_tree_hash(self.root))
        self.assertEqual(first["files"][0]["sha256"], calculate_file_hash(self.root / first["files"][0]["path"]))

    def test_windows_paths_and_unicode_filenames(self):
        file = self.root / "config" / "données.json"
        file.write_text("{}", encoding="utf-8")
        digest = calculate_tree_hash(self.root, ["config\\données.json"])
        self.assertEqual(len(digest), 64)
        self.assertEqual(generate_integrity_manifest("x", self.root, ["config/données.json"])["file_count"], 1)

    def test_added_removed_modified_and_renamed_files_are_detected(self):
        before = generate_integrity_manifest("x", self.root, generated_at="fixed")
        (self.root / "README.md").write_text("modified", encoding="utf-8")
        (self.root / "config" / "settings.json").unlink()
        (self.root / "scripts" / "run.py").rename(self.root / "scripts" / "renamed.py")
        (self.root / "new.txt").write_text("new", encoding="utf-8")
        after = generate_integrity_manifest("x", self.root, generated_at="fixed")
        changes = compare_integrity_manifests(before, after)
        self.assertEqual(changes["modified"], ["README.md"])
        self.assertEqual(changes["removed"], ["config/settings.json"])
        self.assertEqual(changes["added"], ["new.txt"])
        self.assertEqual(changes["renamed"], [{"from": "scripts/run.py", "to": "scripts/renamed.py"}])
        self.assertTrue(changes["tree_changed"])

    def test_verification_detects_added_file_and_empty_directories_do_not_affect_hash(self):
        original = generate_integrity_manifest("x", self.root)
        (self.root / "elsewhere").mkdir()
        self.assertEqual(original["tree_hash"], calculate_tree_hash(self.root))
        (self.root / "added.txt").write_text("x", encoding="utf-8")
        result = verify_component_integrity(self.root, original)
        self.assertFalse(result["valid"])
        self.assertEqual(result["changes"]["added"], ["added.txt"])

    def test_path_traversal_and_duplicate_normalized_paths_are_rejected(self):
        with self.assertRaises(IntegrityError):
            calculate_tree_hash(self.root, ["../outside.txt"])
        with self.assertRaises(IntegrityError):
            calculate_tree_hash(self.root, ["scripts\\run.py", "scripts/run.py"])

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks unavailable")
    def test_symlink_attack_is_rejected_without_hashing_outside_target(self):
        outside = Path(self.tmp.name) / "outside-secret.txt"
        outside.write_text("outside", encoding="utf-8")
        link = self.root / "link.txt"
        try:
            link.symlink_to(outside)
        except OSError as exc:
            self.skipTest(f"symlink creation not permitted: {exc}")
        with self.assertRaises(IntegrityError):
            calculate_tree_hash(self.root)

    def test_symlink_guard_is_exercised_when_windows_disallows_link_creation(self):
        linked = self.root / "simulated-link.txt"
        original = Path.is_symlink
        with mock.patch.object(Path, "is_symlink", lambda candidate: True if candidate == linked else original(candidate)):
            with self.assertRaises(IntegrityError):
                calculate_tree_hash(self.root, ["simulated-link.txt"])


class SchemaTests(unittest.TestCase):
    def test_supported_json_schema_subset_nested_types_constraints_and_properties(self):
        with tempfile.TemporaryDirectory() as tmp:
            schema_path = Path(tmp) / "fixture.schema.json"
            schema_path.write_text(json.dumps({
                "x-schema-version": "1.0", "type": "object", "required": ["count", "labels", "flag"],
                "properties": {"count": {"type": "integer", "minimum": 1, "maximum": 5}, "ratio": {"type": "number", "minimum": 0, "maximum": 1}, "labels": {"type": "array", "minItems": 1, "items": {"type": "string", "pattern": "^[a-z]+$"}}, "flags": {"type": "array", "maxItems": 2, "uniqueItems": True, "items": {"type": "boolean"}}, "flag": {"type": "boolean"}, "optional": {"type": ["string", "null"]}},
                "additionalProperties": False,
            }), encoding="utf-8")
            validator = SchemaValidator(tmp)
            self.assertEqual(validator.validate({"count": 2, "ratio": 0.5, "labels": ["ok"], "flags": [True, False], "flag": True, "optional": None}, "fixture.schema.json", "1.0"), [])
            errors = validator.validate({"count": True, "ratio": 2.0, "labels": [4], "flags": [True, True, False], "flag": "true", "extra": 1}, "fixture.schema.json", "1.0")
            self.assertTrue({e["keyword"] for e in errors} >= {"type", "additionalProperties", "maximum", "maxItems", "uniqueItems"})

    def test_unsupported_schema_version_and_keyword_are_explicit(self):
        schema_dir = ROOT / "schemas" / "registry"
        validator = SchemaValidator(schema_dir)
        with self.assertRaises(SchemaDefinitionError):
            validator.validate({}, "agents.schema.json", expected_version="99.0")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "bad.json").write_text('{"type":', encoding="utf-8")
            with self.assertRaises(SchemaDefinitionError):
                SchemaValidator(tmp).load("bad.json")

    def test_record_schema_rejects_invalid_enums_nested_types_and_extra_properties(self):
        from test_registry import record
        base = record()
        schema_dir = ROOT / "schemas" / "registry"
        self.assertEqual(validate_record(base, schema_dir), [])
        base["security"]["status"] = "trusted"
        base["security"]["risk"]["matched_rules"] = "none"
        base["unexpected"] = True
        errors = validate_record(base, schema_dir)
        self.assertTrue(any(e["keyword"] == "enum" and e["path"] == "$.security.status" for e in errors))
        self.assertTrue(any(e["keyword"] == "type" for e in errors))
        self.assertTrue(any(e["keyword"] == "additionalProperties" for e in errors))


class SecurityPolicyTests(unittest.TestCase):
    def test_empty_findings_never_trust_and_static_review_is_not_trust(self):
        record = new_security_record("partially_verified", "declared", [])
        self.assertEqual(record["status"], "UNVERIFIED")
        self.assertEqual(record["risk"]["level"], "unknown")
        record["static_analysis_status"] = "complete"
        reviewed = transition_security_status(record, "STATIC_REVIEWED")
        self.assertEqual(reviewed["status"], "STATIC_REVIEWED")
        self.assertFalse(action_policy(reviewed, "executable_activation", integrity_verified=True)["allowed"])

    def test_manual_trust_gates_and_invalid_transitions(self):
        record = new_security_record("partially_verified", "declared")
        record["risk"]["level"] = "low"
        manual = transition_security_status(record, "MANUALLY_REVIEWED", "Reviewed files and declared capabilities", "reviewer-1")
        trusted = transition_security_status(manual, "TRUSTED", "Approved for low-risk activation", "reviewer-1")
        self.assertTrue(action_policy(trusted, "executable_activation", integrity_verified=True)["allowed"])
        with self.assertRaises(ValueError):
            transition_security_status(record, "TRUSTED", "skip review", "reviewer")
        with self.assertRaises(ValueError):
            transition_security_status(new_security_record(), "MANUALLY_REVIEWED", None, None)

    def test_unknown_risk_cannot_be_trusted_or_activate(self):
        record = new_security_record("partially_verified", "declared")
        manual = transition_security_status(record, "MANUALLY_REVIEWED", "reviewed", "reviewer")
        with self.assertRaises(ValueError):
            transition_security_status(manual, "TRUSTED", "approve", "reviewer")
        self.assertFalse(action_policy(manual, "configuration_modification", integrity_verified=True)["allowed"])
        self.assertFalse(action_policy(manual, "executable_activation", integrity_verified=True)["allowed"])

    def test_blocked_and_missing_provenance_or_licence_fail_policy(self):
        blocked = transition_security_status(new_security_record(), "BLOCKED", "malicious behavior", "reviewer")
        self.assertFalse(action_policy(blocked, "discovery")["allowed"])
        self.assertTrue(action_policy(blocked, "inspection")["allowed"])
        manual = transition_security_status(new_security_record(), "MANUALLY_REVIEWED", "review complete", "reviewer")
        with self.assertRaises(ValueError):
            transition_security_status(manual, "TRUSTED", "trust", "reviewer")
        self.assertFalse(action_policy(manual, "inert_file_installation", integrity_verified=True)["allowed"])

    def test_risk_classification_is_transparent(self):
        risk = classify_risk([{"code": "SHELL_EXECUTION", "severity": "HIGH"}, {"code": "NETWORK_OPERATION"}])
        self.assertEqual(risk["level"], "high")
        self.assertEqual(len(risk["matched_rules"]), 2)
        self.assertIn("not proof of safety", risk["limitations"])


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self): self.tmp.cleanup()

    def put(self, path, value):
        target = self.root / Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding="utf-8")
        return path

    def test_valid_structures_for_all_five_platforms_are_partial_not_verified(self):
        files = [
            self.put("plugin/.claude-plugin/plugin.json", '{"name":"fixture"}'),
            self.put("codex/AGENTS.md", "Use safe review practices."),
            self.put("gemini/gemini-extension.json", '{"name":"fixture"}'),
            self.put("opencode/opencode.json", '{}'),
            self.put("cursor/.cursor/rules/rule.mdc", "---\ndescription: fixture\n---\nRule body."),
        ]
        result = compatibility(files, self.root, [{"target": "dep"}], ["python>=3.10"])
        self.assertEqual(set(result), {"claude_code", "openai_codex", "gemini_cli", "opencode", "cursor"})
        self.assertTrue(all(x["status"] == "PARTIALLY_SUPPORTED" for x in result.values()))
        self.assertTrue(all(x["reason"] and x["evidence"] and x["detected_runtime_requirements"] for x in result.values()))

    def test_invalid_configuration_and_misleading_markers(self):
        bad = self.put(".claude-plugin/plugin.json", "not json")
        result = compatibility([bad], self.root)["claude_code"]
        self.assertEqual(result["status"], "INCOMPATIBLE")
        misleading = self.put("README.md", "This mentions Cursor and Gemini.")
        result = compatibility([misleading], self.root)
        self.assertTrue(all(v["status"] == "UNVERIFIED" for v in result.values()))

    def test_marker_without_readable_content_does_not_claim_support(self):
        result = compatibility([".claude-plugin/plugin.json"])["claude_code"]
        self.assertEqual(result["status"], "UNVERIFIED")

    def test_unsafe_paths_are_rejected(self):
        with self.assertRaises(ValueError): compatibility(["../../outside/AGENTS.md"], self.root)


class DependencyTests(unittest.TestCase):
    def row(self, physical, logical, version="1.0.0", dependencies=None):
        return {"id": physical, "logical_id": logical, "version": version, "dependencies": dependencies or []}

    def test_semver_supported_constraint_syntax(self):
        self.assertTrue(satisfies("1.4.2", ">=1.0.0,<2.0.0"))
        self.assertTrue(satisfies("1.4.2", "^1.2.0"))
        self.assertTrue(satisfies("1.2.8", "~1.2.0"))
        self.assertTrue(satisfies("0.0.3", "^0.0.3"))
        self.assertFalse(satisfies("0.0.4", "^0.0.3"))
        self.assertTrue(satisfies("1.2.3", "1.2.3"))
        self.assertFalse(satisfies("2.0.0", "^1.2.0"))
        with self.assertRaises(ValueError): parse_version("1.2")

    def test_required_optional_platform_version_and_ambiguous_resolution(self):
        a = self.row("a-id", "logical/a", dependencies=[
            {"target": "b-id", "version_constraint": ">=2.0.0"},
            {"target": "missing", "type": "optional"},
            {"target": "missing-required"},
            {"target": "logical/c"},
            {"target": "win-only", "platforms": ["windows"]},
        ])
        b = self.row("b-id", "logical/b", "2.1.0")
        c1 = self.row("c1", "logical/c")
        c2 = self.row("c2", "logical/c")
        win = self.row("win-id", "win-only")
        result = resolve_dependencies([a, b, c1, c2, win], platform="linux")
        self.assertEqual(len(result["edges"]), 1)
        self.assertEqual(len(result["optional_missing"]), 1)
        self.assertEqual(len(result["missing"]), 1)
        self.assertEqual(len(result["ambiguous"]), 1)

    def test_version_mismatch_conflicts_duplicate_and_cycles(self):
        a = self.row("a", "a", dependencies=[{"target": "b", "version": "^1.0.0", "conflicts": ["c"]}, {"target": "c"}, {"target": "d", "version": "^2.0.0"}])
        b = self.row("b", "b", "1.0.0")
        c = self.row("c", "c", dependencies=[{"target": "a"}, {"target": "a"}])
        d = self.row("d", "d", "1.0.0")
        result = resolve_dependencies([a, b, c, d])
        self.assertEqual(len(result["incompatible_versions"]), 1)
        self.assertTrue(result["duplicates"])
        self.assertTrue(result["cycles"])
        self.assertTrue(result["conflicts"])

    def test_malformed_dependency_metadata_is_reported(self):
        a = self.row("a", "a", dependencies=[{"target": "b", "type": "unknown"}, {"target": "c", "platforms": 7}, {"target": "d", "version": 2}])
        result = resolve_dependencies([a])
        self.assertEqual(result["invalid"], ["a"])

    def test_deep_graph_is_iterative_and_deterministic(self):
        rows = [self.row(str(i), str(i), dependencies=[{"target": str(i + 1)}] if i < 1199 else []) for i in range(1200)]
        first = resolve_dependencies(rows, roots=["0"])
        second = resolve_dependencies(rows, roots=["0"])
        self.assertEqual(first, second)
        self.assertEqual(len(first["edges"]), 1199)


class MigrationTests(unittest.TestCase):
    def test_legacy_migration_preserves_ids_and_recomputes_tree(self):
        from registry.metadata import physical_id
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); source = root / "agents" / "agents" / "tools" / "old.md"
            source.parent.mkdir(parents=True); source.write_text("legacy", encoding="utf-8")
            relative = source.relative_to(root).as_posix()
            legacy = {"id": physical_id("agents", relative), "logical_id": "agents/tools/old", "type": "agents", "name": "old", "category": "tools", "description": "", "physical": {"path": relative, "primary_file": relative, "files": [relative], "collection_origin": "top_level_collection"}, "provenance": {"verification_status": "unknown", "source_repository": None, "source_path": relative, "original_author": None, "source_commit": None, "license_declaration": None, "license_files": [], "attribution": None, "import_origin": "top_level_collection"}, "license": {"status": "unknown", "declaration": None, "direct_files": [], "ancestor_candidates": []}, "version": None, "dependencies": [], "compatibility": {}, "security": {"status": "unverified", "static_findings": []}, "integrity": {"algorithm": "sha256", "sha256": "0" * 64}, "original_metadata": {}, "discovered_at": "2026-01-01T00:00:00Z", "schema_version": "1.0.0"}
            migrated = migrate_legacy_record(legacy, root)
            self.assertEqual(migrated["id"], legacy["id"])
            self.assertEqual(migrated["logical_id"], legacy["logical_id"])
            self.assertNotEqual(migrated["integrity"]["sha256"], "0" * 64)
            self.assertEqual(validate_record(migrated, ROOT / "schemas" / "registry"), [])


class TransactionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        inventory = self.root / "audit-verification"
        inventory.mkdir()
        source_path = self.root / "agents" / "agents" / "tools" / "sample.md"
        source_path.parent.mkdir(parents=True)
        source_path.write_text("# Agent\n", encoding="utf-8")
        source = {"id": "agents/tools/sample", "type": "agents", "name": "sample", "path": "agents/agents/tools/sample.md", "primary_file": "agents/agents/tools/sample.md", "description": "Sample", "metadata": {"name": "sample", "description": "Sample"}, "files": ["agents/agents/tools/sample.md"], "content_hash": "0" * 64, "source_repository": None, "license": None, "provenance": "top_level_collection"}
        self.inventory_path = inventory / "CORRECTED_INVENTORY.json"
        self.inventory_path.write_text(json.dumps({"status": "verified_lower_bound", "verified_component_count": 1, "verified_components": [source], "unverified_candidates": [{}]}), encoding="utf-8")

    def tearDown(self): self.tmp.cleanup()

    def hashes(self):
        return {p.relative_to(self.root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((self.root / "catalog").rglob("*.json"))}

    def test_transactional_build_is_deterministic_and_keeps_previous_on_snapshot_conflict(self):
        first = build(self.root)
        before = self.hashes()
        second = build(self.root)
        self.assertEqual(first["output_hashes"], second["output_hashes"])
        self.assertEqual(before, self.hashes())
        snapshot = next((self.root / "catalog" / "snapshots").glob(f"{__version__}-*.json"))
        snapshot.write_text("conflicting historical content", encoding="utf-8")
        corrupted_before = self.hashes()
        with self.assertRaises(FileExistsError): build(self.root)
        self.assertEqual(corrupted_before, self.hashes())

    def test_invalid_inventory_leaves_existing_live_catalog_unchanged(self):
        build(self.root)
        before = self.hashes()
        self.inventory_path.write_text("{bad json", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError): build(self.root)
        self.assertEqual(before, self.hashes())

    def test_staged_write_and_validation_failures_leave_live_catalog_unchanged(self):
        build(self.root)
        before = self.hashes()
        with mock.patch("registry.builder.canonical_json", side_effect=OSError("simulated disk write failure")):
            with self.assertRaises(OSError): build(self.root)
        self.assertEqual(before, self.hashes())
        with mock.patch("registry.builder.validate_catalog_files", return_value=[{"message": "simulated validation failure"}]):
            with self.assertRaises(ValueError): build(self.root)
        self.assertEqual(before, self.hashes())

    def test_commit_failure_restores_previous_catalog(self):
        build(self.root)
        before = self.hashes()
        real_replace = os.replace
        failed = {"once": False}
        def fail_stage_commit(source, destination):
            if Path(destination) == self.root / "catalog" and not failed["once"]:
                failed["once"] = True
                raise OSError("simulated staged rename failure")
            return real_replace(source, destination)
        with mock.patch("registry.builder.os.replace", side_effect=fail_stage_commit):
            with self.assertRaises(OSError): build(self.root)
        self.assertTrue(failed["once"])
        self.assertEqual(before, self.hashes())
        self.assertFalse((self.root / ".registry-build-journal.json").exists())

    def test_recovery_restores_catalog_after_interrupted_old_move(self):
        live = self.root / "catalog"; backup = self.root / ".catalog-rollback-test"
        live.mkdir(); (live / "marker.txt").write_text("previous", encoding="utf-8")
        os.replace(live, backup)
        stage_parent = self.root / ".registry-stage-interrupted"; (stage_parent / "catalog").mkdir(parents=True)
        journal = {"stage": str(stage_parent / "catalog"), "backup": str(backup), "state": "old_moved"}
        (self.root / ".registry-build-journal.json").write_text(json.dumps(journal), encoding="utf-8")
        result = recover_transaction(self.root)
        self.assertTrue(result["recovered"])
        self.assertEqual((live / "marker.txt").read_text(encoding="utf-8"), "previous")
        self.assertFalse(backup.exists())

    def test_existing_schema_files_are_preserved_as_legacy_migration_reference(self):
        old_schema = self.root / "catalog" / "schemas" / "component.schema.json"
        old_schema.parent.mkdir(parents=True)
        old_schema.write_text('{"x-schema-version":"1.1.0","type":"object","required":["id"]}', encoding="utf-8")
        build(self.root)
        preserved = self.root / "catalog" / "schemas" / "legacy-v1.1.0" / "component.schema.json"
        self.assertEqual(preserved.read_text(encoding="utf-8"), '{"x-schema-version":"1.1.0","type":"object","required":["id"]}')

    def test_full_tree_builder_includes_supporting_file_hashes(self):
        skill_root = self.root / "skills" / "category" / "sample"
        support = skill_root / "references" / "guide.md"
        support.parent.mkdir(parents=True)
        (skill_root / "SKILL.md").write_text("---\nname: sample\ndescription: Sample skill\n---\n", encoding="utf-8")
        support.write_text("initial", encoding="utf-8")
        script = skill_root / "scripts" / "install.py"
        script.parent.mkdir()
        marker = self.root / "script-was-executed.txt"
        script.write_text(f"from pathlib import Path\nPath({str(marker)!r}).write_text('executed')\n", encoding="utf-8")
        inventory = json.loads(self.inventory_path.read_text(encoding="utf-8"))
        inventory["verified_components"].append({"id": "skills/category/sample", "type": "skills", "name": "sample", "path": "skills/category/sample", "primary_file": "skills/category/sample/SKILL.md", "description": "Sample skill", "metadata": {"name": "sample", "description": "Sample skill"}, "files": ["skills/category/sample/SKILL.md", "skills/category/sample/references/guide.md", "skills/category/sample/scripts/install.py"], "content_hash": "0" * 64, "source_repository": None, "license": None, "provenance": "top_level_collection"})
        inventory["verified_component_count"] = 2
        self.inventory_path.write_text(json.dumps(inventory), encoding="utf-8")
        result = build(self.root)
        row = json.loads((self.root / "catalog" / "components" / "skills.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(row["integrity"]["file_count"], 3)
        self.assertFalse(marker.exists())
        before_hash = row["integrity"]["tree_hash"]
        support.write_text("changed", encoding="utf-8")
        with self.assertRaises(FileExistsError): build(self.root)
        current = json.loads((self.root / "catalog" / "components" / "skills.json").read_text(encoding="utf-8"))[0]
        self.assertEqual(current["integrity"]["tree_hash"], before_hash)
        self.assertEqual(result["stats"]["component_count"], 2)


if __name__ == "__main__":
    unittest.main()
