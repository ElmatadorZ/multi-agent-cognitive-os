"""
core/safe_math.py — deterministic, safe arithmetic (NO eval)
============================================================
The trust anchor of the Cognitive OS. An AST-based evaluator so an agent computes
EXACTLY instead of guessing numbers. Deterministic, model-free, stdlib only —
never eval()/exec(). This is the "hard" guarantee a pure-prompt skill cannot give.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

import ast
import math
import operator
from typing import Any

__all__ = ["evaluate", "fmt", "MathError"]


class MathError(Exception):
    """Anything outside the safe arithmetic whitelist."""


_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod, ast.Pow: operator.pow}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_FUNCS = {
    "sqrt": math.sqrt, "abs": abs, "round": round, "floor": math.floor,
    "ceil": math.ceil, "exp": math.exp, "log": math.log, "log10": math.log10,
    "log2": math.log2, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "min": min, "max": max, "pow": pow, "factorial": math.factorial,
    "gcd": math.gcd, "hypot": math.hypot, "degrees": math.degrees,
    "radians": math.radians,
}
_CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}
_MAX_EXP = 1_000
_MAX_FACT = 1_000


def _preprocess(expr: str) -> str:
    expr = (expr or "").strip()
    if not expr:
        raise MathError("empty expression")
    # strip thousands separators only at paren-depth 0 (min(1,200) keeps its comma)
    out, depth = [], 0
    for i, ch in enumerate(expr):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif ch == "," and depth == 0:
            prev = expr[i - 1] if i > 0 else ""
            grp = expr[i + 1:i + 4]
            after = expr[i + 4] if i + 4 < len(expr) else ""
            if prev.isdigit() and len(grp) == 3 and grp.isdigit() and not after.isdigit():
                continue
        out.append(ch)
    return "".join(out).replace("×", "*").replace("÷", "/")


def _eval(node: ast.AST) -> Any:
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise MathError(f"disallowed constant: {node.value!r}")
        return node.value
    if isinstance(node, ast.BinOp):
        op = _BIN.get(type(node.op))
        if op is None:
            raise MathError(f"operator not allowed: {type(node.op).__name__}")
        a, b = _eval(node.left), _eval(node.right)
        if type(node.op) is ast.Pow and (abs(b) > _MAX_EXP or abs(a) > 1e12):
            raise MathError("exponent too large")
        if type(node.op) in (ast.Div, ast.FloorDiv, ast.Mod) and b == 0:
            raise MathError("division by zero")
        return op(a, b)
    if isinstance(node, ast.UnaryOp):
        op = _UNARY.get(type(node.op))
        if op is None:
            raise MathError(f"unary op not allowed: {type(node.op).__name__}")
        return op(_eval(node.operand))
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCS:
            raise MathError(f"function not allowed: {getattr(node.func, 'id', '?')}")
        if node.keywords:
            raise MathError("keyword args not allowed")
        args = [_eval(a) for a in node.args]
        if node.func.id == "factorial" and (not args or args[0] > _MAX_FACT or args[0] < 0):
            raise MathError("factorial out of range")
        return _FUNCS[node.func.id](*args)
    if isinstance(node, ast.Name):
        if node.id in _CONSTS:
            return _CONSTS[node.id]
        raise MathError(f"unknown name: {node.id}")
    raise MathError(f"disallowed syntax: {type(node).__name__}")


def evaluate(expr: str) -> float:
    """Evaluate a whitelisted arithmetic expression, or raise MathError."""
    try:
        tree = ast.parse(_preprocess(expr), mode="eval")
    except SyntaxError as e:
        raise MathError(f"cannot parse: {e.msg}")
    return _eval(tree)


def fmt(x: Any) -> str:
    try:
        if isinstance(x, bool):
            return str(x)
        if isinstance(x, int):
            return str(x)
        if isinstance(x, float) and x == int(x) and abs(x) < 1e15:
            return str(int(x))
        return f"{x:.10g}"
    except Exception:
        return str(x)
