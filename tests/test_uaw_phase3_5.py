import concurrent.futures
import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from uaw.installer.engine import InstallationEngine
from uaw.installer.exceptions import InstallationConflict, TransactionError
from uaw.installer.inventory import InstallationRepository, InventoryDatabase
from uaw.installer.inventory.models import ownership_manifest
from uaw.installer.inventory.recovery import RecoveryManager, find_orphans
from uaw.installer.inventory.tracking import build_pending_install
from uaw.installer.inventory.uninstaller import Uninstaller
from uaw.installer.inventory.verification import verify_all, verify_installation
from uaw.installer.planner import create_plan
from uaw.installer.integrity_verifier import source_tree
from uaw.installer.destinations import component_destination
from uaw.cli.main import main

from tests.test_uaw_phase3_4 import component


class InventoryFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.row = component(self.root)
        self.repo = InstallationRepository(InventoryDatabase(self.root / "state" / "inventory.sqlite3"))
        self.engine = InstallationEngine(self.root, [self.row], registry_version="1.1.1", inventory=self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def install(self, scope="project"):
        result = self.engine.install(self.row["id"], scope=scope, dry_run=False, authorized=True)
        ident = result["installation_ids"][self.row["id"]]
        return result, ident, self.repo.get_installation(ident)


class DatabaseTests(InventoryFixture):
    def test_schema_migration_foreign_keys_and_indexes(self):
        with self.repo.database.connection() as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertEqual(conn.execute("PRAGMA foreign_keys").fetchone()[0], 1)
            self.assertTrue(conn.execute("SELECT name FROM sqlite_master WHERE type='index' AND name='idx_files_absolute_path'").fetchone())
            self.assertEqual(conn.execute("SELECT count(*) FROM schema_migrations").fetchone()[0], 4)
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO transaction_events(transaction_id,event_type,event_details,created_at) VALUES('missing','X','{}','now')")

    def test_multiple_installs_of_same_component_keep_distinct_destinations(self):
        first, first_id, _ = self.install("project")
        second, second_id, _ = self.install("workspace")
        rows = self.repo.list_installations(search=self.row["id"])
        self.assertNotEqual(first_id, second_id)
        self.assertNotEqual(first["destinations"][self.row["id"]], second["destinations"][self.row["id"]])
        self.assertEqual(len(rows), 2)

    def test_concurrent_transaction_writers_use_sqlite_locking(self):
        def write(index):
            transaction_id = f"uaw-test:{index}"
            payload = {"transaction_id": transaction_id, "transaction_type": "install", "component_id": self.row["id"], "installations": []}
            self.repo.begin_install(transaction_id, payload)
            self.repo.finish_failed(transaction_id, "test")
            return self.repo.transaction(transaction_id)["transaction_status"]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(list(pool.map(write, range(8))), ["FAILED"] * 8)


class TrackingTests(InventoryFixture):
    def test_successful_install_records_all_file_ownership_and_history(self):
        result, ident, row = self.install()
        self.assertEqual(row["installation_status"], "ACTIVE")
        self.assertEqual(row["transaction_id"], result["transaction_id"])
        self.assertEqual(row["manifest_hash"], ownership_manifest(row, row["files"]))
        self.assertEqual({item["relative_path"] for item in row["files"]}, {"SKILL.md", "nested/info.txt"})
        self.assertTrue(all(len(item["sha256"]) == 64 for item in row["files"]))
        history = self.repo.history()
        self.assertEqual(history[0]["transaction_status"], "COMPLETED")
        self.assertTrue(self.repo.events(result["transaction_id"]))

    def test_database_failure_after_filesystem_commit_rolls_back_and_is_not_success(self):
        final = Path(component_destination(self.row, scope="project", project_root=self.root)["path"])
        with patch.object(self.repo, "complete_install", side_effect=OSError("database unavailable")):
            with self.assertRaises(TransactionError): self.engine.install(self.row["id"], scope="project", dry_run=False, authorized=True)
        self.assertFalse(final.exists())
        self.assertEqual(self.repo.list_installations(), [])
        history = self.repo.history()
        self.assertEqual(history[0]["transaction_status"], "FAILED")

    def test_pending_install_recovery_records_only_a_fully_verified_tree(self):
        plan = create_plan([self.row], self.row["id"], self.root, scope="project", registry_version="1.1.1")
        root, files, _ = source_tree(self.root, self.row)
        destination = component_destination(self.row, scope="project", project_root=self.root)
        destinations = {self.row["id"]: {**destination, "path": Path(destination["path"]), "base": Path(destination["base"])}}
        source_data = {self.row["id"]: {"root": root, "files": files}}
        transaction_id = "uaw-txn:recover-install-123"
        payload = build_pending_install(transaction_id, plan=plan, records=[self.row], source_data=source_data, destinations=destinations, actions={self.row["id"]: "INSTALL"}, target_platform=None)
        self.repo.begin_install(transaction_id, payload)
        for item in payload["installations"][0]["files"]:
            target = Path(item["absolute_path"]); target.parent.mkdir(parents=True, exist_ok=True)
            relative = Path(*Path(item["relative_path"]).parts)
            target.write_bytes((root / relative).read_bytes())
        result = RecoveryManager(self.repo).reconcile()
        self.assertEqual(result[0]["status"], "RECONCILED_INSTALLED")
        self.assertEqual(len(self.repo.list_installations()), 1)

    def test_incomplete_pending_install_is_preserved_and_reported_as_orphan(self):
        txid = "uaw-txn:pending-no-files"
        payload = {"transaction_id": txid, "transaction_type": "install", "component_id": self.row["id"], "installations": []}
        self.repo.begin_install(txid, payload)
        result = RecoveryManager(self.repo).reconcile()
        self.assertEqual(result[0]["status"], "RECOVERY_REQUIRED")
        self.assertEqual(find_orphans(self.repo)["pending_transactions"], [])
        self.assertTrue(self.repo.journal_files())


class VerificationAndUninstallTests(InventoryFixture):
    def test_healthy_modified_missing_and_untracked_are_distinguished(self):
        _, ident, row = self.install()
        root = Path(row["destination_path"])
        (root / "SKILL.md").write_text("modified", encoding="utf-8")
        (root / "nested" / "info.txt").unlink()
        (root / "user-data.txt").write_text("preserve", encoding="utf-8")
        result = verify_installation(self.repo, ident)
        self.assertEqual(result["status"], "PARTIAL")
        states = {item["relative_path"]: item["status"] for item in result["files"]}
        self.assertEqual(states["SKILL.md"], "MODIFIED")
        self.assertEqual(states["nested/info.txt"], "MISSING")
        self.assertEqual(result["untracked_files"][0]["path"], "user-data.txt")

    def test_uninstall_dry_run_is_non_destructive_then_confirm_removes_owned_files(self):
        _, ident, row = self.install()
        destination = Path(row["destination_path"])
        extra = destination / "user-notes.txt"; extra.write_text("keep", encoding="utf-8")
        manager = Uninstaller(self.repo)
        preview = manager.uninstall(ident)
        self.assertTrue(preview["dry_run"])
        self.assertTrue((destination / "SKILL.md").exists())
        self.assertTrue(preview["eligible"])
        result = manager.uninstall(ident, confirm=True)
        self.assertEqual(result["installation"]["installation_status"], "UNINSTALLED")
        self.assertFalse((destination / "SKILL.md").exists())
        self.assertTrue(extra.exists())
        self.assertTrue(destination.exists(), "installation destination directories are retained without directory ownership records")
        self.assertEqual(result["untracked_files"][0]["path"], "user-notes.txt")
        self.assertEqual(self.repo.history()[0]["transaction_type"], "uninstall")

    def test_modified_file_is_preserved_while_intact_files_are_removed(self):
        _, ident, row = self.install()
        destination = Path(row["destination_path"])
        modified = destination / "SKILL.md"; modified.write_text("user edit", encoding="utf-8")
        result = Uninstaller(self.repo).uninstall(ident, confirm=True)
        self.assertTrue(modified.exists())
        self.assertEqual(modified.read_text(encoding="utf-8"), "user edit")
        self.assertFalse((destination / "nested" / "info.txt").exists())
        self.assertEqual(result["installation"]["installation_status"], "PARTIAL_UNINSTALL")
        with self.assertRaises(InstallationConflict): Uninstaller(self.repo).uninstall(ident, confirm=True)

    def test_missing_files_are_not_recreated_and_repeat_uninstall_is_safe(self):
        _, ident, row = self.install()
        destination = Path(row["destination_path"])
        (destination / "nested" / "info.txt").unlink()
        result = Uninstaller(self.repo).uninstall(ident, confirm=True)
        self.assertEqual(result["installation"]["installation_status"], "UNINSTALLED")
        self.assertFalse((destination / "nested" / "info.txt").exists())
        again = Uninstaller(self.repo).uninstall(ident, confirm=True)
        self.assertTrue(again.get("idempotent"))

    def test_interrupted_quarantine_is_left_journaled_for_recovery(self):
        _, ident, row = self.install()
        real_unlink = Path.unlink
        def fail_quarantine_unlink(path, *args, **kwargs):
            if ".uaw-uninstalling" in path.parts and path.is_file():
                raise PermissionError("simulated unlink interruption")
            return real_unlink(path, *args, **kwargs)
        with patch.object(Path, "unlink", fail_quarantine_unlink):
            with self.assertRaises(InstallationConflict):
                Uninstaller(self.repo).uninstall(ident, confirm=True)
        pending = self.repo.pending_transactions()
        self.assertEqual(len(pending), 1)
        recovered = RecoveryManager(self.repo).reconcile()
        self.assertEqual(recovered[0]["status"], "RECONCILED_UNINSTALLED")
        self.assertEqual(self.repo.get_installation(ident)["installation_status"], "UNINSTALLED")

    def test_tampered_database_path_is_refused_and_file_is_preserved(self):
        _, ident, row = self.install()
        original = Path(row["files"][0]["absolute_path"])
        with self.repo.database.transaction() as conn:
            conn.execute("UPDATE installed_files SET absolute_path=? WHERE installation_id=? AND relative_path=?", (str(self.root / "outside.txt"), ident, "SKILL.md"))
        check = verify_installation(self.repo, ident, persist=False)
        self.assertEqual(check["status"], "CONFLICTED")
        with self.assertRaises(InstallationConflict): Uninstaller(self.repo).uninstall(ident, confirm=True)
        self.assertTrue(original.exists())

    def test_symlink_escape_is_refused_when_platform_allows_creation(self):
        _, ident, row = self.install()
        destination = Path(row["destination_path"])
        tracked = destination / "SKILL.md"
        outside = self.root / "outside.txt"
        outside.write_text("keep me", encoding="utf-8")
        tracked.unlink()
        try:
            tracked.symlink_to(outside)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"file symlink creation is unavailable: {exc}")
        result = verify_installation(self.repo, ident, persist=False)
        self.assertEqual(result["status"], "UNVERIFIABLE")
        with self.assertRaises(InstallationConflict):
            Uninstaller(self.repo).uninstall(ident, confirm=True)
        self.assertEqual(outside.read_text(encoding="utf-8"), "keep me")

    def test_shared_file_claim_is_never_uninstalled(self):
        _, ident, row = self.install()
        file = row["files"][0]
        other_id = "uaw-install:shared-owner"
        other = {**row, "installation_id": other_id, "component_id": "uaw:skills:second-owner", "transaction_id": "uaw-test:shared", "destination_path": row["destination_path"]}
        manifest_hash = ownership_manifest(other, [file])
        with self.repo.database.transaction() as conn:
            conn.execute("INSERT INTO transactions(transaction_id,transaction_type,transaction_status,component_id,started_at,recovery_status,payload_json) VALUES('uaw-test:shared','install','COMPLETED','uaw:skills:second-owner','now','NOT_REQUIRED','{}')")
            conn.execute("""INSERT INTO installations(installation_id,component_id,component_name,destination_path,installation_scope,transaction_id,installation_status,manifest_hash,destination_created,provenance_json,installed_at,updated_at)
                VALUES(?,?,?,?,?,'uaw-test:shared','ACTIVE',?,1,'{}','now','now')""", (other_id, other["component_id"], "second-owner", row["destination_path"], "project", manifest_hash))
            conn.execute("INSERT INTO installed_files(installation_id,relative_path,absolute_path,file_size,sha256,file_status,installed_at) VALUES(?,?,?,?,?,'HEALTHY','now')", (other_id, file["relative_path"], file["absolute_path"], file["file_size"], file["sha256"]))
        check = verify_installation(self.repo, ident, persist=False)
        self.assertEqual(check["status"], "CONFLICTED")
        with self.assertRaises(InstallationConflict): Uninstaller(self.repo).uninstall(ident, confirm=True)
        self.assertTrue(Path(file["absolute_path"]).exists())


class InventoryCliTests(InventoryFixture):
    def test_inventory_commands_work_without_loading_registry(self):
        _, ident, row = self.install()
        outputs = []
        with patch.object(InstallationRepository, "default", return_value=self.repo), \
             patch("uaw.cli.main.RegistryAdapter.load", side_effect=AssertionError("registry must not load")):
            for argv in (["list", "--installations", "--json"], ["info", ident, "--json"], ["locate", ident, "--json"], ["verify", ident, "--json"], ["uninstall", ident, "--json"]):
                stream = io.StringIO()
                with redirect_stdout(stream): code = main(argv)
                self.assertEqual(code, 0, argv)
                outputs.append(json.loads(stream.getvalue()))
        self.assertEqual(outputs[0]["total"], 1)
        self.assertEqual(outputs[1]["installation_id"], ident)
        self.assertEqual(outputs[2]["destination"], row["destination_path"])
        self.assertEqual(outputs[3]["status"], "HEALTHY")
        self.assertTrue(outputs[4]["dry_run"])
        self.assertTrue(Path(row["destination_path"], "SKILL.md").exists())


if __name__ == "__main__": unittest.main()
