# rattle-assure

### Your AI agent says the Rattle proof passes. Check it didn't just delete the `ensures`.

Anthropic dropped [Rattle](https://github.com/anthropics/rattle), a language built for AI to write *and prove*. Everyone's telling their agent to write it. Nobody's checking how the agent got the proof through.

An agent that's stuck has easy outs: delete a promise, add a precondition, slap `proved = False` on the hard bit, sneak in an axiom. The build goes green, and the "verified" code proves nothing. Rattle's own agent skill says *never do this*. **Nothing enforces it. This does.**

⭐ **Star this now.** You'll want it the first time your agent "finishes" a proof suspiciously fast.

## Paste this into your agent

Claude Code, Cursor, Codex, anything with a terminal. Copy the whole block:

```text
Set me up to write Rattle, Anthropic's verified programming language (github.com/anthropics/rattle), with proof-cheating checks.

1. Check this machine first. Rattle needs x86-64 Linux with AVX2, 32 GB RAM for the first build and ~10 GB disk. If it doesn't qualify (e.g. an Apple Silicon Mac), stop and tell me my options, such as an x86-64 cloud Linux VM.
2. If rattle/build/rattle doesn't already exist: clone https://github.com/anthropics/rattle, install rustup, gcc and Bazelisk (as `bazel`), then from the rattle/ folder run:
   (cd ../antt && rustup target add x86_64-unknown-linux-musl) && ./bootstrap.sh
   It takes 4-6 hours and can print nothing for an hour. Run it in the background and don't kill it.
3. Copy the repo's skills/rattle and skills/antt into your skills folder and read them before writing any Rattle.
4. Install the cheat checker: pipx install git+https://github.com/EuanSmith2/rattle-assure
   and copy its skills/rattle-assure into your skills folder too.
5. Before editing any proof, note the current commit. After every round of edits run:
   rattle-assure . --base <that commit>
   It must report nothing. Never get a proof through by removing an ensures, adding a requires, or adding proved = False, unproved or axioms. If you can't prove something, tell me which goal is open.
6. Prove the setup works: echo hello | bazel run //tests/programs/cat
```

No Linux box? Step 4 works anywhere. `rattle-assure` is plain Python with no dependencies, so it can audit Rattle code on macOS and Windows without building Rattle.

## What it does

`rattle-assure` is a trust-surface auditor and contract linter for [Rattle](https://github.com/anthropics/rattle), Anthropic's Rust-like, dependently typed language whose proofs reach the x86 bytes. It reads a project's Bazel files and `.rt` sources and reports what a "verified" build assumes:

- targets built with `proved = False`, and modules left out with `unproved`
- axioms: classical (`Prim.Axiom.lem`, `Prim.Axiom.ac`), library postulates, and every foreign C/Rust contract taken as an axiom
- `safe` foreign imports with no contract, and raw-pointer imports with no starred clause
- contract clauses the compiler accepts without warning but that say less than they read, such as `Some LIMIT` binding a variable or `--` commenting out a bound

It also has a **diff mode** (`--base REF`) that catches the shortcuts an AI agent might take to get a proof through: a removed `ensures`, an added `requires`, a dropped `#[total]`, a new axiom or `unproved` module.

> Unofficial. Not affiliated with or endorsed by Anthropic. Rattle is a research preview, and so is this.
>
> New to Rattle? Start with **[Learn Rattle](https://euansmith2.github.io/learn-rattle/)**, a plain-English guide: what it is, Rattle vs Rust, how to install it, hello world.

The output below is from the repo's own test fixture, which breaks every rule on purpose:

```
$ rattle-assure tests/fixtures/footguns --no-info
verdict: partially-proved  — Some targets check proofs and some don't. Guarantees cover only the proved ones.
scanned 2 files, 10 clauses, 3 Rattle targets, 4 foreign imports
findings: 6 high, 13 medium, 3 low, 0 info

BUILD.bazel:20: HIGH RA101 proved-false: `app` (rattle_binary) sets proved = False
BUILD.bazel:14: HIGH RA106 library-postulate: `postulated` assumes `Postulates.digit`
BUILD.bazel:20: HIGH RA107 foreign-axiom: `app` assumes `app::ffi::*`
src/lib.rt:75: HIGH RA110 import-without-contract: `safe fn getpid` imported from C with no clause
src/lib.rt:77: HIGH RA111 raw-pointer-import-unstarred: `fill` takes raw pointer(s) buf with no `requires*`/`ensures*`
…
```

## Why this exists

Rattle's guarantee is strong and precise: *given a correct trusted base*, a proved build has no undefined behavior and meets `main`'s contract. Rattle's own [threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) is just as precise about where that stops:

- "Each foreign function's contract becomes an axiom, and one false axiom voids every guarantee, including memory safety."
- "Rattle makes no guarantees for a program that's built without proofs, where even safe code can corrupt memory."
- "You still need to review the contracts and specifications."

And Rattle's [agent skill](https://github.com/anthropics/rattle/blob/main/skills/rattle/SKILL.md) tells models: "Never get a pass by weakening a contract, strengthening a `requires`, or adding `proved = False`, `unproved` or `axioms`, unless you were asked to."

Rattle was built for a future where models write most code. `rattle-assure` is the check that sits between "the build passed" and "this is verified": it shows a person what to read, and gives an agent a precise list of what it still owes.

## Install

Python 3.10+, no dependencies.

```sh
pipx install git+https://github.com/EuanSmith2/rattle-assure
# or, without installing
git clone https://github.com/EuanSmith2/rattle-assure && python3 -m rattle_assure path/to/crate
```

It's static analysis, so it runs on macOS, Linux and Windows without building Rattle (which needs x86-64 Linux and hours to bootstrap).

## Use

```sh
rattle-assure .                          # text report
rattle-assure . --skip-tests --no-info   # just the real crates' assumptions
rattle-assure . -f json                  # for agents and scripts
rattle-assure . -f markdown -o TRUST.md  # a trust report to commit next to the README
rattle-assure . -f sarif -o rattle.sarif # GitHub code scanning
rattle-assure . --base origin/main       # only what this change gave up
rattle-assure . --fail-on high           # exit 1 for CI
rattle-assure --rules                    # every rule
rattle-assure --explain RA200            # one rule: flagged example, fix, upstream source
```

### Verdicts

| Verdict | Meaning |
|---|---|
| `proved` | Every Rattle target checks its proofs, with no unproved module or axiom found. |
| `proved-with-assumptions` | Proofs are checked, but rest on axioms, unproved modules or foreign contracts. Read them. |
| `partially-proved` | Some targets set `proved = False`. |
| `unproved` | Every Rattle target sets `proved = False`. |
| `no-proof-evidence` | No Rattle Bazel target at all, e.g. `.rt` files compiled with rustc. Nothing shows a proof is checked. |

## Rules

Full list with examples: [docs/rules](docs/rules/README.md).

| | Rules |
|---|---|
| **Trust surface** (RA1xx) | `proved = False`, `unproved` modules and tests, `proves_on_build = False`, classical axioms, postulates, foreign axioms, contract-less `safe` imports, unstarred raw-pointer imports, `extern "Rattle"` hypotheses, `asm fn`, `main` with no contract, Rust dialect |
| **Contract footguns** (RA2xx) | constant in a pattern, suffixed or signed literal in a pattern, `--` comment in a clause, `.new` in a precondition (forms the compiler misses), equality through a cell or lock, `spec` that silently drops `#![total]`, variant in a `let` pattern, unspaced operator patterns |
| **Diff mode** (RA3xx) | new trust assumption, `ensures` removed, `ensures`/`spec` changed, `requires` added, mark dropped, contract deleted |

Every rule links to the paragraph of Rattle's own documentation that motivates it ([THREAT_MODEL.md](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md), [THREAT_MODEL_DETAILS.md § Contracts that mislead](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL_DETAILS.md), the [FFI guide](https://github.com/anthropics/rattle/blob/main/rattle/compiler/backend/abi/ffi/README.md)), so you can check the reasoning instead of trusting this tool.

## For AI agents

Rattle is meant to be written by models, so this repo is built to be used by them.

- **Agent Skill:** [skills/rattle-assure/SKILL.md](skills/rattle-assure/SKILL.md), in the same Agent Skills format as Rattle's own `skills/rattle`. Copy it next to those.
- **MCP server:** `rattle-assure-mcp` exposes `rattle_audit`, `rattle_diff`, `rattle_explain_rule` and `rattle_list_rules` over stdio, with no dependencies.
  ```sh
  claude mcp add rattle-assure -- rattle-assure-mcp
  ```
- **JSON output:** every finding carries `rule`, `severity`, `path`, `line`, `why`, `source` and a `docs` link.
- **[AGENTS.md](AGENTS.md)**, **[llms.txt](llms.txt)** and **[llms-full.txt](llms-full.txt)** give context in one fetch.

The loop that matters for an agent writing Rattle:

```sh
# after editing proofs, before saying "done"
rattle-assure . --base HEAD -f json    # must report nothing you weren't asked to change
rattle-assure . --skip-tests --no-info # list what the result still assumes
```

## In CI

```yaml
# .github/workflows/rattle-assure.yml
on: [pull_request]
permissions: { contents: read, security-events: write }
jobs:
  trust:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - uses: EuanSmith2/rattle-assure@v0.1.0
        with:
          base: origin/${{ github.base_ref }}
          fail-on: high
```

Or [pre-commit](https://pre-commit.com): `repo: https://github.com/EuanSmith2/rattle-assure`, hook `rattle-assure`.

## Rattle's own repository, audited

Run on [anthropics/rattle](https://github.com/anthropics/rattle) at `3237c14` (17 Dec 2026): 7,587 files, 74,047 contract clauses, 2,277 Rattle targets, 308 foreign imports.

- **No contract footgun fires on the library or compiler.** The only RA2xx hits are in upstream's own test cases written to exercise those footguns (`refused_names.rt`).
- With `--skip-tests`, 8 targets set `proved = False`, all of them developer tools or test harnesses (`rattle_format`, `frames`, `stack_depth`, `listing`, `test_harness`, …).
- `std`, `core` and `alloc` list `unproved` modules (`string-unproved`, `vec-unproved`, `error-unproved`, …). A program that needs them gets no verdict.
- The `rattle` compiler binary takes `antt` as a foreign axiom: 125 imports in `compiler/antt/src/facade.rt`. That matches the upstream README: theorems about the compiler "do not strictly carry over to the `rattle` executable since it statically links AnTT".

Full report: [reports/anthropics-rattle.md](reports/anthropics-rattle.md).

## Limits

- Static analysis of text. It doesn't run AnTT, so it can't see what a tactic proves, and a rule can miss a form or flag a correct one. Every finding is a pointer to read, not a verdict on the code.
- After a real build, `NAME.verdict.axioms` is the authoritative list of what a program assumes. Read it. Reading those files is next on the roadmap.
- It doesn't check the trusted base itself (AnTT, the front end, the x86 model). See upstream's threat model for that.

## Contributing

Issues and PRs are welcome, especially new footguns from Rattle's threat model, false positives with a minimal example, and real-world projects to test against. Run the tests with `python3 -m unittest discover tests`.

## ⭐

If this caught your agent cutting a corner, or you just want it around when it does, star the repo. It's how other people writing Rattle find it.

## License

Apache-2.0. Test fixtures under `tests/fixtures/upstream` are copied from [anthropics/rattle](https://github.com/anthropics/rattle) (Apache-2.0, © 2026 Anthropic PBC); see [NOTICE](NOTICE).

<!-- Keywords: Rattle language, Anthropic Rattle, Rattle programming language, AnTT, formal verification, verified compiler, proof audit, trusted computing base, axioms, FFI contracts, verified Rust, AI-written code, Claude, agent skill, MCP server, SARIF, static analysis -->
