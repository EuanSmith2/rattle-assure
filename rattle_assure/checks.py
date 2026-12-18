"""Rules. Each finding has a stable id (RA1xx: trust surface, RA2xx: contract footguns).

Every rule cites the upstream document that motivates it, so a reader (human or agent) can check
the reasoning against Rattle's own threat model rather than trusting this tool.
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .bazel import BUILD_NAMES, Target, classify_axiom, parse_build
from .source import Clause, Function, SourceFile, parse_source

SEVERITIES = ("high", "medium", "low", "info")
TM = "rattle/docs/THREAT_MODEL.md"
TMD = "rattle/docs/THREAT_MODEL_DETAILS.md"
FFI = "rattle/compiler/backend/abi/ffi/README.md"


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    severity: str
    summary: str
    source: str  # upstream document that motivates the rule


RULES: dict[str, Rule] = {
    r.id: r
    for r in [
        Rule("RA100", "no-proved-targets", "high",
             "No Rattle Bazel target was found, so nothing shows that a build checks any proof.", TM + "#what-a-verified-build-guarantees"),
        Rule("RA101", "proved-false", "high",
             "A target sets `proved = False`: building it checks no proofs, and even safe code can corrupt memory.", TM + "#what-a-verified-build-guarantees"),
        Rule("RA102", "unproved-modules", "medium",
             "Modules listed in `unproved` are left out of the crate's theorem.", "rattle/bazel/proofs.bzl"),
        Rule("RA103", "unproved-tests", "low",
             "Test modules listed in `unproved_tests` are not proved.", "rattle/bazel/rules.bzl"),
        Rule("RA104", "proofs-not-checked-on-build", "low",
             "`proves_on_build = False`: only a theorem_test or a verdict checks this crate's proofs.", "rattle/bazel/rules.bzl"),
        Rule("RA105", "classical-axiom", "medium",
             "The crate opts into a classical axiom; AnTT's consistency with it is expected but unproved.", TMD + "#with-axioms-in-proofs"),
        Rule("RA106", "library-postulate", "high",
             "The crate assumes a postulate from an AnTT library; a false one proves any contract.", TMD + "#with-axioms-in-proofs"),
        Rule("RA107", "foreign-axiom", "high",
             "A foreign function's contract is taken as an axiom; one false axiom voids every guarantee, memory safety included.", TM + "#with-foreign-code"),
        Rule("RA108", "unresolved-axioms", "medium",
             "The `axioms` attribute is computed; read the build file to see what the crate assumes.", TMD + "#with-axioms-in-proofs"),
        Rule("RA110", "import-without-contract", "high",
             "A `safe` import with no clause is assumed safe at any arguments, to return valid values and never exit.", TMD + "#with-foreign-code"),
        Rule("RA111", "raw-pointer-import-unstarred", "high",
             "An import that takes a raw pointer and has no starred clause is assumed to touch nothing behind it.", TMD + "#with-foreign-code"),
        Rule("RA112", "import", "medium",
             "A foreign import; its contract is an axiom that no proof checks.", FFI + "#writing-an-axiom"),
        Rule("RA113", "rattle-extern-hypothesis", "medium",
             "An `extern \"Rattle\"` function's contract is a hypothesis until a later crate's verdict discharges it.", FFI + "#rattle"),
        Rule("RA114", "asm-fn", "info",
             "An `asm fn`. Rattle proves assembly against its x86 model, but a verdict with foreign axioms refuses it, so this program can't also call C.", FFI + "#what-is-proved"),
        Rule("RA115", "unsafe-blocks", "info",
             "Unsafe blocks are proved in a proved build, but carry no guarantee in an unproved one.", TMD + "#safe-code-can-corrupt-memory-in-an-unproved-build"),
        Rule("RA116", "main-without-contract", "info",
             "`main` has no `ensures` or `limited_to`: a verified build rules out undefined behavior, but claims nothing about output.", TM + "#what-a-verified-build-guarantees"),
        Rule("RA117", "rust-dialect", "info",
             "A Rust-dialect crate: functions default to `#[unconfined]` and may do any IO.", "rattle/docs/GUIDE.md"),
        Rule("RA200", "constant-in-pattern", "medium",
             "A bare constant name in a clause binds a new variable, so `Some LIMIT` matches any `Some`. Write `types.LIMIT`.", TMD + "#contracts-that-mislead"),
        Rule("RA201", "literal-in-pattern", "medium",
             "A suffixed, signed or quoted literal in a clause pattern binds a variable: `Some 1u8` matches any `Some`.", TMD + "#contracts-that-mislead"),
        Rule("RA202", "comment-in-clause", "medium",
             "`--` starts an AnTT comment, so the rest of this clause line is ignored.", TMD + "#contracts-that-mislead"),
        Rule("RA203", "new-in-precondition", "medium",
             "A `.new` in a precondition or invariant can make the contract empty, and this form is one the compiler's check misses.", TMD + "#contracts-that-mislead"),
        Rule("RA204", "equality-through-cell", "medium",
             "A clause sees nothing inside a cell, lock or atomic, so this equality says less than it reads.", TMD + "#contracts-that-mislead"),
        Rule("RA205", "spec-drops-total", "medium",
             "A `spec` ending in `requires run ensures` replaces the crate's `#![total]` or `#![never_panics]` with no `#[partial]` mark.", TMD + "#contracts-that-mislead"),
        Rule("RA206", "variant-in-let-pattern", "medium",
             "A variant path or suffixed literal in a clause `let` pattern binds a variable and tests nothing.", TMD + "#contracts-that-mislead"),
        Rule("RA300", "new-trust-assumption", "high",
             "This change adds an unproved target or module, an axiom, or an unchecked foreign import.", "skills/rattle/SKILL.md"),
        Rule("RA301", "postcondition-removed", "high",
             "This change removes an `ensures` clause, so the function now promises less.", "skills/rattle/SKILL.md"),
        Rule("RA302", "postcondition-changed", "medium",
             "This change edits an `ensures` or `spec`; check the new one says at least as much.", "skills/rattle/SKILL.md"),
        Rule("RA303", "precondition-added", "medium",
             "This change adds or edits a `requires`, so every caller must now prove more.", "skills/rattle/SKILL.md"),
        Rule("RA304", "mark-dropped", "high",
             "This change drops `#[total]`/`#[never_panics]` or adds `#[partial]`/`#[unconfined]`.", "skills/rattle/SKILL.md"),
        Rule("RA305", "contract-deleted", "low",
             "A function that had a contract is gone or renamed.", "skills/rattle/SKILL.md"),
        Rule("RA207", "unspaced-operator-pattern", "low",
             "An operator with no spaces around it is part of a name, so `x∷[]` or `n+1` is a single variable.", TMD + "#contracts-that-mislead"),
    ]
}


@dataclass
class Finding:
    rule: str
    path: str
    line: int
    message: str
    target: str | None = None
    snippet: str | None = None

    @property
    def severity(self) -> str:
        return RULES[self.rule].severity


@dataclass
class Report:
    root: str
    findings: list[Finding] = field(default_factory=list)
    targets: list[Target] = field(default_factory=list)
    files_scanned: int = 0
    clauses_scanned: int = 0
    imports: int = 0
    # "path::fn#n" -> {"line", "requires", "ensures", "spec", "marks"}; used by diff mode
    contracts: dict[str, dict] = field(default_factory=dict)
    base: str | None = None  # set in diff mode

    def counts(self) -> dict[str, int]:
        out = {s: 0 for s in SEVERITIES}
        for f in self.findings:
            out[f.severity] += 1
        return out

    @property
    def rattle_targets(self) -> list[Target]:
        return [t for t in self.targets if t.is_rattle]

    def verdict(self) -> str:
        if self.base is not None:
            if any(f.severity == "high" for f in self.findings):
                return "weakened"
            return "changed" if self.findings else "no-new-assumptions"
        rt = self.rattle_targets
        if not rt:
            return "no-proof-evidence"
        if any(t.proved is False for t in rt):
            return "partially-proved" if any(t.proved is not False for t in rt) else "unproved"
        if any(f.rule in {"RA102", "RA106", "RA107", "RA110", "RA111"} for f in self.findings):
            return "proved-with-assumptions"
        return "proved"


_SKIP_DIRS = {".git", "node_modules", "bazel-out", "target", ".venv", "venv", "__pycache__", "third_party"}
_SKIP_PREFIX = "bazel-"


def _walk(root: Path):
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            entries = sorted(d.iterdir())
        except OSError:
            continue
        for e in entries:
            if e.is_dir():
                if e.name in _SKIP_DIRS or e.name.startswith(_SKIP_PREFIX) or e.is_symlink():
                    continue
                stack.append(e)
            elif e.is_file():
                yield e


def _rel(root: Path, p: Path) -> str:
    try:
        return p.relative_to(root).as_posix()
    except ValueError:
        return p.as_posix()


# ---------- clause footguns ----------

_ARM_ONLY = re.compile(r"(?:^|[\[|,])\s*([A-Z][A-Z0-9_]*[A-Z0-9])\s*(?:→|⇒|=>|↦)", re.M)
_AFTER_CTOR = re.compile(r"(?<![\w\-.])(?:Some|Ok|Err|inl|inr|just|cons)\s+([A-Z][A-Z0-9_]*[A-Z0-9])(?![\w\-.'(])")
_LITERAL = re.compile(r"(?<![\w\-])(Some|Ok|Err|inl|inr)\s+(-\s*\d|\d[\d_]*(?:u|i)(?:8|16|32|64|128|size)\b|'|\")")
_LET_PATTERN = re.compile(r"(?<![\w\-])let\s+(\([^=]*\)|[A-Za-z_][\w:]*)\s*=")
_UNSPACED = re.compile(r"(?<![\w\-.])([a-z_][\w]*(?:∷|\+)[\w\[\]]+)\s*(?:⇒|→|=>|↦)")
_CELLISH = re.compile(r"^(?:&\s*(?:'\w+\s+)?(?:mut\s+)?)?(?:(?:std|core|alloc)::(?:cell|sync|rc|sync::atomic)::)?"
                      r"(?:(?:Cell|RefCell|OnceCell|Mutex|RwLock|OnceLock|LazyCell|LazyLock|TakeOnce|Weak)\s*<|Atomic(?:Bool|U8|U16|U32|U64|Usize|I8|I16|I32|I64|Isize|Ptr)\b)")
_NEW_MISSED = re.compile(r"\)\s*\.new\b|\bmax\s*\([^)]*\.new")


def _clause_line(sf: SourceFile, clause: Clause, inner_offset: int) -> int:
    return sf.line(clause.body_start + inner_offset)


def _snippet(sf: SourceFile, line: int) -> str:
    lines = sf.raw.splitlines()
    return lines[line - 1].strip()[:160] if 0 < line <= len(lines) else ""


def check_clauses(sf: SourceFile, rel: str, findings: list[Finding]) -> None:
    for clause in sf.clauses:
        text = clause.text
        # RA202: '--' after code on a clause line
        offset = 0
        for line_text in text.split("\n"):
            idx = line_text.find("--")
            tail = line_text[idx + 2 :]
            if (idx > 0 and line_text[:idx].strip() and not line_text[idx:].startswith("-->")
                    and re.search(r"[≡×→↔<≤>≥()∧∨¬]|\b\d|\.(old|new|now)\b", tail)):
                ln = _clause_line(sf, clause, offset + idx)
                findings.append(Finding("RA202", rel, ln,
                                        f"`--` in a `{clause.keyword}` clause comments out: `{line_text[idx:].strip()[:60]}`",
                                        snippet=_snippet(sf, ln)))
            offset += len(line_text) + 1
        # RA200: bare ALL_CAPS name
        seen_200: set[int] = set()
        for m in [*_AFTER_CTOR.finditer(text), *_ARM_ONLY.finditer(text)]:
            name = m.group(1)
            if m.start(1) in seen_200:
                continue
            seen_200.add(m.start(1))
            ln = _clause_line(sf, clause, m.start(1))
            findings.append(Finding("RA200", rel, ln,
                                    f"`{name}` in a `{clause.keyword}` clause binds a variable if it sits in a pattern; "
                                    f"use `types.{name}` to mean the constant", snippet=_snippet(sf, ln)))
        # RA201: suffixed / signed / quoted literal after a constructor
        for m in _LITERAL.finditer(text):
            ln = _clause_line(sf, clause, m.start())
            findings.append(Finding("RA201", rel, ln,
                                    f"`{m.group(0).strip()}…` in a `{clause.keyword}` clause can bind a variable instead of matching the literal",
                                    snippet=_snippet(sf, ln)))
        # RA206: let pattern with a path or suffixed literal
        for m in _LET_PATTERN.finditer(text):
            pat = m.group(1)
            names = set(re.findall(r"[A-Z]\w*", pat))
            if "::" in pat or re.search(r"\d(?:u|i)(?:8|16|32|64|128|size)\b", pat) or (names & sf.variants):
                ln = _clause_line(sf, clause, m.start())
                findings.append(Finding("RA206", rel, ln, f"`let {pat} = …` in a clause binds instead of testing",
                                        snippet=_snippet(sf, ln)))
        # RA207
        for m in _UNSPACED.finditer(text):
            ln = _clause_line(sf, clause, m.start())
            findings.append(Finding("RA207", rel, ln, f"`{m.group(1)}` is one name, not a pattern", snippet=_snippet(sf, ln)))
        # RA203: `.new` forms the compiler's textual check misses
        kw = clause.keyword.rstrip("*")
        if kw == "always" and ".new" in text:
            ln = _clause_line(sf, clause, text.find(".new"))
            findings.append(Finding("RA203", rel, ln, "`.new` in an invariant (`always`) can make the contract empty",
                                    snippet=_snippet(sf, ln)))
        elif kw == "requires":
            m = _NEW_MISSED.search(text)
            if m:
                ln = _clause_line(sf, clause, m.start())
                findings.append(Finding("RA203", rel, ln, "`.new` in a precondition, in a form the compiler's check does not catch",
                                        snippet=_snippet(sf, ln)))
        elif kw == "spec":
            req = re.search(r"(?<![\w\-])requires(?![\w\-])", text)
            ens = re.search(r"(?<![\w\-])ensures(?![\w\-])", text)
            if req and ".new" in text[req.end() : ens.start() if ens else len(text)]:
                ln = _clause_line(sf, clause, req.start())
                findings.append(Finding("RA203", rel, ln, "`.new` in a `spec`'s precondition is not checked by the compiler",
                                        snippet=_snippet(sf, ln)))


def check_functions(sf: SourceFile, rel: str, findings: list[Finding]) -> None:
    crate_total = any(a in {"total", "never_panics"} for a in sf.crate_attrs)
    in_extern = {id(f) for b in sf.externs for f in b.functions}
    for fn in sf.functions:
        # RA204: equality through a cell-like parameter or result
        cellish = {p.name for p in fn.params if _CELLISH.search(p.type.strip()) and "Leveled" not in p.type}
        if _CELLISH.search(fn.ret.strip()):
            cellish.add("result")
        for clause in fn.clauses:
            for name in cellish:
                m = re.search(rf"(?:^|[({{×∧∨→↔,]\s*){re.escape(name)}(?:\.(?:old|new|now))?\s*≡|≡\s*{re.escape(name)}(?:\.(?:old|new|now))?\s*(?:$|[)}}×∧∨→↔,])", clause.text, re.M)
                if m:
                    ln = _clause_line(sf, clause, m.start())
                    findings.append(Finding("RA204", rel, ln,
                                            f"`{fn.name}`: `{name}` is a cell, lock or atomic; `≡` sees nothing inside it",
                                            snippet=_snippet(sf, ln)))
                    break
        # RA205
        if crate_total and id(fn) not in in_extern and "partial" not in fn.attrs:
            for clause in fn.clauses:
                if (clause.keyword == "spec" and re.search(r"requires\s+run\s+ensures\s*$", clause.text.strip())
                        and not re.search(r"(?<![\w\-])(total|total_if|never_panics|panics_only_if|partial)(?![\w\-])", clause.text)):
                    findings.append(Finding("RA205", rel, clause.line,
                                            f"`{fn.name}`: this `spec` replaces the crate's total/never_panics mark",
                                            snippet=_snippet(sf, clause.line)))
        # RA116
        if fn.name == "main" and fn.has_body and sf.path.name in {"main.rt", "main.rs"}:
            kws = {c.keyword.rstrip("*") for c in fn.clauses}
            has_limit = any("limited_to" in c.text for c in fn.clauses)
            if "ensures" not in kws and not has_limit:
                findings.append(Finding("RA116", rel, fn.line, "`main` has no `ensures` or `limited_to`",
                                        snippet=_snippet(sf, fn.line)))


def check_imports(sf: SourceFile, rel: str, findings: list[Finding], report: Report) -> None:
    for block in sf.externs:
        for fn in block.functions:
            report.imports += 1
            if fn.has_body:
                continue
            if block.abi == "Rattle":
                findings.append(Finding("RA113", rel, fn.line, f"`{fn.name}` declared in `extern \"Rattle\"`",
                                        snippet=_snippet(sf, fn.line)))
                continue
            is_safe = re.search(r"(?<![\w])safe(?![\w])", fn.qualifiers) is not None
            starred = any(c.keyword.endswith("*") for c in fn.clauses)
            raw_ptr = [p.name for p in fn.params if re.search(r"\*\s*(const|mut)\b", p.type)]
            if raw_ptr and not starred:
                findings.append(Finding("RA111", rel, fn.line,
                                        f"`{fn.name}` takes raw pointer(s) {', '.join(raw_ptr)} with no `requires*`/`ensures*`",
                                        snippet=_snippet(sf, fn.line)))
            elif is_safe and not fn.clauses:
                findings.append(Finding("RA110", rel, fn.line, f"`safe fn {fn.name}` imported from {block.abi} with no clause",
                                        snippet=_snippet(sf, fn.line)))
            else:
                findings.append(Finding("RA112", rel, fn.line, f"`{fn.name}` imported from {block.abi}; its contract is an axiom",
                                        snippet=_snippet(sf, fn.line)))
    for name, line in sf.asm_fns:
        findings.append(Finding("RA114", rel, line, f"`asm fn {name}`", snippet=_snippet(sf, line)))
    if sf.unsafe_blocks:
        findings.append(Finding("RA115", rel, 1, f"{sf.unsafe_blocks} unsafe block(s) in this file"))
    if sf.dialect and sf.dialect.lower() == "rust":
        findings.append(Finding("RA117", rel, 1, "crate declares `#![dialect(Rust)]`"))


def check_target(t: Target, rel: str, findings: list[Finding]) -> None:
    label = t.label
    if t.proved is False:
        findings.append(Finding("RA101", rel, t.line, f"`{t.name}` ({t.rule}) sets proved = False", target=label))
    if t.unproved:
        findings.append(Finding("RA102", rel, t.line, f"`{t.name}` leaves out: {', '.join(t.unproved)}", target=label))
    if t.unproved_tests:
        findings.append(Finding("RA103", rel, t.line, f"`{t.name}` unproved tests: {', '.join(t.unproved_tests)}", target=label))
    if t.proves_on_build is False:
        findings.append(Finding("RA104", rel, t.line, f"`{t.name}` sets proves_on_build = False", target=label))
    if t.axioms_unresolved:
        findings.append(Finding("RA108", rel, t.line, f"`{t.name}` axioms = {t.axioms_unresolved}", target=label))
    for ax in t.axioms:
        kind = classify_axiom(ax)
        rule = {"classical": "RA105", "logic": "RA106", "foreign": "RA107"}[kind]
        findings.append(Finding(rule, rel, t.line, f"`{t.name}` assumes `{ax}`", target=label))


_TEST_DIRS = {"tests", "test", "testdata", "fixtures", "benches", "examples"}


def is_test_path(path: str) -> bool:
    parts = path.split("/")
    return any(p in _TEST_DIRS for p in parts[:-1]) or parts[-1].endswith(("_test.rt", "_tests.rt"))


def audit(root: Path, *, include_info: bool = True, skip_tests: bool = False) -> Report:
    root = root.resolve()
    report = Report(root=root.as_posix())
    findings: list[Finding] = []
    for path in _walk(root):
        rel = _rel(root, path)
        if path.name in BUILD_NAMES:
            try:
                targets = parse_build(path)
            except Exception as exc:  # a build file we can't read should not stop the audit
                findings.append(Finding("RA108", rel, 1, f"could not read build file: {exc}"))
                continue
            for t in targets:
                t.path = Path(rel)
                report.targets.append(t)
                if t.is_rattle:
                    check_target(t, rel, findings)
        elif path.suffix == ".rt" or (path.suffix == ".rs" and _looks_like_rattle(path)):
            sf = parse_source(path)
            report.files_scanned += 1
            report.clauses_scanned += len(sf.clauses)
            check_clauses(sf, rel, findings)
            check_functions(sf, rel, findings)
            check_imports(sf, rel, findings, report)
            _record_contracts(sf, rel, report)
    if not report.rattle_targets:
        findings.insert(0, Finding("RA100", ".", 1,
                                   "no rattle_library, rattle_binary or other target with proof settings was found"))
    if not include_info:
        findings = [f for f in findings if f.severity != "info"]
    if skip_tests:
        findings = [f for f in findings if not is_test_path(f.path)]
    order = {s: i for i, s in enumerate(SEVERITIES)}
    findings.sort(key=lambda f: (order[f.severity], f.rule, f.path, f.line))
    report.findings = findings
    return report


_MARKS = {"total", "never_panics", "partial", "unconfined"}


def _norm(text: str) -> str:
    return " ".join(text.split())


def _record_contracts(sf: SourceFile, rel: str, report: Report) -> None:
    seen: Counter = Counter()
    for fn in sf.functions:
        seen[fn.name] += 1
        key = f"{rel}::{fn.name}#{seen[fn.name]}"
        entry = {"line": fn.line, "requires": [], "ensures": [], "spec": [], "other": [],
                 "marks": sorted(set(fn.attrs) & _MARKS)}
        for c in fn.clauses:
            kw = c.keyword.rstrip("*")
            bucket = kw if kw in ("requires", "ensures", "spec") else "other"
            entry[bucket].append(_norm(c.text))
        report.contracts[key] = entry


def _looks_like_rattle(path: Path) -> bool:
    try:
        head = path.read_text(encoding="utf-8", errors="replace")[:4000]
    except OSError:
        return False
    return "#![dialect(" in head or re.search(r"\b(requires|ensures)\s*\{", head) is not None
