# rattle-assure rules

Every rule cites the part of Rattle's own threat model or agent skill that motivates it.

## Trust surface: what the build assumes

| Rule | Name | Severity | What it means |
|---|---|---|---|
| [RA100](RA100.md) | `no-proved-targets` | high | No Rattle Bazel target was found, so nothing shows that a build checks any proof. |
| [RA101](RA101.md) | `proved-false` | high | A target sets `proved = False`: building it checks no proofs, and even safe code can corrupt memory. |
| [RA102](RA102.md) | `unproved-modules` | medium | Modules listed in `unproved` are left out of the crate's theorem. |
| [RA103](RA103.md) | `unproved-tests` | low | Test modules listed in `unproved_tests` are not proved. |
| [RA104](RA104.md) | `proofs-not-checked-on-build` | low | `proves_on_build = False`: only a theorem_test or a verdict checks this crate's proofs. |
| [RA105](RA105.md) | `classical-axiom` | medium | The crate opts into a classical axiom; AnTT's consistency with it is expected but unproved. |
| [RA106](RA106.md) | `library-postulate` | high | The crate assumes a postulate from an AnTT library; a false one proves any contract. |
| [RA107](RA107.md) | `foreign-axiom` | high | A foreign function's contract is taken as an axiom; one false axiom voids every guarantee, memory safety included. |
| [RA108](RA108.md) | `unresolved-axioms` | medium | The `axioms` attribute is computed; read the build file to see what the crate assumes. |
| [RA110](RA110.md) | `import-without-contract` | high | A `safe` import with no clause is assumed safe at any arguments, to return valid values and never exit. |
| [RA111](RA111.md) | `raw-pointer-import-unstarred` | high | An import that takes a raw pointer and has no starred clause is assumed to touch nothing behind it. |
| [RA112](RA112.md) | `import` | medium | A foreign import; its contract is an axiom that no proof checks. |
| [RA113](RA113.md) | `rattle-extern-hypothesis` | medium | An `extern "Rattle"` function's contract is a hypothesis until a later crate's verdict discharges it. |
| [RA114](RA114.md) | `asm-fn` | info | An `asm fn`. Rattle proves assembly against its x86 model, but a verdict with foreign axioms refuses it, so this program can't also call C. |
| [RA115](RA115.md) | `unsafe-blocks` | info | Unsafe blocks are proved in a proved build, but carry no guarantee in an unproved one. |
| [RA116](RA116.md) | `main-without-contract` | info | `main` has no `ensures` or `limited_to`: a verified build rules out undefined behavior, but claims nothing about output. |
| [RA117](RA117.md) | `rust-dialect` | info | A Rust-dialect crate: functions default to `#[unconfined]` and may do any IO. |

## Contract footguns: clauses that say less than they read

| Rule | Name | Severity | What it means |
|---|---|---|---|
| [RA200](RA200.md) | `constant-in-pattern` | medium | A bare constant name in a clause binds a new variable, so `Some LIMIT` matches any `Some`. Write `types.LIMIT`. |
| [RA201](RA201.md) | `literal-in-pattern` | medium | A suffixed, signed or quoted literal in a clause pattern binds a variable: `Some 1u8` matches any `Some`. |
| [RA202](RA202.md) | `comment-in-clause` | medium | `--` starts an AnTT comment, so the rest of this clause line is ignored. |
| [RA203](RA203.md) | `new-in-precondition` | medium | A `.new` in a precondition or invariant can make the contract empty, and this form is one the compiler's check misses. |
| [RA204](RA204.md) | `equality-through-cell` | medium | A clause sees nothing inside a cell, lock or atomic, so this equality says less than it reads. |
| [RA205](RA205.md) | `spec-drops-total` | medium | A `spec` ending in `requires run ensures` replaces the crate's `#![total]` or `#![never_panics]` with no `#[partial]` mark. |
| [RA206](RA206.md) | `variant-in-let-pattern` | medium | A variant path or suffixed literal in a clause `let` pattern binds a variable and tests nothing. |
| [RA207](RA207.md) | `unspaced-operator-pattern` | low | An operator with no spaces around it is part of a name, so `x∷[]` or `n+1` is a single variable. |

## Diff mode: what a change gave up (`--base REF`)

| Rule | Name | Severity | What it means |
|---|---|---|---|
| [RA300](RA300.md) | `new-trust-assumption` | high | This change adds an unproved target or module, an axiom, or an unchecked foreign import. |
| [RA301](RA301.md) | `postcondition-removed` | high | This change removes an `ensures` clause, so the function now promises less. |
| [RA302](RA302.md) | `postcondition-changed` | medium | This change edits an `ensures` or `spec`; check the new one says at least as much. |
| [RA303](RA303.md) | `precondition-added` | medium | This change adds or edits a `requires`, so every caller must now prove more. |
| [RA304](RA304.md) | `mark-dropped` | high | This change drops `#[total]`/`#[never_panics]` or adds `#[partial]`/`#[unconfined]`. |
| [RA305](RA305.md) | `contract-deleted` | low | A function that had a contract is gone or renamed. |
