import os
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch


class ConfigTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.dict(os.environ))
        os.environ.pop("XDG_CONFIG_HOME", None)

    def read_config(self):
        # The path is computed at import time. Keep each import isolated.
        return runpy.run_module("scripts.helpers.misc")["load_config"]()

    def test_custom_directory(self):
        root = self.home / "custom config"
        os.environ["XDG_CONFIG_HOME"] = str(root)
        (root / "data-vault").mkdir(parents=True)
        (root / "data-vault/config.json").write_text('{"name": "custom"}')
        self.assertEqual(self.read_config(), {"name": "custom"})

    def test_default_directory(self):
        directory = self.home / ".config/data-vault"
        directory.mkdir(parents=True)
        (directory / "config.json").write_text('{"name": "default"}')
        self.assertEqual(self.read_config(), {"name": "default"})
        os.environ["XDG_CONFIG_HOME"] = ""
        self.assertEqual(self.read_config(), {"name": "default"})

    def test_missing_file(self):
        os.environ["XDG_CONFIG_HOME"] = str(self.home / "missing")
        self.assertEqual(self.read_config(), {})
