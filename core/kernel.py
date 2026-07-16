"""
core/kernel.py — the Cognitive Kernel pipeline (portable)
=========================================================
The lifecycle every claim passes through before it is trusted:
    Observe → Diagnose → Repair → Verify → Decide
plus a lightweight audit trail. This is the discipline (soft) that pairs with the
deterministic engines (hard) to approximate SkynetClaw's runtime on any host.

License: Open Cognitive License v1.0 — ElmatadorZ
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List

from .assurance import assure


@dataclass
class AuditEvent:
    ts: float
    stage: str
    detail: str


class Kernel:
    """A minimal, dependency-free cognitive kernel: assurance gate + audit spine."""

    def __init__(self):
        self.audit: List[AuditEvent] = []

    def _log(self, stage: str, detail: str) -> None:
        self.audit.append(AuditEvent(round(time.time(), 3), stage, detail[:400]))

    def accept(self, answer: str, max_repairs: int = 2) -> Dict[str, Any]:
        """Gate an answer through the assurance loop. In a hosted setting the caller
        performs the actual repair (re-prompt the model); here we surface the repair
        prompt and the decision. Returns {decision, answer, findings, audit}."""
        self._log("observe", answer)
        result = assure(answer)
        self._log("diagnose", result["explanation"] or "no findings")
        if result["ok"]:
            self._log("decide", "ACCEPT")
            return {"decision": "ACCEPT", "answer": answer,
                    "findings": result["findings"], "audit": self._dump()}
        # errors present → the host should repair using repair_prompt, then re-accept
        self._log("repair", result["repair_prompt"])
        self._log("decide", "REPAIR_REQUIRED")
        return {"decision": "REPAIR_REQUIRED", "answer": answer,
                "repair_prompt": result["repair_prompt"],
                "findings": result["findings"], "audit": self._dump()}

    def _dump(self) -> List[Dict[str, Any]]:
        return [{"ts": e.ts, "stage": e.stage, "detail": e.detail} for e in self.audit]
