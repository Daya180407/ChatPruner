"""Structural checks for the real SKILL.md.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_TEXT = (ROOT / "SKILL.md").read_text(encoding="utf-8")


class SkillTemplateTests(unittest.TestCase):
    def test_rule_1_assumption_placeholder(self):
        self.assertIn("Assuming this is about <task>", SKILL_TEXT)

    def test_rule_4_handoff_placeholders(self):
        for line in (
            "Handoff: <one-line title>",
            "Done: <what was completed>",
            "Files: <paths touched>",
            "Decisions: <choices made>",
            "Next: <next concrete step>",
            "Constraints: <limits that still hold>",
        ):
            self.assertIn(line, SKILL_TEXT)


if __name__ == "__main__":
    unittest.main()
