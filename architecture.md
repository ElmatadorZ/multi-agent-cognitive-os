# Architecture — SkynetClaw Cognitive OS (skill edition)

A portable, offline-capable distillation of the SkynetClaw cognitive architecture.
It pairs **discipline (soft)** with a **deterministic core (hard)** so any host model
behaves like a Cognitive Operating System.

## Layers

```
                 ┌──────────────────────────────────────────┐
   Interface     │  main.py · adapter.py · SKILL.md          │  ← host model plugs in here
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
   Orchestration │  orchestrator/council.py                 │  ← 7-lens deliberation, veto
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
   Agents        │  agents/ (Architect … Governor)          │  ← cognitive lenses
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
   Kernel        │  core/kernel.py                          │  ← Observe→Diagnose→Repair→Verify→Decide + audit
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
   Assurance     │  core/assurance.py (CVL)                 │  ← deterministic verification gate
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
   Engines (CAF) │  engines/decision_matrix.py, …           │  ← deterministic analysis
                 └──────────────────────────────────────────┘
                 ┌──────────────────────────────────────────┐
   Primitives    │  core/primitives.py · core/safe_math.py  │  ← the ISA (D / P / M)
                 └──────────────────────────────────────────┘
```

## The two axes (Capability-first)
- **Composition:** `Primitive → Capability`. Capabilities compose from primitives
  (Decision = Compare + Estimate + Rank + Verify + …).
- **Realization:** any node → `[Service] → Engine → Tool → Validator`. Simple nodes
  collapse layers (Arithmetic = safe_math → calculator → assurance).

## Trust model
Each primitive has a **determinism class**: `D` (deterministic — may gate/block),
`P` (probabilistic — advisory), `M` (model judgment — advisory). Trust **propagates
up**: a capability is only as trustworthy as its least-deterministic primitive
(`core.primitives.least_deterministic`). The deterministic engines (`safe_math`,
`decision_matrix`, `assurance`) are the hard guarantee; the model provides the
`P/M` framing and narration.

## Computed maturity
`core/capability.py` scores a capability from Benchmark/Validator/Coverage/Reliability
with hard gates and a **dependency ceiling** — a capability is only as mature as its
weakest dependency (see the demo: Decision raw 89 → effective ~81, capped by Forecast).

## What is soft vs hard
- **Hard (guaranteed):** deterministic computation, the assurance gate, the decision
  engine, the veto — these hold regardless of the host model.
- **Soft (discipline):** the operating rules and lens reasoning — as strong as the
  host model's instruction-following.
For governed side-effects and a durable audit spine, run the full SkynetClaw runtime.
