"""
orchestrator/council.py — multi-agent coordination (the deliberation engine)
===========================================================================
Runs the council over a task + a draft answer.

Two modes, reported in every result as `mode`:

* ``offline`` (no model): only the deterministic gate decides. Skeptic and
  Verifier run real checks (assurance) and can veto. The five judgment lenses
  return fixed checklist reminders — they are shown as `advisory` and do not
  vote, because a hard-coded string is not a judgment.
* ``model`` (an ``llm`` callable is given): every lens is a model call and
  votes. Consensus = weighted support / weighted (support + oppose + revise),
  so "revise" counts against acceptance.

In both modes a Skeptic/Verifier veto, or a failed assurance gate, rejects:
a veto is resolved, never outvoted. An empty draft is never accepted.

License: Apache-2.0 — ElmatadorZ
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Optional

from agents.roster import build_roster
from core.kernel import Kernel

ACCEPT_THRESHOLD = 0.6


class Council:
    def __init__(self, llm: Optional[Callable[[str], str]] = None):
        self.llm = llm
        self.mode = "model" if llm is not None else "offline"
        self.agents = build_roster(llm=llm)
        self.kernel = Kernel()

    def deliberate(self, task: str, draft_answer: str = "") -> Dict[str, Any]:
        context: Dict[str, Any] = {"draft_answer": draft_answer}
        contributions = [(a, a.deliberate(task, context)) for a in self.agents]

        vetoes = [c for a, c in contributions
                  if c.stance == "oppose" and c.agent in ("Verifier", "Skeptic")]
        gate = (self.kernel.accept(draft_answer) if draft_answer.strip()
                else {"decision": "NO_ANSWER"})

        voters = [(a, c) for a, c in contributions
                  if self.mode == "model" or a.deterministic]
        consensus: Optional[float] = None
        if self.mode == "model":
            w = lambda a, c: c.confidence * a.weight  # noqa: E731
            support = sum(w(a, c) for a, c in voters if c.stance == "support")
            total = sum(w(a, c) for a, c in voters) or 1.0
            consensus = round(support / total, 3)

        if vetoes or gate.get("decision") == "REPAIR_REQUIRED":
            verdict = "REJECT"
            reason = "; ".join(c.rationale for c in vetoes) or gate.get("repair_prompt", "")
        elif gate.get("decision") == "NO_ANSWER":
            verdict = "REVISE"
            reason = "no draft answer to check — write one, then deliberate again"
        elif self.mode == "offline":
            verdict = "ACCEPT"
            reason = ("deterministic checks passed (arithmetic, secrets); judgment lenses "
                      "are offline — use their checklist, they did not vote")
        elif consensus is not None and consensus >= ACCEPT_THRESHOLD:
            verdict = "ACCEPT"
            reason = "council consensus with no veto"
        else:
            verdict = "REVISE"
            reason = "no consensus and no veto — revise and deliberate again"

        return {
            "task": task,
            "mode": self.mode,
            "verdict": verdict,
            "reason": reason,
            "consensus": consensus,
            "veto": [c.agent for c in vetoes],
            "assurance": gate.get("decision", "ACCEPT"),
            "contributions": [
                {"agent": c.agent, "stance": c.stance, "confidence": c.confidence,
                 "rationale": c.rationale,
                 "role": "vote" if (self.mode == "model" or a.deterministic) else "advisory"}
                for a, c in contributions],
            "audit": gate.get("audit", []),
        }
