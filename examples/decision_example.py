#!/usr/bin/env python3
"""
examples/decision_example.py — a worked, verifiable decision
============================================================
Shows the intended flow: frame the inputs (model's job) → compute the decision
deterministically (engine's job) → verify → let the council synthesize.

Run:  python examples/decision_example.py
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # portable output on Windows (cp1252)
except Exception:
    pass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engines.decision_matrix import decide
from core.assurance import assure
from orchestrator.council import Council


def main():
    # 1. Frame (in a real session the model extracts these from the task)
    options = ["Hire senior", "Hire two juniors", "Outsource"]
    criteria = ["cost", "speed", "quality", "risk"]
    weights = [0.30, 0.25, 0.30, 0.15]
    scores = {
        "Hire senior":      [4, 6, 9, 8],
        "Hire two juniors": [6, 8, 6, 5],
        "Outsource":        [8, 9, 5, 4],
    }

    # 2. Compute deterministically — never in prose
    d = decide(options, criteria, weights, scores)
    print("DECISION (computed):")
    print(f"  winner: {d['winner']}  score={d['winner_score']}  margin={d['margin']}  ({d['note']})")
    for r in d["ranking"]:
        print(f"    {r['option']:18} {r['total']:>5}   {r['breakdown']}")

    # 3. Verify the narration a model might produce (catch a wrong number)
    draft = f"Recommend {d['winner']}. Total weighted score = {d['winner_score']}."
    print("\nASSURANCE:", assure(draft)["explanation"] or "clean ✓")

    # 4. Council synthesis
    verdict = Council().deliberate(f"Which hiring option is best?", draft_answer=draft)
    print(f"\nCOUNCIL: {verdict['verdict']} (consensus {verdict['consensus']}, veto {verdict['veto']})")


if __name__ == "__main__":
    main()
