import copy
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from registry.integrity import generate_integrity_manifest
from uaw.installer.engine import InstallationEngine
from uaw.installer.inventory import InstallationRepository, InventoryDatabase
from uaw.installer.updates import UpdateEngine, RollbackEngine, detect_updates
from uaw.installer.updates import MultiUpdateCoordinator
from uaw.installer.updates.backup import BackupManager
from uaw.installer.updates.recovery import UpdateRecovery
from uaw.installer.integrity_verifier import source_tree

from tests.test_uaw_phase3_4 import component


class UpdateFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.old = component(self.root)
        self.repo = InstallationRepository(InventoryDatabase(self.root / "state" / "inventory.sqlite3"))
        result = InstallationEngine(self.root, [self.old], inventory=self.repo).install(self.old["id"], scope="project", dry_run=False, authorized=True)
        self.installation_id = result["installation_ids"][self.old["id"]]
        self.new = copy.deepcopy(self.old)
        self.new["id"] = "uaw:skills:install-fixture:abcdefabcdef"
        self.new["version"] = "2.0.0"
        self.new["physical"]["path"] = "source/fixture-v2"
        source = self.root / "source" / "fixture-v2"
        (source / "nested").mkdir(parents=True)
        (source / "SKILL.md").write_text("new safe skill bytes\n", encoding="utf-8")
        (source / "new.txt").write_text("added\n", encoding="utf-8")
        self.new["physical"]["primary_file"] = "source/fixture-v2/SKILL.md"
        self.new["physical"]["files"] = ["source/fixture-v2/SKILL.md", "source/fixture-v2/new.txt"]
        self.new["integrity"] = generate_integrity_manifest(self.new["id"], source)
        self.records = [self.old, self.new]
        self.updater = UpdateEngine(self.repo, self.records, self.root)

    def tearDown(self): self.tmp.cleanup()

    def test_detection_compares_only_logical_identity_and_known_versions(self):
        result = detect_updates(self.repo, self.records)
        self.assertEqual(result[0]["status"], "UPDATE_AVAILABLE")
        self.assertEqual(result[0]["candidate"]["component_id"], self.new["id"])

    def test_plan_is_deterministic_and_reports_file_changes_without_writes(self):
        first = self.updater.plan(self.installation_id)
        second = self.updater.plan(self.installation_id)
        self.assertEqual(first, second)
        changes = {item["relative_path"]: item["status"] for item in first["file_changes"]}
        self.assertEqual(changes["SKILL.md"], "MODIFIED")
        self.assertEqual(changes["new.txt"], "ADDED")
        self.assertEqual(changes["nested/info.txt"], "REMOVED")
        self.assertFalse(Path(self.repo.get_installation(self.installation_id)["destination_path"], "new.txt").exists())

    def test_dry_run_and_confirmed_update_make_verified_backup(self):
        before = self.repo.get_installation(self.installation_id)
        preview = self.updater.update(self.installation_id)
        self.assertTrue(preview["dry_run"])
        self.assertEqual(before["installed_version"], self.repo.get_installation(self.installation_id)["installed_version"])
        result = self.updater.update(self.installation_id, confirm=True)
        self.assertTrue(result["updated"])
        updated = self.repo.get_installation(self.installation_id)
        self.assertEqual(updated["installed_version"], "2.0.0")
        self.assertTrue(Path(updated["destination_path"], "new.txt").is_file())
        backup = self.repo.backup(result["backup_id"])
        self.assertTrue(self.updater.backups.verify(backup)["valid"])
        from uaw.installer.inventory.verification import verify_installation
        self.assertEqual(verify_installation(self.repo, self.installation_id, persist=False)["status"], "HEALTHY")

    def test_coordinated_update_dry_run_and_confirmed_journal(self):
        coordinator = MultiUpdateCoordinator(self.repo, self.records, self.root)
        preview = coordinator.update_all()
        self.assertTrue(preview["dry_run"])
        self.assertEqual(self.repo.coordinated_history(), [])
        result = coordinator.update_all(confirm=True)
        self.assertTrue(result["updated"])
        row = self.repo.coordinated(result["transaction_id"])
        self.assertEqual(row["transaction_status"], "COMMITTED")
        self.assertEqual(self.repo.get_installation(self.installation_id)["installed_version"], "2.0.0")

    @unittest.skipUnless(importlib.util.find_spec("cryptography"), "optional cryptography package is not installed")
    def test_encrypted_backup_authenticates_and_restores_file_bytes(self):
        lifecycle_id = "uaw-test-encrypted:" + "a" * 32
        self.repo.begin_lifecycle(lifecycle_id, self.installation_id, "update", {"lifecycle_id": lifecycle_id, "transaction_id": lifecycle_id}, old_component_id=self.old["id"], new_component_id=self.new["id"])
        installation = self.repo.get_installation(self.installation_id)
        manager = BackupManager(self.repo, encrypt=True, passphrase="test-only-passphrase")
        backup = manager.create(lifecycle_id, installation)
        result = manager.verify(backup)
        self.assertTrue(result["valid"])
        self.assertTrue(result["encrypted"])
        output = self.root / "restored-encrypted.txt"
        file_row = backup["files"][0]
        manager.restore_file(backup, file_row, output, verified=result)
        original = Path(next(item["absolute_path"] for item in installation["files"] if item["relative_path"] == file_row["relative_path"])).read_bytes()
        self.assertEqual(output.read_bytes(), original)

    def test_manual_rollback_restores_previous_bytes_and_version(self):
        result = self.updater.update(self.installation_id, confirm=True)
        rollback = RollbackEngine(self.repo, self.records, self.root)
        preview = rollback.rollback(self.installation_id)
        self.assertTrue(preview["dry_run"])
        restored = rollback.rollback(self.installation_id, result["backup_id"], confirm=True)
        self.assertTrue(restored["rolled_back"])
        installation = self.repo.get_installation(self.installation_id)
        self.assertEqual(installation["installed_version"], "1.0.0")
        self.assertFalse(Path(installation["destination_path"], "new.txt").exists())
        self.assertEqual((Path(installation["destination_path"]) / "SKILL.md").read_text(encoding="utf-8"), "---\nname: fixture\ndescription: inert test\n---\nSafe text.\n")

    def test_failed_promotion_automatically_restores_old_installation(self):
        from uaw.installer.updates import engine as update_module
        real_replace = update_module.os.replace
        failed = {"value": False}
        def fail_staged_once(source, target):
            if not failed["value"] and ".uaw-update-staging" in Path(source).parts:
                failed["value"] = True
                raise OSError("simulated promotion failure")
            return real_replace(source, target)
        with patch.object(update_module.os, "replace", side_effect=fail_staged_once):
            with self.assertRaises(Exception): self.updater.update(self.installation_id, confirm=True)
        installation = self.repo.get_installation(self.installation_id)
        self.assertEqual(installation["installed_version"], "1.0.0")
        self.assertEqual((Path(installation["destination_path"]) / "SKILL.md").read_text(encoding="utf-8"), "---\nname: fixture\ndescription: inert test\n---\nSafe text.\n")
        from uaw.installer.inventory.verification import verify_installation
        self.assertEqual(verify_installation(self.repo, self.installation_id, persist=False)["status"], "HEALTHY")
        self.assertEqual(self.repo.lifecycles(self.installation_id)[0]["lifecycle_status"], "ROLLED_BACK")

    def test_database_commit_failure_triggers_automatic_restore(self):
        real_commit = self.repo.commit_lifecycle_installation
        calls = {"count": 0}
        def fail_once(*args, **kwargs):
            calls["count"] += 1
            if calls["count"] == 1: raise OSError("simulated inventory commit failure")
            return real_commit(*args, **kwargs)
        with patch.object(self.repo, "commit_lifecycle_installation", side_effect=fail_once):
            with self.assertRaises(Exception): self.updater.update(self.installation_id, confirm=True)
        current = self.repo.get_installation(self.installation_id)
        self.assertEqual(current["installed_version"], "1.0.0")
        from uaw.installer.inventory.verification import verify_installation
        self.assertEqual(verify_installation(self.repo, self.installation_id, persist=False)["status"], "HEALTHY")

    def test_untracked_file_blocks_update_and_is_preserved(self):
        installation = self.repo.get_installation(self.installation_id)
        extra = Path(installation["destination_path"], "user-notes.txt")
        extra.write_text("preserve", encoding="utf-8")
        plan = self.updater.plan(self.installation_id)
        self.assertFalse(plan["eligible"])
        self.assertTrue(any(item["status"] == "CONFLICTED" for item in plan["file_changes"]))
        with self.assertRaises(Exception): self.updater.update(self.installation_id, confirm=True)
        self.assertEqual(extra.read_text(encoding="utf-8"), "preserve")

    def test_changed_registry_source_fails_integrity_before_update(self):
        self.updater.plan(self.installation_id)
        source = self.root / "source" / "fixture-v2" / "SKILL.md"
        source.write_text("source changed after registry manifest\n", encoding="utf-8")
        with self.assertRaises(Exception): self.updater.update(self.installation_id, confirm=True)
        installation = self.repo.get_installation(self.installation_id)
        self.assertEqual(installation["installed_version"], "1.0.0")

    def test_corrupt_backup_is_rejected_for_manual_rollback(self):
        result = self.updater.update(self.installation_id, confirm=True)
        backup = self.repo.backup(result["backup_id"])
        Path(backup["files"][0]["backup_path"]).write_text("tampered", encoding="utf-8")
        manager = RollbackEngine(self.repo, self.records, self.root)
        self.assertFalse(manager.plan(self.installation_id, result["backup_id"])["eligible"])
        with self.assertRaises(Exception): manager.rollback(self.installation_id, result["backup_id"], confirm=True)

    def test_modified_current_files_block_manual_rollback(self):
        result = self.updater.update(self.installation_id, confirm=True)
        installation = self.repo.get_installation(self.installation_id)
        target = Path(installation["destination_path"], "SKILL.md")
        target.write_text("user data", encoding="utf-8")
        manager = RollbackEngine(self.repo, self.records, self.root)
        self.assertFalse(manager.plan(self.installation_id, result["backup_id"])["eligible"])
        with self.assertRaises(Exception): manager.rollback(self.installation_id, result["backup_id"], confirm=True)
        self.assertEqual(target.read_text(encoding="utf-8"), "user data")

    def test_backup_symlink_escape_is_rejected_when_supported(self):
        result = self.updater.update(self.installation_id, confirm=True)
        backup = self.repo.backup(result["backup_id"])
        target = Path(backup["files"][0]["backup_path"])
        outside = self.root / "outside-backup.txt"
        outside.write_text("outside", encoding="utf-8")
        target.unlink()
        try: target.symlink_to(outside)
        except (OSError, NotImplementedError) as exc: self.skipTest(f"symlink creation is unavailable: {exc}")
        self.assertFalse(BackupManager(self.repo).verify(backup)["valid"])

    def test_update_recovery_restores_verified_prior_backup(self):
        installation = self.repo.get_installation(self.installation_id)
        lifecycle_id = "uaw-update:interrupted"
        _, new_files, _ = source_tree(self.root, self.new)
        payload = {"transaction_id": lifecycle_id, "lifecycle_id": lifecycle_id, "installation_id": self.installation_id, "type": "update", "status": "PROMOTING", "new_files": new_files}
        self.repo.begin_lifecycle(lifecycle_id, self.installation_id, "update", payload, old_component_id=self.old["id"], new_component_id=self.new["id"], old_version="1.0.0", new_version="2.0.0")
        backup = BackupManager(self.repo).create(lifecycle_id, installation)
        payload["backup_id"] = backup["backup_id"]
        self.repo.update_lifecycle(lifecycle_id, status="PROMOTING", payload=payload)
        Path(installation["destination_path"], "SKILL.md").write_bytes((self.root / "source" / "fixture-v2" / "SKILL.md").read_bytes())
        result = UpdateRecovery(self.repo, self.records, self.root).reconcile()
        self.assertEqual(result[0]["status"], "ROLLED_BACK_FROM_VERIFIED_BACKUP", result)
        self.assertEqual(self.repo.get_installation(self.installation_id)["installed_version"], "1.0.0")

    def test_unknown_version_is_not_ordered(self):
        with self.repo.database.transaction() as conn:
            conn.execute("UPDATE installations SET installed_version=NULL WHERE installation_id=?", (self.installation_id,))
        result = detect_updates(self.repo, self.records)[0]
        self.assertEqual(result["status"], "VERSION_UNKNOWN")

    def test_older_available_candidate_is_reported_as_downgrade(self):
        with self.repo.database.transaction() as conn:
            conn.execute("UPDATE installations SET installed_version='3.0.0' WHERE installation_id=?", (self.installation_id,))
        self.assertEqual(detect_updates(self.repo, self.records)[0]["status"], "DOWNGRADE_AVAILABLE")

    def test_invalid_candidate_version_is_not_called_up_to_date(self):
        invalid = copy.deepcopy(self.new)
        invalid["version"] = "unreleased"
        result = detect_updates(self.repo, [self.old, invalid])[0]
        self.assertEqual(result["status"], "VERSION_UNKNOWN")

    def test_v1_inventory_migrates_without_losing_installation(self):
        with self.repo.database.transaction() as conn:
            conn.execute("DROP TABLE workflow_states")
            conn.execute("DROP TABLE coordinated_transactions")
            conn.execute("DROP TABLE backup_files")
            conn.execute("DROP TABLE backups")
            conn.execute("DROP TABLE lifecycle_transactions")
            conn.execute("DELETE FROM schema_migrations WHERE version>1")
            conn.execute("PRAGMA user_version=1")
        migrated = InventoryDatabase(self.repo.database.path)
        with migrated.connection() as conn: self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 4)
        self.assertEqual(InstallationRepository(migrated).get_installation(self.installation_id)["installed_version"], "1.0.0")

    def test_ambiguous_same_newest_physical_candidates_are_not_selected(self):
        other = copy.deepcopy(self.new)
        other["id"] = "uaw:skills:install-fixture:bbbbbbbbbbbb"
        other["physical"]["path"] = self.new["physical"]["path"]
        result = detect_updates(self.repo, [self.old, self.new, other])[0]
        self.assertEqual(result["status"], "CONFLICTED")

    def test_update_cli_dry_run_uses_registry_records_and_inventory(self):
        from uaw.cli.main import main
        output = io.StringIO()
        with patch("uaw.cli.main.InstallationRepository.default", return_value=self.repo), \
             patch("uaw.cli.main.RegistryAdapter.load", return_value=self.records), redirect_stdout(output):
            code = main(["--root", str(self.root), "update", self.installation_id, "--json"])
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(output.getvalue())["dry_run"])

    def test_update_all_cli_is_dry_run_and_plan_cli_is_read_only(self):
        from uaw.cli.main import main
        for command in (["update-plan", "--all", "--json"], ["update", "--all", "--json"]):
            output = io.StringIO()
            with patch("uaw.cli.main.InstallationRepository.default", return_value=self.repo), \
                 patch("uaw.cli.main.RegistryAdapter.load", return_value=self.records), redirect_stdout(output):
                code = main(["--root", str(self.root), *command])
            self.assertEqual(code, 0, output.getvalue())
            if command[0] == "update": self.assertTrue(json.loads(output.getvalue())["dry_run"])
        self.assertEqual(self.repo.coordinated_history(), [])

    def test_modified_current_file_blocks_update_without_overwrite(self):
        installation = self.repo.get_installation(self.installation_id)
        target = Path(installation["destination_path"], "SKILL.md")
        target.write_text("user edit\n", encoding="utf-8")
        plan = self.updater.plan(self.installation_id)
        self.assertFalse(plan["eligible"])
        with self.assertRaises(Exception): self.updater.update(self.installation_id, confirm=True)
        self.assertEqual(target.read_text(encoding="utf-8"), "user edit\n")


if __name__ == "__main__": unittest.main()
