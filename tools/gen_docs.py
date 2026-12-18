"""Regenerate docs/rules/*.md and llms-full.txt from the rule table. Run: python3 tools/gen_docs.py"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rattle_assure import __version__  # noqa: E402
from rattle_assure.checks import RULES  # noqa: E402
from rattle_assure.explain import explain, explain_markdown  # noqa: E402

GROUPS = [
    ("Trust surface: what the build assumes", "RA1"),
    ("Contract footguns: clauses that say less than they read", "RA2"),
    ("Diff mode: what a change gave up (`--base REF`)", "RA3"),
]


def main() -> None:
    rules_dir = ROOT / "docs" / "rules"
    rules_dir.mkdir(parents=True, exist_ok=True)
    for rid in RULES:
        (rules_dir / f"{rid}.md").write_text(explain_markdown(rid), encoding="utf-8")

    index = ["# rattle-assure rules", "",
             "Every rule cites the part of Rattle's own threat model or agent skill that motivates it.", ""]
    for title, prefix in GROUPS:
        index += [f"## {title}", "", "| Rule | Name | Severity | What it means |", "|---|---|---|---|"]
        for r in RULES.values():
            if r.id.startswith(prefix):
                index.append(f"| [{r.id}]({r.id}.md) | `{r.name}` | {r.severity} | {r.summary} |")
        index.append("")
    (rules_dir / "README.md").write_text("\n".join(index), encoding="utf-8")

    llms = [(ROOT / "llms.txt").read_text(encoding="utf-8").rstrip(), "", "---", "",
            f"# Full rule reference (rattle-assure {__version__})", ""]
    for rid in RULES:
        e = explain(rid)
        llms += [f"## {e['id']} {e['name']} ({e['severity']})", "", e["summary"], "",
                 "Flagged:", "", "```", e["bad"], "```", "", "Instead:", "", "```", e["good"], "```", "",
                 f"Fix: {e['fix']}", "", f"Source: {e['source']}", ""]
    (ROOT / "llms-full.txt").write_text("\n".join(llms), encoding="utf-8")
    print(f"wrote {len(RULES)} rule pages, docs/rules/README.md and llms-full.txt")


if __name__ == "__main__":
    main()
