"""Tests for scripts/lint_skill.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINT_SCRIPT = ROOT / "scripts" / "lint_skill.py"

VALID_SKILL = """---
name: demo-skill
description: A demo skill description that is long enough to trigger reliably.
---

## Warmup

Read the task before you act.

## Rule 1: Task-Shift Detection

Detect when the task changes.

## Rule 2: Minimal-Context Rule

Read only what the task needs.

## Rule 3: Silent Ledger

Record progress in a small ledger.

## Rule 4: Phase Handoff

Hand off with a short summary.

## Safety Override

Safety always wins.
"""


def load_lint_module():
    spec = importlib.util.spec_from_file_location("chatpruner_lint_skill", LINT_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


lint_skill = load_lint_module()


class LintSkillTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.path = self.tmp / "SKILL.md"

    def lint_text(self, text):
        self.path.write_text(text, encoding="utf-8")
        return lint_skill.lint(self.path)

    def assert_error(self, errors, needle):
        self.assertTrue(
            any(needle in msg for msg in errors),
            f"expected an error containing {needle!r}, got {errors!r}",
        )

    def test_valid_skill_has_no_errors(self):
        errors, warnings, notes = self.lint_text(VALID_SKILL)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertIn("headings", notes[0])

    def test_missing_frontmatter(self):
        text = VALID_SKILL.split("---\n", 2)[2]
        errors, _, _ = self.lint_text(text)
        self.assert_error(errors, "frontmatter")

    def test_bad_name(self):
        text = VALID_SKILL.replace("name: demo-skill", "name: Demo_Skill")
        errors, _, _ = self.lint_text(text)
        self.assert_error(errors, "must be lowercase letters, digits and hyphens")

    def test_emoji_is_rejected(self):
        line = "\nSome text \U0001F600 here.\n"
        text = VALID_SKILL.replace("Safety always wins.", "Safety always wins." + line)
        errors, _, _ = self.lint_text(text)
        self.assert_error(errors, "emoji is not allowed")

    def test_todo_placeholder_is_rejected(self):
        text = VALID_SKILL.replace("Read the task before you act.", "TODO: write warmup.")
        errors, _, _ = self.lint_text(text)
        self.assert_error(errors, "placeholder 'TODO'")

    def test_duplicate_heading(self):
        text = VALID_SKILL + "\n## Warmup\n\nSecond warmup.\n"
        errors, _, _ = self.lint_text(text)
        self.assert_error(errors, "duplicate heading")

    def test_missing_required_section(self):
        text = VALID_SKILL.split("## Safety Override")[0]
        errors, _, _ = self.lint_text(text)
        self.assert_error(errors, "missing required heading")


if __name__ == "__main__":
    unittest.main()
