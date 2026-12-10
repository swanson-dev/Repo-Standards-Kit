"""Shared text utilities for content-scanning checks."""
from __future__ import annotations

import re

# Comments, fenced blocks, and code spans that hold examples, not content.
# src/standards/init.py keeps a copy of hidden_spans; tests/test_example_hiding.py
# runs one table of cases against both.
# Opening fence: ``` or ~~~ at a line start, after optional blockquote markers and
# one list marker. A backtick fence's info string can't hold backticks.
_FENCE_OPEN_RE = re.compile(
    r"[ \t]*((?:>[ \t]*)*)(?:(?:[-*+]|\d{1,9}[.)])[ \t]+)?(?:(`{3,})[^`\n]*|(~{3,})[^\n]*)\n")
_FENCE_CLOSE_RE = re.compile(r"[ \t]*((?:>[ \t]*)*)(`{3,}|~{3,})[ \t]*$")
_CODE_SPAN_RE = re.compile(r"(`+)(?!`)[^\n]*?(?<!`)\1(?!`)")


def _fence_end(text: str, start: int, depth: int, fence: str):
    """End of the line that closes this fence: the same character, a run at least as
    long, in a blockquote of the same depth. None if the fence never closes."""
    pos = start
    while pos < len(text):
        eol = text.find("\n", pos)
        eol = len(text) if eol == -1 else eol
        m = _FENCE_CLOSE_RE.match(text[pos:eol])
        if (m and m.group(1).count(">") == depth and m.group(2)[0] == fence[0]
                and len(m.group(2)) >= len(fence)):
            return eol
        pos = eol + 1
    return None


def hidden_spans(text: str, code_spans: bool = True) -> list:
    """(start, end) of every HTML comment, fenced block, and (optionally) code span,
    scanned left to right so the first one to open wins. A code span opens and
    closes with backtick runs of the same length."""
    spans = []
    i, n = 0, len(text)
    while i < n:
        if i == 0 or text[i - 1] == "\n":
            m = _FENCE_OPEN_RE.match(text, i)
            if m:
                end = _fence_end(text, m.end(), m.group(1).count(">"), m.group(2) or m.group(3))
                if end is not None:
                    spans.append((i, end))
                    i = end
                    continue
        if text.startswith("<!--", i):
            close = text.find("-->", i + 4)
            if close != -1:
                spans.append((i, close + 3))
                i = close + 3
                continue
        if code_spans and text[i] == "`" and (i == 0 or text[i - 1] != "`"):
            m = _CODE_SPAN_RE.match(text, i)
            if m:
                spans.append(m.span())
                i = m.end()
                continue
        i += 1
    return spans



def strip_code_and_comments(text: str) -> str:
    """Blank out HTML comments, fenced code blocks, and inline code spans.

    Replaced with spaces (newlines preserved) so links/placeholders inside them
    are not scanned and line numbers stay correct.
    """
    out = []
    last = 0
    for a, b in hidden_spans(text):
        out.append(text[last:a])
        out.append(re.sub(r"[^\n]", " ", text[a:b]))
        last = b
    out.append(text[last:])
    return "".join(out)
