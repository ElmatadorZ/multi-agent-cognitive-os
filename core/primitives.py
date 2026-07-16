"""
core/primitives.py — the Cognitive ISA
======================================
The smallest recomposable cognitive operations. Capabilities compose from these.
Each primitive declares a determinism class:
    D = deterministic (may drive/gate a conclusion)
    P = probabilistic (advisory, must carry uncertainty)
    M = model-backed judgment (advisory only)

Trust flows from the atoms: a conclusion is only as trustworthy as its
least-deterministic primitive. The deterministic primitives here are REAL
(reproducible); the P/M ones are declared contracts a host model fulfils.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from .safe_math import evaluate as _calc, fmt as _fmt, MathError


@dataclass
class Primitive:
    name: str
    determinism: str          # "D" | "P" | "M"
    signature: str
    run: Optional[Callable] = None   # deterministic primitives are executable

    @property
    def deterministic(self) -> bool:
        return self.determinism == "D"


# ── Deterministic primitives (real, executable) ──────────────────────────────
def calculate(expression: str) -> Dict[str, Any]:
    """Compute an arithmetic expression exactly."""
    try:
        v = _calc(expression)
        return {"ok": True, "value": v, "shown": f"{expression} = {_fmt(v)}"}
    except MathError as e:
        return {"ok": False, "error": str(e)}


def compare(a: float, b: float) -> Dict[str, Any]:
    return {"ok": True, "order": (a > b) - (a < b), "delta": a - b}


def rank(items: List[Dict[str, Any]], key: str, descending: bool = True) -> List[Dict[str, Any]]:
    return sorted(items, key=lambda it: it.get(key, 0), reverse=descending)


def aggregate(values: List[float]) -> Dict[str, Any]:
    if not values:
        return {"ok": False, "error": "empty"}
    n = len(values)
    total = sum(values)
    mean = total / n
    return {"ok": True, "n": n, "sum": total, "mean": mean,
            "min": min(values), "max": max(values)}


def normalize(values: List[float]) -> List[float]:
    lo, hi = min(values), max(values)
    if hi == lo:
        return [1.0 for _ in values]
    return [(v - lo) / (hi - lo) for v in values]


def filter_items(items: List[Dict[str, Any]], predicate: Callable[[Dict], bool]) -> List[Dict]:
    return [it for it in items if predicate(it)]


# ── The registry (the instruction set) ───────────────────────────────────────
REGISTRY: Dict[str, Primitive] = {
    "Calculate": Primitive("Calculate", "D", "expression -> value", lambda e: calculate(e)),
    "Compare":   Primitive("Compare", "D", "a,b -> order+delta", lambda a, b: compare(a, b)),
    "Rank":      Primitive("Rank", "D", "items,key -> ordered", rank),
    "Aggregate": Primitive("Aggregate", "D", "set -> summary", aggregate),
    "Normalize": Primitive("Normalize", "D", "values -> scaled", normalize),
    "Filter":    Primitive("Filter", "D", "set,pred -> subset", filter_items),
    # declared (host-model-backed) primitives — advisory
    "Estimate":  Primitive("Estimate", "P", "partial -> value+range"),
    "Predict":   Primitive("Predict", "P", "history -> future+dist"),
    "Classify":  Primitive("Classify", "M", "item -> label+conf"),
    "Infer":     Primitive("Infer", "M", "premises -> conclusion"),
    "Summarize": Primitive("Summarize", "M", "text -> shorter"),
    "Explain":   Primitive("Explain", "M", "state -> rationale"),
    "Verify":    Primitive("Verify", "D", "claim,truth -> bool+evidence"),
    "Recall":    Primitive("Recall", "D", "query -> records"),
    "Score":     Primitive("Score", "D", "item,rubric -> number"),
    "Detect":    Primitive("Detect", "D", "signal,pattern -> hit+span"),
}


def least_deterministic(*primitive_names: str) -> str:
    """Trust-propagation law: a composition is as trustworthy as its weakest atom."""
    order = {"D": 0, "P": 1, "M": 2}
    worst = "D"
    for nm in primitive_names:
        p = REGISTRY.get(nm)
        if p and order[p.determinism] > order[worst]:
            worst = p.determinism
    return worst
