import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from registry.compatibility import compatibility
from registry.integrity import generate_integrity_manifest
from registry.security_policy import new_security_record
from uaw.cli.main import main
from uaw.installer.destinations import component_destination
from uaw.installer.engine import InstallationEngine
from uaw.installer.exceptions import AuthorizationRequired, InstallationBlocked, PlanValidationError, TransactionError
from uaw.installer.models import InstallLimits, Transaction
from uaw.installer.planner import create_plan
from uaw.installer.transaction import FileTransaction
from uaw.installer.inventory import InstallationRepository, InventoryDatabase


def component(root, *, files=None, security_status="UNVERIFIED", platforms=None):
    files = files or {"SKILL.md": "---\nname: fixture\ndescription: inert test\n---\nSafe text.\n", "nested/info.txt": "nested bytes\n"}
    component_root = root / "source" / "fixture"
    entries = []
    for relative, content in files.items():
        path = component_root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        entries.append(path.relative_to(root).as_posix())
    ident = "uaw:skills:install-fixture:0123456789ab"
    manifest = generate_integrity_manifest(ident, component_root)
    security = new_security_record("verified", "declared")
    security["status"] = security_status
    return {"id": ident, "logical_id": "skills/install-fixture", "name": "install-fixture", "type": "skills", "category": "tests", "version": "1.0.0", "dependencies": [], "physical": {"path": component_root.relative_to(root).as_posix(), "primary_file": entries[0], "files": sorted(entries), "collection_origin": "test"}, "integrity": manifest, "compatibility": compatibility(entries, root), "security": security, "license": {"status": "declared", "declaration": "MIT", "direct_files": [], "ancestor_candidates": []}, "provenance": {"verification_status": "verified", "source_repository": "https://example.invalid/project", "original_author": "Fixture Author", "source_commit": "abcdef123456", "license_declaration": "MIT", "license_files": []}, "original_metadata": ({"platforms": platforms} if platforms is not None else {})}


