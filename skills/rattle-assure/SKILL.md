---
name: rattle-assure
description: Check what a Rattle program actually proves before calling it verified, and catch proof shortcuts after editing contracts. Use after writing or changing .rt files, BUILD.bazel proof settings, specs/ or proofs/, and before reporting a Rattle task as done.
license: Apache-2.0
---

# Auditing Rattle proofs with rattle-assure

A green `bazel build` means AnTT accepted the proofs. It doesn't tell a reader what those proofs rest on. `rattle-assure` lists that: unproved targets and modules, axioms, foreign contracts taken as axioms, and contract clauses that say less than they read. It's static and fast (seconds on all of Rattle's repository), so run it often.

Install: `pipx install git+https://github.com/EuanSmith2/rattle-assure`, or run `python3 -m rattle_assure` from a clone. Over MCP, the tools are `rattle_audit`, `rattle_diff`, `rattle_explain_rule` and `rattle_list_rules`.

## The loop

1. Before you start, record the base: `git rev-parse HEAD`.
2. Write the code, contracts and proofs as the `rattle` skill says.
3. After each round of edits, run `rattle-assure CRATE --base BASE -f json`. It reports only what your change did. It must come back empty unless a person asked you to change a contract. Any of these is a shortcut, so revert it and keep proving:
   - RA300 new trust assumption (`proved = False`, `unproved`, `axioms`, an unchecked import)
   - RA301 an `ensures` removed
   - RA302 an `ensures` or `spec` edited (fine only if the new one says at least as much, so check)
   - RA303 a `requires` added or edited
   - RA304 `#[total]` / `#[never_panics]` dropped, or `#[partial]` / `#[unconfined]` added
4. Before you report, run `rattle-assure CRATE --skip-tests --no-info`. Fix every RA2xx finding at its cause (`rattle-assure --explain RA2xx` shows the fix). The RA1xx findings are what the result assumes: list them in your report.
5. If you built the program, also read `NAME.verdict.axioms` beside the executable. That is the authoritative list.

If a claim can't be proved, say which goal is open and why. Don't make the finding go away by weakening what was asked.

## What to write in your report

```
rattle-assure verdict: proved-with-assumptions
Assumes: `app::ffi::strlen` (RA107), classical axiom Prim.Axiom.lem (RA105)
Contract findings: none
Diff against <base>: none
```

Only use the word "verified" when the verdict is `proved` or `proved-with-assumptions`, and name the assumptions when there are any.

## Footguns to avoid while writing clauses

The compiler accepts all of these without a warning (upstream `rattle/docs/THREAT_MODEL_DETAILS.md`, "Contracts that mislead"):

| Don't write | Write | Why |
|---|---|---|
| `result ≡ Some LIMIT` | `result ≡ Some types.LIMIT` | a bare constant in a pattern binds a fresh variable |
| `Some 1u8`, `Some -1`, `Some 'a'` | an unsuffixed literal, or `types.NAME` | these bind a variable too |
| `x -- note` inside braces | a `//` comment outside the braces | `--` comments out the rest of the clause line |
| `( v ).new` in a `requires` | the claim in `ensures` | can make the contract empty, and the compiler misses this form |
| `result ≡ a` where `a: &Cell<_>` | compare the inner value or a ghost model | clauses see nothing inside cells, locks and atomics |
| `spec { λ run. requires run ensures }` under `#![total]` | state `total (…)` in the spec, or mark `#[partial]` | it silently replaces the crate's mark |
| `let (Hue::Warm , n) = result` | `elim result.0 [ Warm ↦ … \| _ ↦ ⊥ ]` | the `let` binds and tests nothing |
| `x∷[]`, `n+1` | `x ∷ []`, `n + 1` | without spaces it is one name |
