# Working with rattle-assure

You are probably here for one of two reasons.

## 1. You are writing or reviewing Rattle code

Use this tool to check what your Rattle program actually proves. Read [skills/rattle-assure/SKILL.md](skills/rattle-assure/SKILL.md) for the full loop. In short:

```sh
python3 -m rattle_assure PATH --base HEAD -f json        # after editing: what did your change give up?
python3 -m rattle_assure PATH --skip-tests --no-info     # before saying "verified": what does it assume?
python3 -m rattle_assure --explain RA200                 # what a finding means and how to fix it
```

Rules for you:

- `rattle_diff` / `--base` must come back empty unless a person asked you to change a contract, a mark, `axioms`, `unproved` or `proved`. Rattle's own skill says never to get a pass by weakening a contract, strengthening a `requires`, or adding `proved = False`, `unproved` or `axioms`.
- Fix a finding at its cause. Never silence one by adding an axiom or moving code into `unproved`.
- When you report your work, include the verdict line and every high finding. Don't say "verified" if the verdict is `no-proof-evidence`, `unproved` or `partially-proved`.
- This is static analysis. After a real `bazel build`, also read `NAME.verdict.axioms`, which is authoritative.

## 2. You are changing rattle-assure itself

- Python 3.10+, standard library only. No dependencies, ever: it has to run anywhere an agent does.
- Layout: `rattle_assure/lexer.py` (masks comments and literals, keeps offsets), `bazel.py` (build files), `source.py` (functions, clauses, extern blocks), `checks.py` (rules, `audit()`), `diff.py` (`--base`), `explain.py` (per-rule guidance), `report.py` (text, JSON, Markdown, SARIF), `mcp.py` (stdio MCP server), `cli.py`.
- A new rule needs: an entry in `RULES` (`checks.py`) that cites the upstream document behind it, guidance in `explain.py`, a firing case in `tests/fixtures/footguns`, a lookalike-correct case in `tests/fixtures/clean`, then `python3 tools/gen_docs.py`.
- Keep false positives near zero. Before merging a rule, run it on a checkout of anthropics/rattle: it must not fire on `library/` or `compiler/` outside their tests, unless the hit is a real issue you can explain.
- Never invent Rattle or AnTT syntax in examples. Copy forms from upstream sources (e.g. `elim result [ Ok it ↦ … | Err _ ↦ … ]`).
- Tests: `python3 -m unittest discover tests`.