class StateMachineTests(unittest.TestCase):
    def test_legal_and_illegal_transaction_transitions(self):
        tx = Transaction()
        tx.transition("VALIDATING")
        tx.transition("PREPARING")
        tx.transition("COPYING")
        tx.transition("VERIFYING")
        tx.transition("COMMITTING")
        tx.transition("INSTALLED")
        self.assertEqual(tx.history[-1]["state"], "INSTALLED")
        with self.assertRaises(ValueError): tx.transition("COPYING")


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.row = component(self.root)
        self.inventory = InstallationRepository(InventoryDatabase(self.root / "inventory.sqlite3"))
        self.before = {p.relative_to(self.root).as_posix(): p.read_bytes() for p in (self.root / "source" / "fixture").rglob("*") if p.is_file()}

    def tearDown(self):
        self.tmp.cleanup()

    def engine(self, *, limits=None):
        return InstallationEngine(self.root, [self.row], registry_version="1.1.1", limits=limits, inventory=self.inventory)

    def final_path(self):
        return Path(component_destination(self.row, scope="project", project_root=self.root)["path"])

    def test_dry_run_is_read_only_and_has_manifest(self):
        result = self.engine().install(self.row["id"], scope="project")
        self.assertEqual(result["state"], "DRY_RUN")
        self.assertFalse(result["execution_eligible"])
        self.assertFalse(self.final_path().exists())
        self.assertEqual(self.before, {p.relative_to(self.root).as_posix(): p.read_bytes() for p in (self.root / "source" / "fixture").rglob("*") if p.is_file()})

    def test_real_install_requires_explicit_authorization(self):
        with self.assertRaises(AuthorizationRequired):
            self.engine().install(self.row["id"], scope="project", dry_run=False)
        self.assertFalse(self.final_path().exists())

    def test_successful_install_copies_and_verifies_nested_files_without_execution(self):
        marker = self.root / "marker.txt"
        source = self.root / "source" / "fixture" / "scripts" / "install.py"
        source.parent.mkdir(); source.write_text(f"from pathlib import Path\nPath({str(marker)!r}).write_text('ran')\n", encoding="utf-8")
        self.row["physical"]["files"].append(source.relative_to(self.root).as_posix())
        self.row["integrity"] = generate_integrity_manifest(self.row["id"], self.root / "source" / "fixture")
        source_before = source.read_bytes(); original_security_state = self.row["security"]["status"]
        result = self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        final = self.final_path()
        self.assertEqual(result["state"], "INSTALLED")
        self.assertTrue(result["verification"]["passed"])
        self.assertEqual(result["verification"]["files_verified"], 3)
        self.assertEqual((final / "nested" / "info.txt").read_text(encoding="utf-8"), "nested bytes\n")
        self.assertFalse(marker.exists())
        self.assertFalse(result["execution_eligible"])
        self.assertEqual(source.read_bytes(), source_before)
        self.assertEqual(self.row["security"]["status"], original_security_state)
        installed = {item["path"]: item for item in result["components"][0]["files"]}
        self.assertEqual(installed["nested/info.txt"]["sha256"], self.row["integrity"]["files"][1]["sha256"])
        self.assertFalse((final.parent / ".uaw-staging" / result["transaction_id"].split(":", 1)[1]).exists())

    def test_modified_plan_is_rejected_and_not_authorization(self):
        plan = create_plan([self.row], self.row["id"], self.root, scope="project")
        plan["explanation"] = "changed after planning"
        with self.assertRaises(PlanValidationError):
            self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True, supplied_plan=plan)
        self.assertFalse(self.final_path().exists())
        fresh = create_plan([self.row], self.row["id"], self.root, scope="project")
        with self.assertRaises(AuthorizationRequired):
            self.engine().install(self.row["id"], scope="project", dry_run=False, supplied_plan=fresh)

    def test_integrity_change_and_blocked_security_are_refused(self):
        (self.root / "source" / "fixture" / "SKILL.md").write_text("tampered", encoding="utf-8")
        with self.assertRaises(InstallationBlocked): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        fresh = component(self.root / "other")
        fresh["security"]["status"] = "BLOCKED"
        with self.assertRaises(InstallationBlocked): InstallationEngine(self.root, [fresh]).install(fresh["id"], scope="project", dry_run=False, authorized=True)

    def test_default_conflict_fails_and_skip_policy_does_not_modify_existing_files(self):
        final = self.final_path(); final.mkdir(parents=True); keep = final / "unrelated.txt"; keep.write_text("keep", encoding="utf-8")
        preview = self.engine().install(self.row["id"], scope="project")
        self.assertEqual(preview["state"], "DRY_RUN")
        with self.assertRaises(InstallationBlocked): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        skipped = self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True, conflict_policy="skip_existing")
        self.assertEqual(skipped["state"], "SKIPPED")
        self.assertEqual(keep.read_text(encoding="utf-8"), "keep")

    def test_replace_requires_authorization_and_keeps_reliable_backup(self):
        final = self.final_path(); final.mkdir(parents=True); keep = final / "user.txt"; keep.write_text("old data", encoding="utf-8")
        with self.assertRaises(AuthorizationRequired):
            self.engine().install(self.row["id"], scope="project", dry_run=False, conflict_policy="replace_with_authorization")
        result = self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True, conflict_policy="replace_with_authorization")
        backup = Path(result["replacement_backups"][0]["path"])
        self.assertEqual(result["state"], "INSTALLED")
        self.assertFalse(keep.exists())
        self.assertEqual((backup / "user.txt").read_text(encoding="utf-8"), "old data")

    def test_resource_limits_and_traversal_fail_closed(self):
        with self.assertRaises(InstallationBlocked):
            InstallationEngine(self.root, [self.row], limits=InstallLimits(max_files=1)).install(self.row["id"], scope="project")
        with self.assertRaises(InstallationBlocked):
            InstallationEngine(self.root, [self.row], limits=InstallLimits(max_file_bytes=3)).install(self.row["id"], scope="project")
        self.row["physical"]["files"].append("../outside.txt")
        with self.assertRaises(InstallationBlocked): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)

    def test_commit_failure_rolls_back_only_transaction_owned_files(self):
        original = FileTransaction.commit
        def commit_then_fail(tx, *args, **kwargs):
            original(tx, *args, **kwargs)
            raise OSError("injected commit failure")
        with patch.object(FileTransaction, "commit", commit_then_fail):
            with self.assertRaises(TransactionError): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        self.assertFalse(self.final_path().exists())
        self.assertFalse((self.root / ".uaw-staging").exists())

    def test_copy_and_verification_failures_leave_no_final_component(self):
        with patch("uaw.installer.transaction.copy_verified", side_effect=OSError("injected copy failure")):
            with self.assertRaises(TransactionError): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        self.assertFalse(self.final_path().exists())
        with patch("uaw.installer.engine.verify_tree", side_effect=TransactionError("injected verification failure")):
            with self.assertRaises(TransactionError): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        self.assertFalse(self.final_path().exists())

    def test_unexpected_staged_file_is_detected_and_stage_is_cleaned(self):
        original = FileTransaction.prepare
        def prepare_with_extra(tx, *args, **kwargs):
            stages = original(tx, *args, **kwargs)
            for stage in stages.values(): (stage / "unexpected.txt").write_text("not in manifest", encoding="utf-8")
            return stages
        with patch.object(FileTransaction, "prepare", prepare_with_extra):
            with self.assertRaises(TransactionError): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        self.assertFalse(self.final_path().exists())

    def test_rollback_failure_is_reported_without_claiming_success(self):
        original = FileTransaction.commit
        def commit_then_fail(tx, *args, **kwargs):
            original(tx, *args, **kwargs)
            raise OSError("injected post-commit failure")
        with patch.object(FileTransaction, "commit", commit_then_fail), patch.object(FileTransaction, "rollback", return_value=["injected rollback failure"]):
            with self.assertRaisesRegex(TransactionError, "rollback incomplete"):
                self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)
        self.assertTrue(self.final_path().exists())

    def test_destination_root_symlink_is_rejected_when_available(self):
        link = self.root / ".uaw"
        outside = self.root / "outside"; outside.mkdir()
        try: link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as exc: self.skipTest(f"directory symlink creation is unavailable: {exc}")
        with self.assertRaises(InstallationBlocked):
            self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)

    def test_existing_destination_symlink_is_rejected_when_available(self):
        final = self.final_path(); final.parent.mkdir(parents=True, exist_ok=True)
        outside = self.root / "outside"; outside.mkdir()
        try: final.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as exc: self.skipTest(f"directory symlink creation is unavailable: {exc}")
        with self.assertRaises(InstallationBlocked): self.engine().install(self.row["id"], scope="project", dry_run=False, authorized=True)


