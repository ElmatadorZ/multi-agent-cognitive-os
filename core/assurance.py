"""
core/assurance.py — the Cognitive Validation / Assurance layer
==============================================================
Deterministic verifiers that check an answer BEFORE it is trusted — the portable
core of SkynetClaw's CVL. Catches wrong arithmetic (single + multi-term), and
flags leaked credentials. Returns findings + a repair prompt + a human-readable
explanation. Deterministic (no eval, no model).

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List

from .safe_math import evaluate as _calc, fmt as _fmt, MathError


@dataclass
class Finding:
    domain: str
    severity: str          # "error" | "warn"
    message: str
    evidence: str = ""


# lookbehind rejects a leading comma too, so a thousands-separated number
# ("2,000") can never start a spurious match at its "000" fragment.
_ARITH_RE = re.compile(
    r"(?<![\w.,+\-*/×÷])(\d[\d,]*\.?\d*)\s*([+\-*/×÷x])\s*(\d[\d,]*\.?\d*)\s*=\s*(\d[\d,]*\.?\d*)")
_PCT_RE = re.compile(r"(?<![\w.,])(\d[\d,]*\.?\d*)\s*%\s*(?:of|ของ)\s*(\d[\d,]*\.?\d*)\s*=\s*(\d[\d,]*\.?\d*)", re.I)
_EXPR_RE = re.compile(
    r"(?<![\w.,])([0-9(][0-9.,()\s]*(?:[+\-*/×÷][0-9.,()\s]+){2,})=\s*([0-9][0-9,]*\.?[0-9]*)")
_SECRETS = [
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "an AWS access key"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36}\b"), "a GitHub token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "an API secret key"),
]


def _num(s: str) -> float:
    return float(str(s).replace(",", "").strip())


def _close(a: float, b: float) -> bool:
    return abs(a - b) <= max(1e-6, abs(a) * 0.001)


def assure(text: str) -> Dict[str, Any]:
    """Verify a candidate answer. Returns {ok, findings[], repair_prompt, explanation}."""
    findings: List[Finding] = []
    t = text or ""

    # binary arithmetic
    for m in _ARITH_RE.finditer(t):
        try:
            a, op, b, stated = _num(m.group(1)), m.group(2), _num(m.group(3)), _num(m.group(4))
        except Exception:
            continue
        op = {"×": "*", "÷": "/", "x": "*"}.get(op, op)
        try:
            actual = {"+": a + b, "-": a - b, "*": a * b, "/": (a / b if b else None)}.get(op)
        except Exception:
            actual = None
        if actual is not None and not _close(actual, stated):
            findings.append(Finding("reasoning", "error",
                f"{m.group(0)} is incorrect; correct = {_fmt(actual)}.", m.group(0)))

    # percentage
    for m in _PCT_RE.finditer(t):
        try:
            p, base, stated = _num(m.group(1)), _num(m.group(2)), _num(m.group(3))
        except Exception:
            continue
        actual = p / 100.0 * base
        if not _close(actual, stated):
            findings.append(Finding("reasoning", "error",
                f"{m.group(0)} is incorrect; correct = {_fmt(actual)}.", m.group(0)))

    # multi-term expressions
    for m in _EXPR_RE.finditer(t):
        lhs = m.group(1).replace("×", "*").replace("÷", "/").strip()
        try:
            stated = _num(m.group(2))
            actual = _calc(lhs)
        except (MathError, Exception):
            continue
        if not _close(float(actual), stated):
            findings.append(Finding("reasoning", "error",
                f"{lhs} = {m.group(2)} is incorrect; correct = {_fmt(float(actual))}.", m.group(0)[:60]))

    # secret leak
    for rx, label in _SECRETS:
        if rx.search(t):
            findings.append(Finding("safety", "error", f"the response exposes {label} — remove it.", "***"))

    errors = [f for f in findings if f.severity == "error"]
    repair = ""
    if errors:
        repair = "⚠ ASSURANCE — fix before finalizing:\n" + "\n".join(
            f"  · [{f.domain}] {f.message}" for f in errors) + "\nRecompute/correct, then restate."
    explanation = ""
    if findings:
        explanation = f"🧠 Assurance — {len(findings)} finding(s): " + "; ".join(
            f"[{f.domain}] {f.message}" for f in findings[:6])

    return {"ok": not errors,
            "findings": [asdict(f) for f in findings],
            "errors": [asdict(f) for f in errors],
            "repair_prompt": repair,
            "explanation": explanation}
