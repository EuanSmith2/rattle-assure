"""Read the trust-relevant attributes of Rattle targets from Bazel build files.

This is a textual reader, not a Starlark interpreter. It finds rule calls, their `name`, and the
attributes that change what a build proves: `proved`, `unproved`, `unproved_tests`,
`proves_on_build`, `axioms`, `cc_deps` and `rust_deps`. Lists bound to a top-level variable in the
same file (`axioms = AXIOMS`) are resolved.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .lexer import line_of, matching

BUILD_NAMES = ("BUILD.bazel", "BUILD")

_CALL = re.compile(r"(?m)(?<![\w.])([A-Za-z_]\w*)\s*\(")
_STRING = re.compile(r'"([^"\\]*(?:\\.[^"\\]*)*)"')
_ASSIGN = re.compile(r"(?m)^([A-Z_][A-Z0-9_]*)\s*=\s*\[")
_COMMENT = re.compile(r"#[^\n]*")

CLASSICAL_AXIOMS = {"Prim.Axiom.lem": "excluded middle", "Prim.Axiom.ac": "choice"}


@dataclass
class Target:
    rule: str
    name: str
    path: Path
    line: int
    proved: bool | None = None  # None: attribute absent (Rattle's default is True)
    proves_on_build: bool | None = None
    unproved: list[str] = field(default_factory=list)
    unproved_tests: list[str] = field(default_factory=list)
    axioms: list[str] = field(default_factory=list)
    axioms_unresolved: str | None = None
    has_foreign_deps: bool = False
    is_rattle: bool = False

    @property
    def label(self) -> str:
        return f"{self.path.parent.as_posix()}:{self.name}"


def _strip_comments(text: str) -> str:
    out, i = [], 0
    for m in _COMMENT.finditer(text):
        # keep '#' inside strings: only strip when the quote count before it on the line is even
        line_start = text.rfind("\n", 0, m.start()) + 1
        if text.count('"', line_start, m.start()) % 2:
            continue
        out.append(text[i : m.start()])
        out.append(" " * (m.end() - m.start()))
        i = m.end()
    out.append(text[i:])
    return "".join(out)


def _top_level_attrs(body: str) -> dict[str, str]:
    """Split `a = x, b = [..]` at depth 0 into {a: 'x', b: '[..]'}."""
    attrs: dict[str, str] = {}
    depth, start = 0, 0
    parts = []
    in_str = False
    for k, ch in enumerate(body):
        if ch == '"' and (k == 0 or body[k - 1] != "\\"):
            in_str = not in_str
        if in_str:
            continue
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(body[start:k])
            start = k + 1
    parts.append(body[start:])
    for part in parts:
        key, eq, value = part.partition("=")
        key = key.strip()
        if eq and re.fullmatch(r"[A-Za-z_]\w*", key):
            attrs[key] = value.strip()
    return attrs


def _strings(value: str) -> list[str]:
    return [m.group(1) for m in _STRING.finditer(value)]


def _bool(value: str | None) -> bool | None:
    if value is None:
        return None
    v = value.strip()
    if v == "True":
        return True
    if v == "False":
        return False
    return None  # an expression such as `proved` inside a comprehension


def parse_build(path: Path) -> list[Target]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    text = _strip_comments(raw)
    variables = {}
    for m in _ASSIGN.finditer(text):
        end = matching(text, m.end() - 1, "[", "]")
        variables[m.group(1)] = _strings(text[m.end() : end])

    targets = []
    for m in _CALL.finditer(text):
        rule = m.group(1)
        if rule in {"load", "glob", "select", "package", "exports_files", "alias", "len", "range"}:
            continue
        open_at = m.end() - 1
        close = matching(text, open_at, "(", ")")
        body = text[open_at + 1 : close]
        attrs = _top_level_attrs(body)
        name_value = attrs.get("name")
        if name_value is None:
            continue
        names = _strings(name_value)
        name = names[0] if names else name_value
        t = Target(rule=rule, name=name, path=path, line=line_of(text, m.start()))
        t.is_rattle = rule.startswith("rattle_") or any(
            k in attrs for k in ("proved", "unproved", "axioms", "proves_on_build")
        ) or rule in {"program_test"}
        t.proved = _bool(attrs.get("proved"))
        t.proves_on_build = _bool(attrs.get("proves_on_build"))
        t.unproved = _strings(attrs.get("unproved", ""))
        t.unproved_tests = _strings(attrs.get("unproved_tests", ""))
        if "axioms" in attrs:
            value = attrs["axioms"]
            if value.lstrip().startswith("["):
                t.axioms = _strings(value)
            elif value.strip() in variables:
                t.axioms = variables[value.strip()]
            else:
                t.axioms_unresolved = value.strip()
        t.has_foreign_deps = "cc_deps" in attrs or "rust_deps" in attrs
        targets.append(t)
    return targets


def classify_axiom(axiom: str) -> str:
    """'classical', 'logic' (a postulate from an AnTT library) or 'foreign' (an import's contract)."""
    if axiom in CLASSICAL_AXIOMS or axiom.startswith("Prim.Axiom."):
        return "classical"
    if "::" in axiom:
        return "foreign"
    head = axiom.split(".", 1)[0]
    if "." in axiom and head[:1].isupper():
        return "logic"
    return "foreign"
