import json
import unittest
from pathlib import Path

from click.testing import CliRunner

from scripts.data_gov.diff.diff import main


class DiffTest(unittest.TestCase):
    def test_compare_by_id(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("old.jsonl").write_text('{"id": 1}\n\n{"id": 2, "name": "old"}\n')
            Path("new.jsonl").write_text('{"id": 2, "name": "new"}\n{"id": 3}\n')

            result = runner.invoke(main, ["old.jsonl", "new.jsonl"])

            self.assertEqual(result.exit_code, 0, result.exception)
            self.assertEqual(json.loads(Path("old.only_id.jsonl").read_text()), {"id": 1})
            self.assertEqual(json.loads(Path("new.only_id.jsonl").read_text()), {"id": 3})

    def test_compare_by_name(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("old.jsonl").write_text('{"name": "shared"}\n')
            Path("new.jsonl").write_text('{"name": "shared"}\n{"name": "added"}\n')

            result = runner.invoke(main, ["-c", "name", "old.jsonl", "new.jsonl"])

            self.assertEqual(result.exit_code, 0, result.exception)
            self.assertEqual(Path("old.only_name.jsonl").read_text(), "")
            self.assertEqual(json.loads(Path("new.only_name.jsonl").read_text()), {"name": "added"})
