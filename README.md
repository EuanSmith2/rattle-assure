# rattle-assure

# ⬇️ Install in Claude Code

```text
/plugin install rattle-assure --marketplace EuanSmith2/rattle-assure
```

**Then tell Claude: `set me up with Rattle`.**

<details>
<summary>Older Claude Code, or a different agent?</summary>

Claude Code before 2.1.275:

```text
/plugin marketplace add EuanSmith2/rattle-assure
/plugin install rattle-assure@rattle-assure
```

Cursor, Codex or any agent with a terminal, paste this:

```text
Set me up to write Rattle, Anthropic's verified language (github.com/anthropics/rattle), with proof-cheating checks.
Follow https://github.com/EuanSmith2/rattle-assure/blob/main/skills/rattle-setup/SKILL.md step by step,
and install the checker with: pipx install git+https://github.com/EuanSmith2/rattle-assure
```

</details>

---

Unofficial companion to [Rattle](https://github.com/anthropics/rattle). Not affiliated with or endorsed by Anthropic.

> [!WARNING]
> rattle-assure is static analysis. It reads build files and source, and it doesn't run AnTT. A clean report is a list of what to read, not a proof.

rattle-assure is a trust auditor for Rattle, the verified language Anthropic built for AI-written code. It has the following goals:

- **Catch agent shortcuts**: An agent stuck on a proof can make the build pass by asking for less: deleting an `ensures`, adding a `requires`, dropping `#[total]`, or adding `proved = False`, `unproved` or an axiom. Diff mode flags every one of those moves against a git ref.
- **Show the trust surface**: A green build tells you AnTT accepted the proofs. rattle-assure lists what those proofs rest on: unproved targets and modules, classical axioms and postulates, and every foreign C or Rust contract taken as an axiom.
- **Flag misleading contracts**: The compiler accepts clauses that say less than they read, such as `Some LIMIT` binding a fresh variable or `--` commenting out a bound. rattle-assure checks the forms listed in Rattle's own threat model.
- **Run anywhere**: Python 3.10+, no dependencies. It audits Rattle code on macOS, Windows and Linux without building Rattle.

We built rattle-assure because Rattle's [agent skill](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md) tells models "Never get a pass by weakening a contract, strengthening a `requires`, or adding `proved = False`, `unproved` or `axioms`, unless you were asked to," and nothing in the toolchain checks that they listened.

This repository contains:

| Folder | Contents |
|---|---|
| [`rattle_assure/`](rattle_assure) | The auditor, diff mode, and a stdio MCP server |
| [`skills/`](skills) | Two Agent Skills: `rattle-setup` (installs Rattle) and `rattle-assure` (the audit loop) |
| [`.claude-plugin/`](.claude-plugin), [`.mcp.json`](.mcp.json) | The Claude Code plugin and marketplace |
| [`docs/rules/`](docs/rules/README.md) | Every rule, with a flagged example, the fix, and the upstream paragraph behind it |
| [`reports/`](reports/anthropics-rattle.md) | rattle-assure run on Anthropic's own Rattle repository |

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

## ⭐

If this caught your agent cutting a corner, star the repo. It's how other people writing Rattle find it.

## License

Copyright 2026 Euan Smith. Apache License 2.0. Test fixtures under `tests/fixtures/upstream` are copied from [anthropics/rattle](https://github.com/anthropics/rattle) (Apache-2.0, © 2026 Anthropic PBC); see [NOTICE](NOTICE).

<!-- Keywords: Rattle language, Anthropic Rattle, Rattle programming language, Rattle Claude Code plugin, Rattle skill, AnTT, formal verification, proof audit, AI agent proof cheating, verified Rust, MCP server, SARIF -->
