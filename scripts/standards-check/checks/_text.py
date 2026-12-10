"""Shared text utilities for content-scanning checks."""
from __future__ import annotations

import re

# Comments, fenced blocks (``` or ~~~, closed by a run of the same character at
# least as long, also inside a blockquote or list item), and code spans
# (opened and closed by backtick runs of the same length), matched leftmost-first.
# src/standards/init.py keeps a copy (HIDDEN_RE); tests/test_example_hiding.py
# runs one table of cases against both.
# The closer must sit in the opener's blockquote (same `>` prefix); a list marker
# may only open a fence, since the item's closer is just indented.
_FENCE = (r"^[ \t]*(?P<quote>(?:>[ \t]*)*)(?:(?:[-*+]|\d{1,9}[.)])[ \t]+)?"
          r"(?P<fence>(?P<fch>[`~])(?P=fch){2,})[^\n]*\n.*?"
          r"^[ \t]*(?P=quote)(?P=fence)(?P=fch)*[ \t]*$")
_HIDDEN_RE = re.compile(rf"<!--.*?-->|{_FENCE}|(?<!`)(?P<tick>`+)(?!`)[^\n]*?(?<!`)(?P=tick)(?!`)",
                        re.DOTALL | re.MULTILINE)


def _blank(match) -> str:
    return re.sub(r"[^\n]", " ", match.group(0))


def strip_code_and_comments(text: str) -> str:
    """Blank out HTML comments, fenced code blocks, and inline code spans.

    Replaced with spaces (newlines preserved) so links/placeholders inside them
    are not scanned and line numbers stay correct.
    """
    return _HIDDEN_RE.sub(_blank, text)
