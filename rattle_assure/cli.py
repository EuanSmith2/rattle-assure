"""Command line: `rattle-assure [PATH] [--format text|json|markdown|sarif] [--fail-on SEVERITY]`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .checks import RULES, SEVERITIES, audit
from .report import to_json, to_markdown, to_sarif, to_text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="rattle-assure",
        description="Audit what a Rattle project actually proves: unproved code, axioms, foreign contracts "
        "and contract patterns that say less than they read.",
    )
    p.add_argument("path", nargs="?", default=".", help="repository or crate folder (default: .)")
    p.add_argument("-f", "--format", choices=["text", "json", "markdown", "sarif"], default="text")
    p.add_argument("-o", "--output", help="write the report to a file instead of stdout")
    p.add_argument("--fail-on", choices=[*SEVERITIES, "never"], default="never",
                   help="exit 1 if any finding is at or above this severity (default: never)")
    p.add_argument("--base", metavar="REF",
                   help="diff mode: report only what changed since git REF (new axioms, unproved code, "
                        "weakened contracts). Use in CI and after an agent edits proofs")
    p.add_argument("--no-info", action="store_true", help="drop info-level findings")
    p.add_argument("--skip-tests", action="store_true",
                   help="drop findings under tests/, test/, fixtures/, benches/ and examples/ folders")
    p.add_argument("--limit", type=int, default=200, help="text format: findings to print (0 = all)")
    p.add_argument("--rules", action="store_true", help="list every rule and exit")
    p.add_argument("--explain", metavar="RULE", help="explain one rule (e.g. RA200) with a flagged example and the fix")
    p.add_argument("--version", action="version", version=f"rattle-assure {__version__}")
    args = p.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):  # clauses use ≡, ×, → : keep Windows consoles from crashing
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.rules:
        for r in RULES.values():
            print(f"{r.id}  {r.severity:<6}  {r.name:<32} {r.summary}")
        return 0

    if args.explain:
        from .explain import explain_markdown

        try:
            print(explain_markdown(args.explain))
        except KeyError:
            print(f"rattle-assure: no rule {args.explain}; see --rules", file=sys.stderr)
            return 2
        return 0

    root = Path(args.path)
    if not root.is_dir():
        print(f"rattle-assure: {root} is not a directory", file=sys.stderr)
        return 2
    if args.base:
        from .diff import diff

        try:
            report = diff(root, args.base)
        except Exception as exc:  # not a git repo, unknown ref
            print(f"rattle-assure: --base {args.base}: {exc}", file=sys.stderr)
            return 2
    else:
        report = audit(root, include_info=not args.no_info, skip_tests=args.skip_tests)
    if args.format == "json":
        out = to_json(report)
    elif args.format == "markdown":
        out = to_markdown(report)
    elif args.format == "sarif":
        out = to_sarif(report)
    else:
        out = to_text(report, limit=None if args.limit == 0 else args.limit)

    if args.output:
        Path(args.output).write_text(out + "\n", encoding="utf-8")
    else:
        sys.stdout.write(out + "\n")

    if args.fail_on != "never":
        threshold = SEVERITIES.index(args.fail_on)
        if any(SEVERITIES.index(f.severity) <= threshold for f in report.findings):
            return 1
    return 0
