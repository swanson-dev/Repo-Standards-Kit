"""One table of "examples are not content" cases, run against every copy of the logic.

Adopters get scripts/ without the standards package, so the checks and init can't
share code. This table keeps the copies agreeing (trial retro, RFC-0010, proposal 1).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts" / "standards-check"))

from checks._text import strip_code_and_comments  # noqa: E402

from standards.init import hidden_spans  # noqa: E402

# Each case hides SECRET and leaves VISIBLE readable.
CASES = {
    "comment": "<!-- SECRET -->\nVISIBLE\n",
    "multi-line comment": "<!--\nSECRET\n-->\nVISIBLE\n",
    "comment holding backticks": "<!-- `x` SECRET -->\nVISIBLE\n",
    "backtick fence": "```md\nSECRET\n```\nVISIBLE\n",
    "tilde fence": "~~~md\nSECRET\n~~~\nVISIBLE\n",
    "indented fence": "  ```\n  SECRET\n  ```\nVISIBLE\n",
    "longer fence holding a shorter one": "````\n```\nSECRET\n```\n````\nVISIBLE\n",
    "blockquoted fence": "> ```md\n> SECRET\n> ```\nVISIBLE\n",
    "blockquoted fence closed with other spacing": "> ```md\n> SECRET\n>```\nVISIBLE\n",
    "closing fence longer than the opener": "```md\nSECRET\n````\nVISIBLE\n",
    "fence opened on a list item": "- ```md\n  SECRET\n  ```\nVISIBLE\n",
    "fence opened on a numbered item": "1. ```md\n   SECRET\n   ```\nVISIBLE\n",
    "blockquoted fence in a list item": "- > ```md\n  > SECRET\n  > ```\nVISIBLE\n",
    "list item in a blockquote": "> - ```md\n>   SECRET\n>   ```\nVISIBLE\n",
    "list-item fence inside a plain fence": "```\n- ```\nSECRET\n```\nVISIBLE\n",
    "blockquoted fence inside a plain fence": "```\n> ```\nSECRET\n```\nVISIBLE\n",
    "tilde close doesn't end a backtick fence": "```\n~~~\nSECRET\n```\nVISIBLE\n",
    "inline code": "see `SECRET` and VISIBLE\n",
    "doubled backticks holding one": "see ``a ` SECRET`` and VISIBLE\n",
    "two spans on a line": "`a` VISIBLE `SECRET`\n",
    "triple-backtick span at a line start": "```SECRET``` VISIBLE\n",
}


def _hidden_by_init(text: str, word: str) -> bool:
    at = text.index(word)
    return any(a <= at < b for a, b in hidden_spans(text))


class ExampleHidingTests(unittest.TestCase):
    def test_checks_text_helper(self):
        for name, text in CASES.items():
            with self.subTest(name):
                out = strip_code_and_comments(text)
                self.assertNotIn("SECRET", out)
                self.assertIn("VISIBLE", out)
                self.assertEqual(out.count("\n"), text.count("\n"), "line numbers must hold")

    def test_unclosed_fence_hides_nothing(self):
        text = "```\nVISIBLE\n"
        self.assertIn("VISIBLE", strip_code_and_comments(text))
        self.assertFalse(_hidden_by_init(text, "VISIBLE"))

    def test_init_reconciliation(self):
        for name, text in CASES.items():
            with self.subTest(name):
                self.assertTrue(_hidden_by_init(text, "SECRET"))
                self.assertFalse(_hidden_by_init(text, "VISIBLE"))


if __name__ == "__main__":
    unittest.main()