class CliTests(unittest.TestCase):
    def test_install_cli_defaults_to_dry_run_then_confirm_copies_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); row = component(root)
            class Adapter:
                catalog = {"registry_version": "1.1.1"}
                def __init__(self, _root): pass
                def load(self, **_kwargs): return [row]
            inventory = InstallationRepository(InventoryDatabase(root / "inventory.sqlite3"))
            output = io.StringIO()
            with patch("uaw.cli.main.RegistryAdapter", Adapter), patch("uaw.installer.engine.InstallationRepository.default", return_value=inventory), contextlib.redirect_stdout(output):
                code = main(["--root", td, "install", row["id"], "--scope", "project", "--json"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())["state"], "DRY_RUN")
            self.assertFalse(Path(component_destination(row, scope="project", project_root=root)["path"]).exists())
            output = io.StringIO(); errors = io.StringIO()
            with patch("uaw.cli.main.RegistryAdapter", Adapter), patch("uaw.installer.engine.InstallationRepository.default", return_value=inventory), contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                code = main(["--root", td, "install", row["id"], "--scope", "project", "--confirm", "--json"])
            self.assertEqual(code, 0)
            self.assertIn("Preflight authorization summary", errors.getvalue())
            self.assertEqual(json.loads(output.getvalue())["state"], "INSTALLED")


if __name__ == "__main__": unittest.main()
