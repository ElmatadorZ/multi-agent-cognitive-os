"""
core/capability.py — capability model + computed maturity
=========================================================
Capabilities are the first-class units; each has a computed maturity score
(never hand-assigned) with a dependency ceiling: a capability is only as mature
as its weakest dependency.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

BANDS = [(0, 39, "Missing"), (40, 69, "Emerging"), (70, 84, "Partial"),
         (85, 94, "Present"), (95, 100, "Trusted")]


def band(score: float) -> str:
    for lo, hi, name in BANDS:
        if lo <= score <= hi:
            return name
    return "Missing"


@dataclass
class Capability:
    name: str
    primitives: List[str] = field(default_factory=list)   # composes-from
    depends_on: List[str] = field(default_factory=list)   # runtime deps (capability names)
    benchmark: float = 0.0        # B 0..100
    validator: float = 0.0        # V 0..100
    coverage: float = 0.0         # C 0..100
    reliability: float = 0.0      # R 0..100

    def raw_score(self) -> float:
        return round(0.35 * self.benchmark + 0.25 * self.validator
                     + 0.20 * self.coverage + 0.20 * self.reliability, 1)

    def gated_score(self) -> float:
        s = self.raw_score()
        # hard gates (the product-formula safety intent)
        if self.validator < 60:
            s = min(s, 69)   # can't be Present
        if self.reliability < 70:
            s = min(s, 84)
        if self.coverage < 50:
            s = min(s, 69)
        return s


class CapabilityRegistry:
    def __init__(self):
        self.caps: Dict[str, Capability] = {}

    def add(self, cap: Capability) -> None:
        self.caps[cap.name] = cap

    def effective_score(self, name: str, _seen=None) -> float:
        """gated score capped by the weakest dependency (dependency ceiling)."""
        _seen = _seen or set()
        if name in _seen or name not in self.caps:
            return 100.0
        _seen.add(name)
        cap = self.caps[name]
        score = cap.gated_score()
        for dep in cap.depends_on:
            score = min(score, self.effective_score(dep, _seen))
        return round(score, 1)

    def maturity(self, name: str) -> Dict[str, object]:
        s = self.effective_score(name)
        return {"capability": name, "score": s, "band": band(s),
                "raw": self.caps[name].raw_score() if name in self.caps else 0}
