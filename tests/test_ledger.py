"""Tests for scripts/ledger.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER_SCRIPT = ROOT / "scripts" / "ledger.py"


def load_ledger_module():
    spec = importlib.util.spec_from_file_location("chatpruner_ledger", LEDGER_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ledger = load_ledger_module()


class LedgerApiTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.path = self.tmp / ".chatpruner" / "ledger.json"

    def test_load_missing_file_returns_empty_dict(self):
        self.assertEqual(ledger.load(self.path), {})

    def test_update_creates_file_and_round_trips(self):
        data = ledger.update("phase", "auth-fix", self.path)
        self.assertEqual(data, {"phase": "auth-fix"})
        self.assertTrue(self.path.is_file())
        self.assertEqual(ledger.load(self.path), {"phase": "auth-fix"})

    def test_update_keeps_existing_keys(self):
        ledger.update("phase", "auth-fix", self.path)
        ledger.update("ledger", ["Task: fix cookie", "Next: run tests"], self.path)
        self.assertEqual(
            ledger.load(self.path),
            {"phase": "auth-fix", "ledger": ["Task: fix cookie", "Next: run tests"]},
        )

    def test_save_rejects_non_dict(self):
        with self.assertRaises(ledger.LedgerError):
            ledger.save(["not", "a", "dict"], self.path)

    def test_update_rejects_empty_key(self):
        with self.assertRaises(ledger.LedgerError):
            ledger.update("", "value", self.path)

    def test_load_rejects_invalid_json(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ledger.LedgerError):
            ledger.load(self.path)

    def test_load_rejects_non_object_json(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("[1, 2]", encoding="utf-8")
        with self.assertRaises(ledger.LedgerError):
            ledger.load(self.path)

    def test_clear_removes_file_but_retains_stable_lock(self):
        ledger.update("phase", "auth-fix", self.path)
        self.assertTrue(ledger.clear(self.path))
        self.assertFalse(self.path.exists())
        self.assertTrue(self.path.with_name(self.path.name + ".lock").is_file())

    def test_invalid_utf8_is_ledger_error(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_bytes(b"\xff")
        with self.assertRaises(ledger.LedgerError):
            ledger.load(self.path)

    def test_failed_serialization_keeps_original_and_no_tmp_files(self):
        ledger.save({"phase": "old"}, self.path)
        with self.assertRaises(ledger.LedgerError):
            ledger.save({"bad": object()}, self.path)
        self.assertEqual(ledger.load(self.path), {"phase": "old"})
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

    def test_clear_missing_file_returns_false(self):
        self.assertFalse(ledger.clear(self.path))


class LedgerCliTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(LEDGER_SCRIPT), *args],
            cwd=str(self.tmp),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_set_show_clear(self):
        result = self.run_cli("set", "phase", "auth-fix")
        self.assertEqual(result.returncode, 0, result.stderr)

        value = json.dumps(["Task: fix cookie", "Next: run tests"])
        result = self.run_cli("set", "ledger", value)
        self.assertEqual(result.returncode, 0, result.stderr)

        result = self.run_cli("show")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {"phase": "auth-fix", "ledger": ["Task: fix cookie", "Next: run tests"]},
        )

        result = self.run_cli("clear")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ledger cleared", result.stdout)

        result = self.run_cli("clear")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no ledger to clear", result.stdout)

    def test_plain_text_value_is_stored_as_string(self):
        result = self.run_cli("set", "phase", "auth-fix")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads((self.tmp / ".chatpruner" / "ledger.json").read_text(encoding="utf-8"))
        self.assertEqual(data, {"phase": "auth-fix"})

    def test_unknown_command_and_bad_args(self):
        self.assertEqual(self.run_cli("nope").returncode, 2)
        self.assertEqual(self.run_cli("show", "extra").returncode, 2)
        self.assertEqual(self.run_cli("clear", "extra").returncode, 2)
        self.assertEqual(self.run_cli("set", "only-key").returncode, 2)
        self.assertEqual(self.run_cli("--help").returncode, 0)


if __name__ == "__main__":
    unittest.main()
