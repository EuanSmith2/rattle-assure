"""A Model Context Protocol server over stdio, with no dependencies.

Tools: rattle_audit, rattle_diff, rattle_explain_rule, rattle_list_rules.

    claude mcp add rattle-assure -- rattle-assure-mcp
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import __version__
from .checks import RULES, SEVERITIES, audit
from .explain import explain
from .report import to_json

PROTOCOL = "2025-06-18"

TOOLS = [
    {
        "name": "rattle_audit",
        "description": (
            "Audit a Rattle project (Anthropic's verified, Rust-like language) and report what it actually proves: "
            "targets built with proved = False, unproved modules, axioms, foreign (C/Rust) contracts taken as axioms, "
            "and contract clauses that say less than they read (e.g. `Some LIMIT` binding a variable, `--` comments). "
            "Run it before claiming a Rattle program is verified."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Folder of the repository or crate."},
                "min_severity": {"type": "string", "enum": list(SEVERITIES), "default": "low"},
                "limit": {"type": "integer", "default": 100, "description": "Most findings to return."},
            },
            "required": ["path"],
        },
    },
    {
        "name": "rattle_diff",
        "description": (
            "Compare a Rattle project against a git ref and report only what the change did: new axioms, new "
            "unproved code, removed or edited `ensures`, added `requires`, dropped #[total]. Run it after editing "
            "proofs to check that you didn't get a pass by weakening the spec."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "base": {"type": "string", "description": "Git ref to compare with, e.g. HEAD or origin/main."},
            },
            "required": ["path", "base"],
        },
    },
    {
        "name": "rattle_explain_rule",
        "description": "Explain a rattle-assure rule (RA100–RA305): why it matters, a flagged example, the fix.",
        "inputSchema": {"type": "object", "properties": {"rule": {"type": "string"}}, "required": ["rule"]},
    },
    {
        "name": "rattle_list_rules",
        "description": "List every rattle-assure rule with its severity and one-line summary.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _filter(report, min_severity: str, limit: int) -> dict:
    data = json.loads(to_json(report))
    cut = SEVERITIES.index(min_severity)
    data["findings"] = [f for f in data["findings"] if SEVERITIES.index(f["severity"]) <= cut][: max(1, limit)]
    return data


def call_tool(name: str, args: dict) -> dict:
    if name == "rattle_list_rules":
        return {"rules": [{"id": r.id, "name": r.name, "severity": r.severity, "summary": r.summary} for r in RULES.values()]}
    if name == "rattle_explain_rule":
        return explain(args["rule"])
    path = Path(args["path"]).expanduser()
    if not path.is_dir():
        raise ValueError(f"{path} is not a directory")
    if name == "rattle_audit":
        return _filter(audit(path), args.get("min_severity", "low"), int(args.get("limit", 100)))
    if name == "rattle_diff":
        from .diff import diff

        return _filter(diff(path, args["base"]), "low", 500)
    raise KeyError(name)


def _handle(msg: dict) -> dict | None:
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:
        return None  # notification
    try:
        if method == "initialize":
            client = msg.get("params", {}).get("protocolVersion", PROTOCOL)
            result = {
                "protocolVersion": client if isinstance(client, str) else PROTOCOL,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "rattle-assure", "version": __version__},
                "instructions": "Use rattle_audit before claiming a Rattle program is verified, and rattle_diff after "
                                "editing proofs. Fix findings at the cause; never silence them by adding axioms, "
                                "`unproved` or `proved = False`.",
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            params = msg.get("params", {})
            try:
                data = call_tool(params.get("name", ""), params.get("arguments") or {})
                result = {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False, indent=1)}],
                          "structuredContent": data, "isError": False}
            except Exception as exc:  # tool errors go back to the model, not the transport
                result = {"content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}], "isError": True}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"unknown method {method}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    except Exception as exc:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": str(exc)}}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        reply = _handle(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
