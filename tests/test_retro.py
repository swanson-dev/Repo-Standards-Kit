"""RFC-0010 / ADR-0026: the standard-retro skill and the ai/gotchas.md contract."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / ".claude" / "skills" / "standard-retro" / "SKILL.md"
PROMPT = REPO / ".github" / "prompts" / "standard-retro.prompt.md"
STARTER = REPO / "docs" / "templates" / "ai-starters" / "gotchas.md"


def managed_block(text: str) -> str:
    m = re.search(r"<!-- BEGIN kit-managed: agents-core.*?-->(.*?)<!-- END kit-managed: agents-core -->",
                  text, re.DOTALL)
    assert m, "AGENTS.md has no agents-core managed block"
    return m.group(1)


class RetroSkillTests(unittest.TestCase):
    def test_only_the_user_starts_the_retro(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^disable-model-invocation:\s*true\s*$")

    def test_skill_states_its_guardrails(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for phrase in ("evidence", "approv", "ai/gotchas.md", "agents.md", "personal"):
            self.assertIn(phrase, text, f"SKILL.md should mention {phrase!r}")

    def test_copilot_prompt_points_at_the_same_procedure(self):
        text = PROMPT.read_text(encoding="utf-8")
        self.assertIn("ai/gotchas.md", text)
        self.assertIn("approv", text.lower())


class AgentsPointerTests(unittest.TestCase):
    def test_kit_section_points_to_gotchas_and_the_retro(self):
        block = managed_block((REPO / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertIn("ai/gotchas.md", block)
        self.assertIn("standard-retro", block)


class GotchasStarterTests(unittest.TestCase):
    def test_starter_shows_the_format_without_a_live_entry(self):
        text = STARTER.read_text(encoding="utf-8")
        uncommented = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
        self.assertIn("# Gotchas", uncommented)
        self.assertNotRegex(uncommented, r"(?m)^##\s+G-\d+:")
        for field in ("When", "Trap", "Instead", "Retire when", "Seen"):
            self.assertIn(f"**{field}:**", text)


if __name__ == "__main__":
    unittest.main()
