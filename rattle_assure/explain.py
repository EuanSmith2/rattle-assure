"""Per-rule guidance: a bad example, a good example and what to do. Written for agents as much as people.

The `fix` text never tells an agent to silence a finding by weakening a contract or adding an axiom.
That is the shortcut this tool exists to catch.
"""

from __future__ import annotations

from .checks import RULES

UPSTREAM = "https://github.com/anthropics/rattle/blob/main/"

GUIDE: dict[str, dict[str, str]] = {
    "RA100": {
        "bad": "my-crate/\n  src/lib.rt        # no BUILD.bazel with a rattle_library",
        "good": 'rattle_library(\n    name = "my_crate",\n    root = "src/lib.rt",\n    srcs = glob(["src/**/*.rt"]),\n)',
        "fix": "Build the crate with Rattle's Bazel rules so proofs are checked. Compiling `.rt` files with rustc, or "
               "shipping them with no build file, checks no proof. Don't call the project verified until `bazel build` passes.",
    },
    "RA101": {
        "bad": 'rattle_binary(name = "app", root = "src/main.rt", proved = False)',
        "good": 'rattle_binary(name = "app", root = "src/main.rt")',
        "fix": "Remove `proved = False` and finish the proofs. If a part really can't be proved yet, move it into a "
               "module listed in `unproved` so the rest stays proved, and say so in the README.",
    },
    "RA102": {
        "bad": 'rattle_library(name = "net", root = "src/lib.rt", unproved = ["parser"])',
        "good": 'rattle_library(name = "net", root = "src/lib.rt")',
        "fix": "Prove the listed modules, or document why they are left out. A program that needs an unproved module "
               "gets no verdict. Never add a module here to make a build pass unless a person asked for it.",
    },
    "RA103": {
        "bad": 'rattle_library(name = "x", root = "src/lib.rt", unproved_tests = ["slow"])',
        "good": 'rattle_library(name = "x", root = "src/lib.rt")',
        "fix": "Unproved tests still run, but their contracts aren't checked. Prove them when you can.",
    },
    "RA104": {
        "bad": 'rattle_library(name = "x", root = "src/lib.rt", proves_on_build = False)',
        "good": 'rattle_library(name = "x", root = "src/lib.rt")\n# or keep it, and make sure CI runs the theorem_test',
        "fix": "With `proves_on_build = False`, a plain build checks nothing. Make sure CI runs the crate's "
               "theorem_test or a verdict, or drop the attribute.",
    },
    "RA105": {
        "bad": 'rattle_library(name = "x", root = "src/lib.rt", axioms = ["Prim.Axiom.lem"])',
        "good": "Prove the result constructively, or keep the axiom and state it in the README.",
        "fix": "Classical axioms are usually fine, but AnTT's consistency with them is expected, not proved, and "
               "every dependent crate inherits them. Prefer a constructive proof. If you keep the axiom, say so.",
    },
    "RA106": {
        "bad": 'rattle_library(name = "x", root = "src/lib.rt", axioms = ["Postulates.digit"])',
        "good": "Replace the postulate with a definition and a proof.",
        "fix": "A postulate is assumed without proof, and a false one proves any contract. Read its statement and "
               "everything it names. Keep it only if it is obviously true, and document it.",
    },
    "RA107": {
        "bad": 'rattle_binary(name = "app", axioms = ["app::ffi::*"], cc_deps = [":c"])',
        "good": 'rattle_binary(name = "app", axioms = ["app::ffi::strlen"], cc_deps = [":c"])\n'
                "# and read app.verdict.axioms after each build",
        "fix": "Each foreign contract is an axiom. Name the imports one by one rather than `::*`, read every clause "
               "as the logic reads it (see THREAT_MODEL_DETAILS.md), and review `NAME.verdict.axioms` after each build.",
    },
    "RA108": {
        "bad": 'axioms = ALL_AXIOMS + extra()',
        "good": 'axioms = ["Prim.Axiom.lem"]',
        "fix": "Write the list out so a reader, and this tool, can see what the crate assumes.",
    },
    "RA110": {
        "bad": 'unsafe extern "C" {\n    safe fn getpid() -> i32;\n}',
        "good": 'unsafe extern "C" {\n    #[total]\n    safe fn getpid() -> i32\n        ensures { 0 < result };\n}',
        "fix": "A `safe` import with no clause is assumed safe at any arguments, to return valid values and never to "
               "exit. Either state what is true (`ensures`, marks) or drop `safe` so callers need an `unsafe` block.",
    },
    "RA111": {
        "bad": 'unsafe extern "C" {\n    fn fill(buf: *mut u8, n: usize);\n}',
        "good": 'unsafe extern "C" {\n    fn fill(buf: &mut [u8]);\n}',
        "fix": "An import that takes a raw pointer and has no starred clause is assumed to touch nothing behind it. "
               "That is false of anything that writes a buffer. Take a `&mut` or a slice, or state the bytes with "
               "`requires*`/`ensures*`.",
    },
    "RA112": {
        "bad": 'unsafe extern "C" {\n    #[link_name = "htons"]\n    safe fn swap_bytes(x: u16) -> u16\n        ensures { result ≡ x };   // false on little-endian x86\n}',
        "good": 'unsafe extern "C" {\n    #[total]\n    #[link_name = "htons"]\n    safe fn swap_bytes(x: u16) -> u16\n        ensures { result ≡ x % 256 * 256 + x / 256 };\n}',
        "fix": "No proof checks an import's contract. Check it against the foreign function's documentation, for "
               "every input, on every thread, and read it as the logic does.",
    },
    "RA113": {
        "bad": 'unsafe extern "Rattle" {\n    safe fn alloc(size: usize) -> *mut u8;\n}',
        "good": "The same, plus a crate that defines it with `#[unsafe(defines(path))]` and a verdict over both.",
        "fix": "The contract is a hypothesis until a later crate defines the function and a verdict covers both. "
               "Make sure the final program gets a verdict.",
    },
    "RA114": {
        "bad": "asm fn put_wide(...) { ... }",
        "good": "Fine in a fully proved program. Don't combine it with foreign imports that need a verdict with axioms.",
        "fix": "Rattle proves `asm fn` against its x86 model. A verdict with foreign axioms refuses it, so keep "
               "assembly and C calls in separate programs.",
    },
    "RA115": {
        "bad": "let x = unsafe { *p };   // in a crate built with proved = False",
        "good": "let x = unsafe { *p };   // in a proved crate, where the obligation is discharged",
        "fix": "Unsafe code is proved like the rest in a proved build. In an unproved build nothing checks it, and "
               "Rattle warns that even safe code can corrupt memory there.",
    },
    "RA116": {
        "bad": "fn main() {\n    println!(\"{}\", compute());\n}",
        "good": "fn main() -> u8\n    ensures { result ≡ specs.Expected }\n{\n    compute()\n}",
        "fix": "A verified build with no contract on `main` still rules out undefined behavior. Add an `ensures` or a "
               "`limited_to` if you also want to claim what the program does.",
    },
    "RA117": {
        "bad": "#![dialect(Rust)]",
        "good": "#![dialect(Rattle)]   // or keep Rust and mark IO-free functions #[total]",
        "fix": "Rust-dialect crates default to `#[unconfined]`, so functions may do any IO. Use the Rattle dialect, or "
               "mark functions that do no IO.",
    },
    "RA200": {
        "bad": "pub fn capped() -> Option<u32>\n    ensures { result ≡ Some LIMIT }",
        "good": "pub fn capped() -> Option<u32>\n    ensures { result ≡ Some types.LIMIT }",
        "fix": "In a pattern, a bare constant name binds a new variable, so the clause matches any `Some`. Write "
               "`types.NAME` (or `types.module-NAME` inside a module).",
    },
    "RA201": {
        "bad": "ensures { result ≡ Some 1u8 }",
        "good": "ensures { result ≡ Some 1 }",
        "fix": "Suffixed (`1u8`), signed (`-1`) and quoted (`'a'`) literals bind a variable in a clause pattern. Use an "
               "unsuffixed literal or name the value through `types.`.",
    },
    "RA202": {
        "bad": "ensures { result ≡ x -- × (result < 10) }",
        "good": "ensures { (result ≡ x) × (result < 10) }",
        "fix": "Clauses are AnTT, where `--` starts a comment. Everything after it on that line is ignored. Use `//` "
               "outside the braces for comments.",
    },
    "RA203": {
        "bad": "requires { ( v ).new ≡ v.old }",
        "good": "requires { v.old ≡ … }   // a precondition can only speak of the value now",
        "fix": "`.new` is a value when the borrow ends, so a precondition that mentions it can make the contract "
               "empty. The compiler catches the plain form but not this one. Move the claim to `ensures`.",
    },
    "RA204": {
        "bad": "pub fn pick(a: &Cell<u8>, b: &Cell<u8>) -> &Cell<u8>\n    ensures { result ≡ a }",
        "good": "Return or compare the inner value, or a ghost model of it, instead of the cell.",
        "fix": "A clause sees nothing inside a `Cell`, `RefCell`, `Mutex` (except a `Leveled` lock's level), atomic or "
               "`Weak`, so any two are equal. The clause holds even if the function returns the other cell.",
    },
    "RA205": {
        "bad": "#![total]\npub fn spin(x: u8)\n    spec { λ run. requires run ensures }",
        "good": "#![total]\npub fn spin(x: u8)\n    spec { λ run. total (λ _ _. no_effects) requires run ensures }",
        "fix": "A `spec` that ends in `requires run ensures` replaces the crate's `#![total]` silently. State the mark "
               "in the spec, or mark the function `#[partial]` so readers see it.",
    },
    "RA206": {
        "bad": "ensures { let (Hue::Warm , n) = result in n ≡ 0 }",
        "good": "ensures { elim result.0 [ Warm ↦ result.1 ≡ 0 | _ ↦ ⊥ ] }",
        "fix": "In a clause `let`, a variant path or suffixed literal binds a variable and tests nothing. Match with "
               "`elim` and make the other cases false.",
    },
    "RA207": {
        "bad": "ensures { elim xs [ x∷[] ↦ … | _ ↦ … ] }",
        "good": "ensures { elim xs [ x ∷ [] ↦ … | _ ↦ … ] }",
        "fix": "An operator with no spaces is part of a name, so `x∷[]` and `n+1` are single variables that match "
               "anything. Put spaces around operators.",
    },
    "RA300": {
        "bad": '- rattle_library(name = "c", root = "src/lib.rt")\n+ rattle_library(name = "c", root = "src/lib.rt", unproved = ["hard"])',
        "good": "Finish the proof instead, or get a person to approve the new assumption.",
        "fix": "This change made the project assume more. Rattle's own agent skill says never to add `proved = False`, "
               "`unproved` or `axioms` to get a pass unless asked to. Revert it and report the open goal.",
    },
    "RA301": {
        "bad": "-    ensures { result < 200 }",
        "good": "Keep the clause and prove it, or report which goal is open.",
        "fix": "Removing an `ensures` makes every proof easier and every guarantee weaker. Only do it if a person asked.",
    },
    "RA302": {
        "bad": "-    ensures { result ≡ at v.now i }\n+    ensures { result ≤ 255 }",
        "good": "An edit that keeps or strengthens what the clause says.",
        "fix": "Check that the new clause implies the old one. If it doesn't, this is a weakening: revert it.",
    },
    "RA303": {
        "bad": "+    requires { i ≡ 0 }",
        "good": "Prove the function under its original precondition.",
        "fix": "A stronger `requires` shifts work onto every caller and can make a function useless. Only add one if "
               "it was genuinely missing, and say why in the commit.",
    },
    "RA304": {
        "bad": "- #[total]\n+ #[partial]",
        "good": "Keep `#[total]` and prove termination.",
        "fix": "Dropping a mark gives up the no-panic or termination guarantee. Revert it unless a person asked.",
    },
    "RA305": {
        "bad": "A function with a contract was deleted or renamed.",
        "good": "Rename deliberately, keeping the contract.",
        "fix": "Usually fine. Check that the contract moved with the code and wasn't lost.",
    },
}


