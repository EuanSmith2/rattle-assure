"""Diff mode: what did this change do to the trust surface and the contracts?

Rattle's own agent skill says never to get a proof through by weakening a contract, strengthening a
`requires`, or adding `proved = False`, `unproved` or `axioms`. This module catches exactly those
moves by auditing the base revision and the working tree and comparing them.
"""

from __future__ import annotations

import io
import subprocess
import tarfile
import tempfile
from pathlib import Path

from .checks import Finding, Report, audit

TRUST_RULES = {"RA101", "RA102", "RA103", "RA104", "RA105", "RA106", "RA107", "RA108", "RA110", "RA111", "RA113"}


def _git(repo: Path, *args: str, binary: bool = False):
    out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True)
    return out.stdout if binary else out.stdout.decode().strip()


def audit_ref(path: Path, ref: str) -> Report:
    """Audit `path` as it was at git `ref`, from an archive, without touching the working tree."""
    path = path.resolve()
    top = Path(_git(path, "rev-parse", "--show-toplevel"))
    sub = path.relative_to(top).as_posix() if path != top else "."
    data = _git(top, "archive", "--format=tar", ref, "--", sub, binary=True)
    with tempfile.TemporaryDirectory(prefix="rattle-assure-base-") as tmp:
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            try:
                tar.extractall(tmp, filter="data")
            except TypeError:  # Python without extraction filters
                tar.extractall(tmp)
        root = Path(tmp) / sub
        if not root.exists():
            root.mkdir(parents=True)
        report = audit(root)
    return report


def _key(f: Finding) -> tuple[str, str, str]:
    return (f.rule, f.path, f.message)


def compare(base: Report, head: Report, base_name: str) -> list[Finding]:
    out: list[Finding] = []
    before = {_key(f) for f in base.findings}
    for f in head.findings:
        if f.rule in TRUST_RULES and _key(f) not in before:
            out.append(Finding("RA300", f.path, f.line, f"new since {base_name}: {f.rule} {f.message}", target=f.target,
                               snippet=f.snippet))

    for key, old in base.contracts.items():
        new = head.contracts.get(key)
        path, _, rest = key.partition("::")
        name = rest.rsplit("#", 1)[0]
        has_contract = any(old[k] for k in ("requires", "ensures", "spec", "other"))
        if new is None:
            if has_contract:
                out.append(Finding("RA305", path, old["line"], f"`{name}` and its contract are gone since {base_name}"))
            continue
        line = new["line"]
        lost = [e for e in old["ensures"] if e not in new["ensures"]]
        if lost:
            if len(new["ensures"]) < len(old["ensures"]):
                out.append(Finding("RA301", path, line,
                                   f"`{name}` lost an `ensures` since {base_name}: `{lost[0][:100]}`"))
            else:
                out.append(Finding("RA302", path, line,
                                   f"`{name}`'s `ensures` changed since {base_name}; check it says at least as much: "
                                   f"was `{lost[0][:100]}`"))
        gained = [r for r in new["requires"] if r not in old["requires"]]
        if gained:
            out.append(Finding("RA303", path, line, f"`{name}` has a new or changed `requires` since {base_name}: "
                                                    f"`{gained[0][:100]}`"))
        if old["spec"] != new["spec"] and old["spec"]:
            out.append(Finding("RA302", path, line, f"`{name}`'s `spec` changed since {base_name}"))
        dropped = [m for m in old["marks"] if m in ("total", "never_panics") and m not in new["marks"]]
        added = [m for m in new["marks"] if m in ("partial", "unconfined") and m not in old["marks"]]
        if dropped or added:
            change = ", ".join([f"dropped #[{m}]" for m in dropped] + [f"added #[{m}]" for m in added])
            out.append(Finding("RA304", path, line, f"`{name}` {change} since {base_name}"))
    return out


def diff(path: Path, base_ref: str) -> Report:
    head = audit(path)
    base = audit_ref(path, base_ref)
    findings = compare(base, head, base_ref)
    from .checks import SEVERITIES

    order = {s: i for i, s in enumerate(SEVERITIES)}
    findings.sort(key=lambda f: (order[f.severity], f.rule, f.path, f.line))
    report = Report(root=head.root, findings=findings, targets=head.targets, files_scanned=head.files_scanned,
                    clauses_scanned=head.clauses_scanned, imports=head.imports, contracts=head.contracts, base=base_ref)
    return report
