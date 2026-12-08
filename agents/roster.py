"""
agents/roster.py — the SkynetClaw council roster
================================================
Seven cognitive lenses. Each is a thin specialization of Agent. The offline
`lens()` implementations are deterministic heuristics so the council runs with no
API keys; pass an `llm` callable to any agent to have a real model deliberate.

The Skeptic holds a shadow-gate veto; the Verifier runs deterministic assurance.

License: Apache-2.0 — ElmatadorZ
"""
from __future__ import annotations

from typing import Any, Dict

from .base import Agent, Contribution
from core.assurance import assure


class Architect(Agent):
    name, role, weight = "Architect", "structure, interfaces, blast radius", 1.2
    def lens(self, task, context):
        return Contribution(self.name, "revise",
            "Name the capability, its interface, and the blast radius before acting.", 0.7)


class Analyst(Agent):
    name, role, weight = "Analyst", "evidence, quantification, facts", 1.1
    def lens(self, task, context):
        has_numbers = any(ch.isdigit() for ch in task)
        return Contribution(self.name, "revise" if has_numbers else "support",
            "Quantitative task — compute deterministically, do not estimate in prose." if has_numbers
            else "No quantitative claim to verify; proceed on stated evidence.", 0.75)


class Strategist(Agent):
    name, role, weight = "Strategist", "long game, second-order effects", 1.0
    def lens(self, task, context):
        return Contribution(self.name, "revise",
            "Check the second-order effects and the reversibility of this decision.", 0.65)


class Skeptic(Agent):
    """Holds the shadow-gate veto — must be answered, not outvoted."""
    name, role, weight = "Skeptic", "falsification, veto on unverified claims", 1.4
    deterministic = True
    def lens(self, task, context):
        answer = str(context.get("draft_answer", ""))
        rep = assure(answer)
        if not rep["ok"]:
            return Contribution(self.name, "oppose",
                f"VETO: unverified/incorrect claims present — {rep['explanation']}", 0.95,
                [f["message"] for f in rep["errors"]])
        return Contribution(self.name, "revise",
            "State the single strongest reason this could be wrong before finalizing.", 0.7)


class Verifier(Agent):
    """Runs deterministic assurance — the hard gate."""
    name, role, weight = "Verifier", "deterministic verification (CVL)", 1.3
    deterministic = True
    def lens(self, task, context):
        answer = str(context.get("draft_answer", ""))
        rep = assure(answer)
        if rep["ok"]:
            return Contribution(self.name, "support", "Assurance passed: no deterministic defect found.", 1.0)
        return Contribution(self.name, "oppose", rep["repair_prompt"], 1.0,
                            [f["message"] for f in rep["errors"]])


class Forecaster(Agent):
    name, role, weight = "Forecaster", "scenarios, risk, uncertainty", 1.0
    def lens(self, task, context):
        return Contribution(self.name, "revise",
            "Report a range and the key assumption it hinges on, not a point estimate.", 0.6)


class Governor(Agent):
    name, role, weight = "Governor", "presiding, arbitration, final synthesis", 1.2
    def lens(self, task, context):
        return Contribution(self.name, "revise",
            "Synthesize the lenses; a Skeptic/Verifier veto must be resolved, not outvoted.", 0.7)


DEFAULT_ROSTER = [Architect, Analyst, Strategist, Skeptic, Verifier, Forecaster, Governor]


def build_roster(llm=None):
    """Instantiate the full council (optionally backed by a host model)."""
    return [cls(llm=llm) for cls in DEFAULT_ROSTER]
