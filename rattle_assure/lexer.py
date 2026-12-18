"""Mask comments and literal contents in Rattle source so later passes can use plain regexes.

The masked text has the same length and the same newlines as the input, so offsets and line
numbers carry over. Comment bodies and the insides of string and char literals become spaces;
the quote characters stay, so a check can still see that a literal was there.
"""

from __future__ import annotations

import re

_CHAR_LITERAL = re.compile(r"'(\\(x[0-9a-fA-F]{2}|u\{[0-9a-fA-F]{1,6}\}|.)|[^\\'\n])'")
_RAW_STRING = re.compile(r'b?r(#*)"')


def _blank(chars: list[str], start: int, end: int) -> None:
    for k in range(start, end):
        if chars[k] != "\n":
            chars[k] = " "


def _is_ident_char(c: str) -> bool:
    return c.isalnum() or c == "_"


def mask(src: str) -> str:
    chars = list(src)
    n = len(src)
    i = 0
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            end = src.find("\n", i)
            end = n if end == -1 else end
            _blank(chars, i, end)
            i = end
            continue
        if src.startswith("/*", i):
            depth, j = 0, i
            while j < n:
                if src.startswith("/*", j):
                    depth += 1
                    j += 2
                elif src.startswith("*/", j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        break
                else:
                    j += 1
            _blank(chars, i, j)
            i = j
            continue
        prev = src[i - 1] if i else ""
        if c in "rb" and not _is_ident_char(prev):
            m = _RAW_STRING.match(src, i)
            if m:
                closing = '"' + m.group(1)
                body_start = m.end()
                end = src.find(closing, body_start)
                end = n if end == -1 else end
                _blank(chars, body_start, end)
                i = end + len(closing)
                continue
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            _blank(chars, i + 1, min(j, n))
            i = j + 1
            continue
        if c == "'" and not _is_ident_char(prev):
            m = _CHAR_LITERAL.match(src, i)
            if m:
                _blank(chars, i + 1, m.end() - 1)
                i = m.end()
                continue
        i += 1
    return "".join(chars)


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def matching(text: str, open_at: int, opener: str = "{", closer: str = "}") -> int:
    """Offset of the bracket that closes the one at `open_at`, or len(text) if unbalanced."""
    depth = 0
    for k in range(open_at, len(text)):
        ch = text[k]
        if ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                return k
    return len(text)
