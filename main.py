#!/usr/bin/env python3
"""
main.py — SkynetClaw Cognitive-OS demo runner
=============================================
Runs OFFLINE and DETERMINISTIC with no API keys. Demonstrates the four pillars:
  1. deterministic computation (safe_math)      — compute, don't guess
  2. assurance gate (CVL)                        — verify before you trust
  3. deterministic decision engine (CAF)         — analyze in a framework, not prose
  4. multi-agent council + kernel                — deliberate, veto, synthesize

Usage:
    python main.py                # run the full demo
    python main.py "task" "draft answer"   # check a draft answer against the council

Set ANTHROPIC_API_KEY / OPENAI_API_KEY / GOOGLE_API_KEY to have real models
deliberate (auto-detected); otherwise the council runs offline.
"""
from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from core.safe_math import evaluate, fmt
from core.assurance import assure
from core.capability import Capability, CapabilityRegistry
from engines.decision_matrix import decide
from orchestrator.council import Council
from adapter import auto_adapter


def hr(title: str) -> None:
    print("\n" + "═" * 68 + f"\n▸ {title}\n" + "═" * 68)


def demo() -> None:
    hr("1 · Deterministic computation (compute, don't guess)")
    for expr in ["1200*5", "1,000+2,000+3,000", "(100-20)*3", "sqrt(144)"]:
        print(f"   {expr:20} = {fmt(evaluate(expr))}")

    hr("2 · Assurance gate (verify before you trust)")
    good = "แผน: 1,000+2,000+3,000 = 6,000 บาท"
    bad = "แผน: 1,000+2,000+3,000 = 7,000 บาท"
    for label, text in [("correct", good), ("WRONG", bad)]:
        r = assure(text)
        print(f"   [{label:7}] ok={r['ok']}  {r['explanation'] or 'clean'}")

    hr("3 · Deterministic decision engine (framework, not prose)")
    d = decide(
        options=["Cloud", "On-Prem"],
        criteria=["cost", "control", "speed"],
        weights=[0.5, 0.3, 0.2],
        scores={"Cloud": [8, 4, 9], "On-Prem": [5, 9, 6]},
    )
    print(f"   winner: {d['winner']} (score {d['winner_score']}, margin {d['margin']}) — {d['note']}")
    for row in d["ranking"]:
        print(f"     {row['option']:8} {row['total']}   {row['breakdown']}")

    hr("4 · Computed maturity (a capability is as mature as its weakest dependency)")
    reg = CapabilityRegistry()
    reg.add(Capability("Forecast", benchmark=82, validator=80, coverage=75, reliability=85))
    reg.add(Capability("Decision", depends_on=["Forecast"],
                       benchmark=88, validator=100, coverage=72, reliability=94))
    print(f"   Forecast : {reg.maturity('Forecast')}")
    dec = reg.maturity('Decision')
    print(f"   Decision : {dec}   ◀ capped by Forecast, not its raw {dec['raw']}")

    hr("5 · Multi-agent council (deliberate · veto · synthesize)")
    council = Council(llm=auto_adapter())   # offline unless a key is present
    v = council.deliberate("Should we adopt On-Prem?", draft_answer=bad)
    print(f"   verdict: {v['verdict']}  (mode {v['mode']}, veto {v['veto']})")
    print(f"   reason : {v['reason'][:120]}")
    v2 = council.deliberate("Should we adopt On-Prem?", draft_answer=good)
    print(f"   with correct draft → verdict: {v2['verdict']} — {v2['reason']}")
    print(f"   mode: {v2['mode']}" + ("  (judgment lenses are a checklist offline; set a model key"
                                     " for real deliberation)" if v2['mode'] == 'offline' else ""))


def main() -> None:
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        task = sys.argv[1]
        draft = " ".join(sys.argv[2:])
        v = Council(llm=auto_adapter()).deliberate(task, draft_answer=draft)
        print(f"mode: {v['mode']}  verdict: {v['verdict']}  consensus: {v['consensus']}\nreason: {v['reason']}")
        for c in v["contributions"]:
            print(f"  {c['agent']:11} {c['role']:8} {c['stance']:8} {c['confidence']:.2f}  {c['rationale'][:80]}")
    else:
        demo()
        print("\n✅ Cognitive-OS demo complete — ran offline & deterministic.")


if __name__ == "__main__":
    main()
