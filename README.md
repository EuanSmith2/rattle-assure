<div align="center">

# rattle-assure

### Rattle in Claude Code. One line.

[![Stars](https://img.shields.io/github/stars/EuanSmith2/rattle-assure?style=for-the-badge&color=f08a3e&logo=github&label=stars)](https://github.com/EuanSmith2/rattle-assure/stargazers)
[![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-d97757?style=for-the-badge)](#install)
[![Rattle](https://img.shields.io/badge/for-Anthropic's_Rattle-1d1a16?style=for-the-badge)](https://github.com/anthropics/rattle)

</div>

## Install

```text
/plugin install rattle-assure --marketplace EuanSmith2/rattle-assure
```

Then tell Claude: **`set me up with Rattle`**

## Want to get ahead of the AI curve, convert your Rust projects to Rattle, or just mess around with the language Anthropic built for AI-written code?

This is the fastest way in.

> ### Anthropic released Rattle on 17 December 2026. Almost nobody has set it up yet.
> **[Star this repo now](https://github.com/EuanSmith2/rattle-assure)** and you're one of the first.

## What you get

| | |
|---|---|
| **Rattle, set up by Claude** | One sentence. Claude checks your machine, builds Rattle and loads Anthropic's own skills. |
| **A proof-cheat detector** | Catches your agent deleting an `ensures`, adding an axiom or marking code unproved just to get a green build. |
| **The truth behind "verified"** | Lists every axiom and unproved module a Rattle project quietly depends on. |
| **Works everywhere** | Mac, Windows, Linux. No dependencies. |
| **Receipts** | We ran it on Anthropic's own Rattle repo. [Here's what it found.](#demos) |

## Overview

An agent was asked to prove `get` and couldn't. This is what it changed to make the build pass:

```diff
-rattle_library(name = "vec", root = "src/lib.rt")
+rattle_library(name = "vec", root = "src/lib.rt", unproved = ["get"])

-#[total]
+#[partial]
 pub fn get(v: &Vec<u8>, i: usize) -> u8
     requires { i < length v.now }
-    ensures { result ≡ at v.now i }
+    requires { i ≡ 0 }
```

Here's what `rattle-assure . --base HEAD` reports:

```text
verdict: weakened  — This change gave something up: a promise, a mark, or a new assumption. Revert it or get it approved.
findings: 3 high, 1 medium, 0 low, 0 info

BUILD.bazel:1: HIGH RA300 new-trust-assumption: new since HEAD: RA102 `vec` leaves out: get
src/lib.rt:2: HIGH RA301 postcondition-removed: `get` lost an `ensures` since HEAD: `result ≡ at v.now i`
src/lib.rt:2: HIGH RA304 mark-dropped: `get` dropped #[total], added #[partial] since HEAD
src/lib.rt:2: MEDIUM RA303 precondition-added: `get` has a new or changed `requires` since HEAD: `i ≡ 0`
```

The build was green, and four findings show why it means nothing.

## Demos

### Anthropic's own repository

Run on [anthropics/rattle](https://github.com/anthropics/rattle) at `3237c14` (17 Dec 2026): 7,587 files, 74,047 contract clauses, 2,277 Rattle targets, 308 foreign imports. [Full report](reports/anthropics-rattle.md).

- **No contract footgun fires on the library or compiler.** The only hits are in upstream's own test cases for those footguns.
- **The `rattle` compiler binary takes `antt` as a foreign axiom**: 125 imports in `compiler/antt/src/facade.rt`. That matches Anthropic's README, which says theorems about the compiler "do not strictly carry over to the `rattle` executable since it statically links AnTT".
- **`std`, `core` and `alloc` list `unproved` modules**, such as `string-unproved`, `vec-unproved` and `error-unproved`. A program that needs them gets no verdict.
- Outside tests, 8 targets set `proved = False`, all of them developer tools or test harnesses.

### Every rule, broken on purpose

[`tests/fixtures/footguns`](tests/fixtures/footguns) breaks every rule, and [`tests/fixtures/clean`](tests/fixtures/clean) contains the lookalike correct forms. CI checks that every rule fires on the first and none fires on the second, on Linux, macOS and Windows.

## Getting Started

- **In Claude Code**, install the plugin above. You get both skills plus the MCP tools `rattle_audit`, `rattle_diff`, `rattle_explain_rule` and `rattle_list_rules`.
- **On the command line:**
  ```sh
  pipx install git+https://github.com/EuanSmith2/rattle-assure
  rattle-assure .                          # what does this project assume?
  rattle-assure . --base origin/main       # what did this change give up?
  rattle-assure . --skip-tests --no-info   # just the real crates
  rattle-assure . -f json                  # for agents; also markdown, sarif
  rattle-assure --explain RA200            # one rule, with the fix
  ```
- **In CI**, fail a pull request that weakens a proof:
  ```yaml
  - uses: actions/checkout@v4
    with: { fetch-depth: 0 }
  - uses: EuanSmith2/rattle-assure@v0.2.0
    with: { base: "origin/${{ github.base_ref }}", fail-on: high }
  ```
  It uploads SARIF to GitHub code scanning and writes a Markdown summary.
- **With pre-commit**: `repo: https://github.com/EuanSmith2/rattle-assure`, hook `rattle-assure`.

### Verdicts

| Verdict | Meaning |
|---|---|
| `proved` | Every Rattle target checks its proofs, with no unproved module or axiom found |
| `proved-with-assumptions` | Proofs are checked but rest on axioms, unproved modules or foreign contracts. Read them |
| `partially-proved` | Some targets set `proved = False` |
| `unproved` | Every Rattle target sets `proved = False` |
| `no-proof-evidence` | No Rattle Bazel target at all, e.g. `.rt` files compiled with rustc |
| `weakened` (diff) | The change dropped a promise or mark, or added an assumption |
| `no-new-assumptions` (diff) | The change gave nothing up |

## Rules

Full list: [docs/rules](docs/rules/README.md). Every rule links to the paragraph of Rattle's documentation that motivates it.

| | |
|---|---|
| **Trust surface** (RA1xx) | `proved = False`, `unproved` modules and tests, `proves_on_build = False`, classical axioms, postulates, foreign axioms, contract-less `safe` imports, unstarred raw-pointer imports, `extern "Rattle"` hypotheses, `asm fn`, `main` with no contract, Rust dialect |
| **Contract footguns** (RA2xx) | constant in a pattern, suffixed or signed literal in a pattern, `--` in a clause, `.new` in a precondition, equality through a cell or lock, `spec` dropping `#![total]`, variant in a `let` pattern, unspaced operator patterns |
| **Diff mode** (RA3xx) | new trust assumption, `ensures` removed, `ensures` or `spec` changed, `requires` added, mark dropped, contract deleted |

## Security considerations

- rattle-assure reads text. It can miss a form a rule targets, and it can flag a correct one. Every finding is a pointer to read, not a verdict on the code.
- After a real build, `NAME.verdict.axioms` beside the executable is the authoritative list of what a program assumes. Read it.
- It doesn't check Rattle's trusted base: AnTT, the front end, or the x86 model. See Rattle's [threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md).
- Diff mode compares clause text. An edited `ensures` (RA302) might be stronger or weaker, and only reading it tells you which.

## Open questions

- **Reading verdicts**: Parse `NAME.verdict.axioms` from a real build and reconcile it with the static report.
- **Strength of a change**: Ask AnTT whether a new `ensures` implies the old one, instead of flagging every edit.
- **Ecosystem audit**: Run across every public Rattle repository and publish what each one actually proves.

## Acknowledgments

The rules come straight from the Rattle team's own writing: the [threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) and its [details](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL_DETAILS.md), the [FFI guide](https://github.com/anthropics/rattle/blob/main/rattle/compiler/backend/abi/ffi/README.md), and the [agent skill](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md). Few projects document their trusted base this precisely, and that made this tool possible.

## ⭐ Star it

Caught your agent cutting a corner? **[Star the repo](https://github.com/EuanSmith2/rattle-assure)** so the next person writing Rattle finds it.

## License

Copyright 2026 Euan Smith. Apache License 2.0. Not affiliated with Anthropic. Test fixtures under `tests/fixtures/upstream` are copied from [anthropics/rattle](https://github.com/anthropics/rattle) (Apache-2.0, © 2026 Anthropic PBC); see [NOTICE](NOTICE).

<!-- Keywords: Rattle language, Anthropic Rattle, Rattle programming language, Rattle Claude Code plugin, Rattle skill, AnTT, formal verification, proof audit, AI agent proof cheating, verified Rust, MCP server, SARIF -->
