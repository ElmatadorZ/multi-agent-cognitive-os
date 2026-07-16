"""
orchestrator/council.py — multi-agent coordination (the deliberation engine)
===========================================================================
Runs the council over a task + a draft answer: each lens contributes, the
deterministic Verifier/Skeptic can VETO (a veto is resolved, never outvoted),
and the Governor synthesizes a verdict with a calibrated confidence.

This is SkynetClaw's L5 council, portable and offline-by-default.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

from agents.roster import build_roster
from core.kernel import Kernel


class Council:
    def __init__(self, llm: Optional[Callable[[str], str]] = None):
        self.agents = build_roster(llm=llm)
        self.kernel = Kernel()

    def deliberate(self, task: str, draft_answer: str = "") -> Dict[str, Any]:
        context: Dict[str, Any] = {"draft_answer": draft_answer}
        contributions = [a.deliberate(task, context) for a in self.agents]

        # a veto from a hard-gate lens (Verifier/Skeptic opposing) blocks acceptance
        vetoes = [c for c in contributions
                  if c.stance == "oppose" and c.agent in ("Verifier", "Skeptic")]
        # weighted confidence of support vs oppose
        weight = {a.name: a.weight for a in self.agents}
        support = sum(c.confidence * weight.get(c.agent, 1.0)
                      for c in contributions if c.stance == "support")
        oppose = sum(c.confidence * weight.get(c.agent, 1.0)
                     for c in contributions if c.stance == "oppose")
        total = support + oppose or 1.0
        consensus = round(support / total, 3)

        # the kernel assurance gate has the final deterministic say
        gate = self.kernel.accept(draft_answer) if draft_answer else {"decision": "ACCEPT"}

        if vetoes or gate.get("decision") == "REPAIR_REQUIRED":
            verdict = "REJECT"
            reason = "; ".join(c.rationale for c in vetoes) or gate.get("repair_prompt", "")
        elif consensus >= 0.6:
            verdict = "ACCEPT"
            reason = "council consensus with no veto"
        else:
            verdict = "REVISE"
            reason = "no consensus and no clean pass — revise and re-deliberate"

        return {
            "task": task,
            "verdict": verdict,
            "reason": reason,
            "consensus": consensus,
            "veto": [c.agent for c in vetoes],
            "assurance": gate.get("decision", "ACCEPT"),
            "contributions": [
                {"agent": c.agent, "stance": c.stance, "confidence": c.confidence,
                 "rationale": c.rationale} for c in contributions],
            "audit": gate.get("audit", []),
        }
