"""
agents/base.py — the specialist agent contract
==============================================
An agent is a cognitive lens: it takes a shared context and returns a structured
contribution (stance + rationale + a calibrated confidence). Agents are host-model
adapters — the `deliberate` hook is where a Claude/GPT/Gemini call is made. The
default implementation is deterministic and offline so the package runs with no keys.

License: Apache-2.0 — ElmatadorZ
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional


@dataclass
class Contribution:
    agent: str
    stance: str                       # e.g. "support" | "oppose" | "revise"
    rationale: str
    confidence: float                 # 0..1 — offline: a fixed prior, NOT calibrated
    evidence: List[str] = field(default_factory=list)


class Agent:
    """A cognitive lens. Override `lens()` to specialize; override `deliberate()`
    to plug in a real model (Claude/GPT/Gemini) via an LLM callable."""

    name: str = "Agent"
    role: str = "generic lens"
    #: priority weight in synthesis (higher = more influence)
    weight: float = 1.0
    #: True for lenses whose offline verdict comes from a deterministic check
    #: (they may gate); False for judgment lenses, whose offline output is a
    #: fixed checklist reminder, not a vote
    deterministic: bool = False

    def __init__(self, llm: Optional[Callable[[str], str]] = None):
        # llm(prompt) -> str  ; if None, run offline/deterministic
        self.llm = llm

    def prompt(self, task: str, context: Dict[str, Any]) -> str:
        return (f"You are {self.name}, {self.role}. Apply your lens to the task and "
                f"reply with STANCE (support/oppose/revise), one-line RATIONALE, and a "
                f"CONFIDENCE 0-1.\nTASK: {task}\nCONTEXT: {context}")

    def lens(self, task: str, context: Dict[str, Any]) -> Contribution:
        """Deterministic fallback lens (offline). Specialists override this."""
        return Contribution(self.name, "revise",
                            f"{self.role}: needs structured analysis before a verdict.", 0.5)

    def deliberate(self, task: str, context: Dict[str, Any]) -> Contribution:
        if self.llm is None:
            return self.lens(task, context)
        # host-model path — the adapter parses the reply into a Contribution
        raw = self.llm(self.prompt(task, context))
        return _parse_contribution(self.name, raw) or self.lens(task, context)


def _parse_contribution(name: str, raw: str) -> Optional[Contribution]:
    """Read a model reply. The stance comes only from an explicit `STANCE:` line;
    anything else (prose, negations such as "unsupported" or "do not support")
    is treated as `revise` — the conservative reading."""
    if not raw:
        return None
    import re
    low = raw.lower()
    m = re.search(r"stance\s*[:=-]\s*(support|oppose|revise)\b", low)
    stance = m.group(1) if m else "revise"
    conf = 0.5
    m = re.search(r"confidence\s*[:=-]?\s*(0(?:\.\d+)?|1(?:\.0+)?)\b", low)
    if m:
        try:
            conf = max(0.0, min(1.0, float(m.group(1))))
        except Exception:
            pass
    return Contribution(name, stance, raw.strip()[:400], conf)
