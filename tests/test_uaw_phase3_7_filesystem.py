import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from uaw.installer.destination_validator import _check_existing_components
from uaw.installer.exceptions import DestinationValidationError
from uaw.installer.filesystem import safe_relative, safe_source_path


class FilesystemLinkTests(unittest.TestCase):
    def setUp(self): self.tmp = tempfile.TemporaryDirectory()
    def tearDown(self): self.tmp.cleanup()

    def test_path_traversal_is_rejected(self):
        with self.assertRaises(Exception): safe_relative("../outside.txt")
        with self.assertRaises(Exception): safe_relative("C:/outside.txt")

    def test_file_symlink_is_not_opened_as_component_source(self):
        root = Path(self.tmp.name); outside = root / "outside.txt"; outside.write_text("outside", encoding="utf-8")
        link = root / "source.txt"
        try: link.symlink_to(outside)
        except (OSError, NotImplementedError) as exc: self.skipTest(f"file symlink creation unavailable: {exc}")
        with self.assertRaises(Exception): safe_source_path(root, "source.txt")

    def test_directory_symlink_path_component_is_rejected(self):
        root = Path(self.tmp.name); outside = root / "outside"; outside.mkdir(); (outside / "item.txt").write_text("outside", encoding="utf-8")
        link = root / "linked"
        try: link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as exc: self.skipTest(f"directory symlink creation unavailable: {exc}")
        with self.assertRaises(DestinationValidationError): _check_existing_components(link / "item.txt")

    @unittest.skipUnless(os.name == "nt", "Windows junction semantics are tested on Windows CI")
    def test_windows_junction_is_rejected(self):
        root = Path(self.tmp.name); target = root / "target"; target.mkdir(); junction = root / "junction"
        result = subprocess.run(["cmd.exe", "/c", "mklink", "/J", str(junction), str(target)], capture_output=True, text=True)
        if result.returncode: self.skipTest(f"junction creation unavailable: {result.stderr or result.stdout}")
        try:
            with self.assertRaises(DestinationValidationError): _check_existing_components(junction / "child")
        finally:
            subprocess.run(["cmd.exe", "/c", "rmdir", str(junction)], capture_output=True, text=True)


if __name__ == "__main__": unittest.main()