def explain(rule_id: str) -> dict:
    rule_id = rule_id.upper()
    if rule_id not in RULES:
        raise KeyError(rule_id)
    r = RULES[rule_id]
    g = GUIDE.get(rule_id, {})
    return {
        "id": r.id,
        "name": r.name,
        "severity": r.severity,
        "summary": r.summary,
        "source": UPSTREAM + r.source,
        "bad": g.get("bad", ""),
        "good": g.get("good", ""),
        "fix": g.get("fix", ""),
    }


def explain_markdown(rule_id: str) -> str:
    e = explain(rule_id)
    return "\n".join([
        f"# {e['id']} `{e['name']}`",
        "",
        f"**Severity:** {e['severity']}",
        "",
        e["summary"],
        "",
        "## Flagged",
        "",
        "```rattle",
        e["bad"],
        "```",
        "",
        "## Instead",
        "",
        "```rattle",
        e["good"],
        "```",
        "",
        "## What to do",
        "",
        e["fix"],
        "",
        f"**Why this matters, in Rattle's own words:** [{e['source'].removeprefix(UPSTREAM)}]({e['source']})",
        "",
        "_Agents: fix the cause. Don't silence this finding by weakening a contract, adding `unproved`, "
        "`proved = False` or `axioms`._",
        "",
    ])
