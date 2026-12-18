"""Find contracts, foreign imports and other trust-relevant items in Rattle source files."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .lexer import line_of, mask, matching

CLAUSE_KEYWORDS = ("requires*", "requires", "ensures*", "ensures", "total_if", "panics_only_if", "always", "spec")
_CLAUSE = re.compile(r"(?<![\w.\-])(requires\*?|ensures\*?|total_if|panics_only_if|always|spec)(?![\w\-*])\*?")
_CLAUSE_HEAD = re.compile(r"(?<![\w.\-])(requires\*?|ensures\*?|total_if|panics_only_if|always|spec)(?![\w\-])(\*?)\s*([A-Za-z_][\w\-]*\s*)?\{")
_FN = re.compile(r"(?<![\w])fn\s+([A-Za-z_]\w*)")
_EXTERN = re.compile(r'(?<![\w])extern\s+"(C|Rust|Rattle|C-unwind|system)"\s*\{')
_ASM_FN = re.compile(r"(?<![\w])asm\s+fn\s+([A-Za-z_]\w*)")
_UNSAFE_BLOCK = re.compile(r"(?<![\w])unsafe\s*\{")
_CRATE_ATTR = re.compile(r"#!\[\s*([A-Za-z_]+)(?:\(([^)]*)\))?\s*\]")
_ATTR = re.compile(r"#\[\s*([A-Za-z_][\w:]*)")


@dataclass
class Clause:
    keyword: str  # e.g. "requires", "ensures*", "spec"
    text: str  # inside the braces, from the masked source
    start: int  # offset of the keyword
    body_start: int  # offset just after '{'
    line: int


@dataclass
class Param:
    name: str
    type: str


@dataclass
class Function:
    name: str
    start: int
    line: int
    attrs: list[str]
    qualifiers: str  # text such as "pub safe", "unsafe"
    params: list[Param]
    ret: str
    clauses: list[Clause]
    has_body: bool


@dataclass
class ExternBlock:
    abi: str
    start: int
    line: int
    functions: list[Function] = field(default_factory=list)


@dataclass
class SourceFile:
    path: Path
    raw: str
    masked: str
    crate_attrs: list[str]
    dialect: str | None
    clauses: list[Clause]
    functions: list[Function]
    externs: list[ExternBlock]
    asm_fns: list[tuple[str, int]]
    unsafe_blocks: int
    variants: set[str] = field(default_factory=set)

    def line(self, offset: int) -> int:
        return line_of(self.masked, offset)


def _clause_at(masked: str, pos: int) -> Clause | None:
    m = _CLAUSE_HEAD.match(masked, pos)
    if not m:
        return None
    open_at = m.end() - 1
    close = matching(masked, open_at)
    keyword = m.group(1) + m.group(2)
    return Clause(keyword, masked[open_at + 1 : close], m.start(), open_at + 1, line_of(masked, m.start()))


def find_clauses(masked: str) -> list[Clause]:
    out: list[Clause] = []
    end_of_last = -1
    for m in _CLAUSE.finditer(masked):
        if m.start() < end_of_last:
            continue  # a keyword inside an enclosing clause, e.g. `requires` within `spec { .. }`
        clause = _clause_at(masked, m.start())
        if clause:
            out.append(clause)
            end_of_last = clause.body_start + len(clause.text)
    return out


def _split_params(text: str) -> list[Param]:
    parts, depth, start = [], 0, 0
    for k, ch in enumerate(text):
        if ch in "([{<":
            depth += 1
        elif ch in ")]}>":
            if not (ch == ">" and k and text[k - 1] == "-"):
                depth -= 1
        elif ch == "," and depth == 0:
            parts.append(text[start:k])
            start = k + 1
    parts.append(text[start:])
    params = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if ":" in p:
            name, _, ty = p.partition(":")
            name = name.replace("mut ", "").strip()
            params.append(Param(name, ty.strip()))
        else:  # self, &self, &mut self
            params.append(Param(p.replace("&", "").replace("mut ", "").strip(), p))
    return params


def _preamble(masked: str, fn_start: int) -> tuple[list[str], str]:
    """Attributes and qualifiers between the previous item boundary and `fn`."""
    k = fn_start - 1
    depth = 0
    while k >= 0:
        ch = masked[k]
        if ch == "]":
            depth += 1
        elif ch == "[":
            depth -= 1
        elif depth == 0 and ch in ";{}":
            break
        k -= 1
    pre = masked[k + 1 : fn_start]
    attrs = _ATTR.findall(pre)
    qualifiers = re.sub(r"#\[[^\]]*\]", " ", pre)
    return attrs, " ".join(qualifiers.split())


def _parse_function(masked: str, m: re.Match) -> Function | None:
    name = m.group(1)
    paren = masked.find("(", m.end())
    if paren == -1:
        return None
    # generics between the name and '(' must not contain a body or a ';'
    if re.search(r"[;{}]", masked[m.end() : paren]):
        return None
    close = matching(masked, paren, "(", ")")
    params = _split_params(masked[paren + 1 : close])
    clauses: list[Clause] = []
    k = close + 1
    depth = 0
    ret_start = k
    ret_end = None
    has_body = False
    n = len(masked)
    while k < n:
        ch = masked[k]
        if depth == 0:
            clause = _clause_at(masked, k) if masked[k].isalpha() else None
            if clause:
                if ret_end is None:
                    ret_end = k
                clauses.append(clause)
                k = clause.body_start + len(clause.text) + 1
                continue
            if ch == "{":
                has_body = True
                break
            if ch == ";":
                break
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        k += 1
    if ret_end is None:
        ret_end = k
    ret = masked[ret_start:ret_end]
    ret = ret.split("where")[0].strip()
    ret = ret[2:].strip() if ret.startswith("->") else ""
    attrs, qualifiers = _preamble(masked, m.start())
    return Function(name, m.start(), line_of(masked, m.start()), attrs, qualifiers, params, ret, clauses, has_body)


def parse_source(path: Path) -> SourceFile:
    raw = path.read_text(encoding="utf-8", errors="replace")
    masked = mask(raw)
    crate_attrs = [a for a, _ in _CRATE_ATTR.findall(masked)]
    dialect = None
    for attr, arg in _CRATE_ATTR.findall(raw):
        if attr == "dialect":
            dialect = arg.strip()
    functions = [f for f in (_parse_function(masked, m) for m in _FN.finditer(masked)) if f]
    externs = []
    for m in _EXTERN.finditer(raw):
        if masked[m.start()] != raw[m.start()]:
            continue  # inside a comment or string
        open_at = m.end() - 1
        close = matching(masked, open_at)
        block = ExternBlock(m.group(1), m.start(), line_of(masked, m.start()))
        block.functions = [f for f in functions if open_at < f.start < close]
        externs.append(block)
    asm_fns = [(m.group(1), line_of(masked, m.start())) for m in _ASM_FN.finditer(masked)]
    return SourceFile(
        path=path,
        raw=raw,
        masked=masked,
        crate_attrs=crate_attrs,
        dialect=dialect,
        clauses=find_clauses(masked),
        functions=functions,
        externs=externs,
        asm_fns=asm_fns,
        unsafe_blocks=len(_UNSAFE_BLOCK.findall(masked)),
        variants=_enum_variants(masked),
    )


def _enum_variants(masked: str) -> set[str]:
    out: set[str] = set()
    for m in re.finditer(r"(?<![\w])enum\s+[A-Za-z_]\w*[^{;]*\{", masked):
        close = matching(masked, m.end() - 1)
        body = masked[m.end() : close]
        depth, start, parts = 0, 0, []
        for k, ch in enumerate(body):
            if ch in "({[<":
                depth += 1
            elif ch in ")}]>":
                depth -= 1
            elif ch == "," and depth == 0:
                parts.append(body[start:k]); start = k + 1
        parts.append(body[start:])
        for part in parts:
            part = re.sub(r"#\[[^\]]*\]", " ", part).strip()
            vm = re.match(r"([A-Z]\w*)", part)
            if vm:
                out.add(vm.group(1))
    return out
