#!/usr/bin/env python3
"""
scripts/cos.py — the body's command line (JSON in, JSON out)
=============================================================
SKILL.md is the brain: it tells the model *when* to compute, check or deliberate.
This script is the body: it does the computing, checking and deliberating, and
prints one JSON object. The two never merge — the model reads the JSON, it does
not re-derive it.

    python scripts/cos.py calc "1,200*5 + sqrt(144)"
    python scripts/cos.py assure "Total: 1,000+2,000+3,000 = 7,000"
    python scripts/cos.py decide '{"options":["A","B"],"criteria":["cost","speed"],
                                   "weights":[0.6,0.4],"scores":{"A":[8,5],"B":[6,9]}}'
    python scripts/cos.py council "Should we expand?" "Draft answer text…"
    python scripts/cos.py selftest

Exit codes: 0 ok · 1 the check found a problem (assure/council rejected) · 2 bad input.
Standard library only. Runs from any working directory.

License: Apache-2.0 — ElmatadorZ
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from core.safe_math import MathError, evaluate, fmt  # noqa: E402
from core.assurance import assure  # noqa: E402
from engines.decision_matrix import decide  # noqa: E402
from orchestrator.council import Council  # noqa: E402

USAGE = "usage: cos.py {calc EXPR | assure TEXT | decide JSON | council TASK [DRAFT] | selftest}"


def _out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))
    return code


def cmd_calc(expr):
    try:
        value = evaluate(expr)
    except MathError as exc:
        return _out({"ok": False, "error": str(exc), "expression": expr}, 2)
    return _out({"ok": True, "expression": expr, "value": value, "formatted": fmt(value),
                 "determinism": "D"})


def cmd_assure(text):
    r = assure(text)
    return _out(r, 0 if r["ok"] else 1)


def cmd_decide(raw):
    try:
        spec = json.loads(raw)
        result = decide(spec["options"], spec["criteria"], spec["weights"], spec["scores"])
    except (ValueError, KeyError, TypeError) as exc:
        return _out({"ok": False, "error": f"bad decide spec: {exc}"}, 2)
    return _out({"ok": True, **result, "determinism": "D (given the weights and scores you supplied)"})


def cmd_council(task, draft):
    from adapter import auto_adapter
    v = Council(llm=auto_adapter()).deliberate(task, draft_answer=draft)
    return _out(v, 1 if v["verdict"] == "REJECT" else 0)


def cmd_selftest():
    checks = {
        "calc": evaluate("1,000+2,000+3,000") == 6000,
        "assure_catches_error": not assure("1,000+2,000+3,000 = 7,000")["ok"],
        "assure_passes_correct": assure("1,000+2,000+3,000 = 6,000")["ok"],
        "decide": decide(["A", "B"], ["x"], [1.0], {"A": [9], "B": [3]})["winner"] == "A",
        "council_rejects_wrong": Council().deliberate("t", "2+2 = 5")["verdict"] == "REJECT",
        "council_never_accepts_empty": Council().deliberate("t", "")["verdict"] != "ACCEPT",
    }
    ok = all(checks.values())
    return _out({"ok": ok, "checks": checks}, 0 if ok else 1)


def main(argv):
    if not argv:
        print(USAGE, file=sys.stderr)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "calc" and args:
        return cmd_calc(" ".join(args))
    if cmd == "assure" and args:
        return cmd_assure(" ".join(args))
    if cmd == "decide" and args:
        return cmd_decide(" ".join(args))
    if cmd == "council" and args:
        return cmd_council(args[0], " ".join(args[1:]))
    if cmd == "selftest":
        return cmd_selftest()
    print(USAGE, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
