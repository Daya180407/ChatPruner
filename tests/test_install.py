"""Tests for install.sh.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALL_SCRIPT = ROOT / "install.sh"
FILES = [
    "SKILL.md",
    "scripts/ledger.py",
    "references/triggers.md",
    "references/anti-patterns.md",
    "references/examples.md",
]


class InstallScriptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.project = self.tmp / "project"
        self.project.mkdir()

    def run_install(self, *args):
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        return self.subprocess_run(*args, env=env)

    def subprocess_run(self, *args, env):
        return subprocess.run(
            ["bash", str(INSTALL_SCRIPT), *args],
            cwd=str(self.project),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def assert_installed(self, dest: Path):
        for rel in FILES:
            target = dest / rel
            self.assertTrue(target.is_file(), f"missing {target}")
        for rel in FILES:
            source = (ROOT / rel).read_text(encoding="utf-8")
            target = (dest / rel).read_text(encoding="utf-8")
            self.assertEqual(source, target, f"content differs: {rel}")

    def test_install_for_each_tool(self):
        cases = [
            ("claude", self.home / ".claude/skills/chatpruner"),
            ("cursor", self.project / ".cursor/skills/chatpruner"),
            ("windsurf", self.home / ".windsurf/skills/chatpruner"),
            ("copilot", self.project / ".github/skills/chatpruner"),
        ]
        for tool, dest in cases:
            with self.subTest(tool=tool):
                result = self.run_install(f"--tool={tool}")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"ChatPruner installed for {tool}", result.stdout)
                self.assert_installed(dest)

    def test_detects_claude_when_tool_is_omitted(self):
        (self.home / ".claude").mkdir()
        result = self.run_install()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("ChatPruner installed for claude", result.stdout)
        self.assert_installed(self.home / ".claude/skills/chatpruner")

    def test_unknown_tool_fails(self):
        result = self.run_install("--tool=vscode")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown tool", result.stderr)

    def test_unknown_argument_fails(self):
        result = self.run_install("--nope")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown argument", result.stderr)

    def test_help_exits_zero(self):
        result = self.run_install("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Usage: install.sh", result.stdout)


if __name__ == "__main__":
    unittest.main()
