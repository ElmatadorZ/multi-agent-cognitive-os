"""
engines/decision_matrix.py — deterministic weighted-criteria decision engine (CAF)
=================================================================================
The first Cognitive Analysis Framework engine: a decision is COMPUTED, not narrated
in prose. Given options × criteria × weights × scores, it returns a ranked result
with the full computation trace — auditable, reproducible.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

from typing import Any, Dict, List


def decide(options: List[str], criteria: List[str], weights: List[float],
           scores: Dict[str, List[float]]) -> Dict[str, Any]:
    """
    options : names, e.g. ["A", "B"]
    criteria: names, e.g. ["cost", "speed", "risk"]
    weights : per-criterion, aligned to `criteria` (any positive scale — normalized)
    scores  : {option: [score per criterion]}, each score 0..10
    Returns a ranked result + trace; raises ValueError on malformed input.
    """
    if not options or not criteria:
        raise ValueError("options and criteria are required")
    if len(weights) != len(criteria):
        raise ValueError("weights must align with criteria")
    if any(w < 0 for w in weights):
        raise ValueError("weights must be non-negative")
    wsum = sum(weights)
    if wsum <= 0:
        raise ValueError("weights sum to zero")
    norm_w = [w / wsum for w in weights]

    ranked: List[Dict[str, Any]] = []
    trace: List[str] = []
    for opt in options:
        row = scores.get(opt)
        if row is None or len(row) != len(criteria):
            raise ValueError(f"option '{opt}' is missing/mismatched scores")
        contrib = [round(s * w, 4) for s, w in zip(row, norm_w)]
        total = round(sum(contrib), 4)
        ranked.append({"option": opt, "total": total,
                       "breakdown": dict(zip(criteria, contrib))})
        trace.append(f"{opt}: " + " + ".join(
            f"{s}×{round(w,3)}" for s, w in zip(row, norm_w)) + f" = {total}")

    ranked.sort(key=lambda r: r["total"], reverse=True)
    winner = ranked[0]
    margin = round(winner["total"] - ranked[1]["total"], 4) if len(ranked) > 1 else winner["total"]

    return {
        "ok": True,
        "winner": winner["option"],
        "winner_score": winner["total"],
        "margin": margin,                       # how decisive (small margin ⇒ sensitivity matters)
        "ranking": ranked,
        "normalized_weights": dict(zip(criteria, [round(w, 4) for w in norm_w])),
        "trace": trace,
        "note": ("decisive" if margin >= 0.5 else "close — run a sensitivity check"),
    }
