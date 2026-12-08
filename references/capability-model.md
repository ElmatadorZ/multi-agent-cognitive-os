# Capability Model (skill edition)

A condensed capability map for this package. Full theory lives in the SkynetClaw
specs (Capability Model, Cognitive Primitives, Dependency Graph, Maturity Model).

## Primitives (the ISA — `core/primitives.py`)
Deterministic (D, may gate): Calculate · Compare · Rank · Aggregate · Normalize ·
Filter · Verify · Recall · Score · Detect.
Advisory (P/M, host-model): Estimate · Predict · Classify · Infer · Summarize · Explain.

Trust law: a capability is only as trustworthy as its least-deterministic primitive
(`least_deterministic()`).

## Capabilities shipped
| Capability | Composes from | Realized by | Determinism |
|---|---|---|---|
| **Reasoning/Arithmetic** | Calculate | `core/safe_math` + `assurance` | D |
| **Verification** | Verify, Detect, Compare | `core/assurance` | D |
| **Decision** | Compare + Score + Rank | `engines/decision_matrix` | D |
| **Deliberation** | Infer + Compare + Verify | `orchestrator/council` | mixed (D veto) |
| **Confidence** | Estimate + Score | council confidence | P — fixed priors offline, model self-reports online; **not calibrated** |

## Computed maturity (`core/capability.py`)
`score = 0.35·Benchmark + 0.25·Validator + 0.20·Coverage + 0.20·Reliability`, with
hard gates (V<60 or R<70 → cannot be "Present") and a **dependency ceiling** (a
capability is only as mature as its weakest dependency). Bands: Missing / Emerging /
Partial / Present / Trusted.

## Extending
Add a primitive → `core/primitives.py`. Add an analysis engine → `engines/` (deterministic,
returns a trace) + wire a validator in `core/assurance.py`. Add a lens → `agents/roster.py`.
Every new capability should ship a validator (assurance) and a way to measure it before
it is trusted.
