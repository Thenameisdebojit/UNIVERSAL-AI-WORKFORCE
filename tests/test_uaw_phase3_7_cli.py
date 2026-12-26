import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from uaw.cli.main import main
from uaw.config import ConfigurationError, DEFAULTS, load_config, redact, validate_config, write_config
from uaw.runtime.environment import doctor


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config_dir = Path(self.tmp.name) / "settings path"
        self.patch = patch.dict(os.environ, {"UAW_CONFIG_DIR": str(self.config_dir)}, clear=False)
        self.patch.start()

    def tearDown(self):
        self.patch.stop(); self.tmp.cleanup()

    def test_precedence_cli_environment_file_defaults(self):
        write_config({**DEFAULTS, "root": "from-file", "log_level": "INFO"})
        with patch.dict(os.environ, {"UAW_ROOT": "from-env"}, clear=False):
            self.assertEqual(load_config()["root"], "from-env")
            self.assertEqual(load_config(cli={"root": "from-cli"})["root"], "from-cli")
        self.assertEqual(load_config()["log_level"], "INFO")

    def test_unknown_keys_are_preserved_and_validation_reports_them(self):
        self.config_dir.mkdir(parents=True)
        path = self.config_dir / "config.json"
        path.write_text(json.dumps({**DEFAULTS, "custom_key": "keep"}), encoding="utf-8")
        result = validate_config(json.loads(path.read_text(encoding="utf-8")))
        self.assertFalse(result["valid"])
        self.assertIn("custom_key", path.read_text(encoding="utf-8"))
        with self.assertRaises(ConfigurationError): load_config()

    def test_secret_keys_and_secret_values_are_redacted(self):
        result = redact({"api_token": "abc", "message": "Authorization: Bearer abc https://u:p@example.test?a=1&token=secret"})
        self.assertEqual(result["api_token"], "<redacted>")
        self.assertNotIn("secret", result["message"])
        self.assertNotIn("Bearer abc", result["message"])

    def test_config_cli_set_validate_and_reset(self):
        stream = io.StringIO()
        with redirect_stdout(stream): self.assertEqual(main(["config", "set", "log_level", "DEBUG", "--json"]), 0)
        self.assertEqual(json.loads(stream.getvalue())["updated"], "log_level")
        with redirect_stdout(io.StringIO()): self.assertEqual(main(["config", "validate", "--json"]), 0)
        with redirect_stdout(stream := io.StringIO()): self.assertEqual(main(["config", "reset", "--json"]), 0)
        self.assertTrue(json.loads(stream.getvalue())["reset"])

    def test_shell_completion_is_available_without_registry_load(self):
        stream = io.StringIO()
        with redirect_stdout(stream): self.assertEqual(main(["completions", "powershell"]), 0)
        self.assertIn("Register-ArgumentCompleter", stream.getvalue())


class DoctorTests(unittest.TestCase):
    def test_doctor_is_read_only_and_reports_structured_checks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repository with spaces"; root.mkdir()
            config = Path(temp) / "config"; config.mkdir()
            with patch.dict(os.environ, {"UAW_CONFIG_DIR": str(config), "UAW_DATABASE_PATH": str(Path(temp) / "inventory.sqlite3")}, clear=False):
                result = doctor(root)
            self.assertIn(result["status"], {"WARNING", "FAIL"})
            self.assertTrue(all({"check_id", "result", "explanation", "remediation"} <= set(item) for item in result["findings"]))
            self.assertFalse((Path(temp) / "inventory.sqlite3").exists())


if __name__ == "__main__": unittest.main()
