---
name: multi-agent-cognitive-os
description: Disciplined reasoning with a deterministic body. Use for decisions under constraints, quantitative or financial analysis, cost-benefit, trade-offs, architecture choices, or any high-stakes claim that must be checked rather than merely plausible — "verify this", "is this correct", "help me decide", "which option", วิเคราะห์, ตัดสินใจ, ตรวจสอบ, คุ้มไหม. Computes with a safe calculator instead of guessing, checks a draft answer for wrong arithmetic and leaked secrets before it is given, scores options in a weighted decision matrix, and runs a seven-lens council whose Skeptic/Verifier veto cannot be outvoted. Not for simple factual questions or casual chat.
license: Apache-2.0
metadata:
  version: "2.1.0"
  author: "ElmatadorZ (Bunyawat Dechanon)"
---

# Multi-Agent Cognitive OS

**Brain and body, never merged.** This file is the brain: it decides *when* to compute, check
or deliberate. The Python in this folder is the body: it does the computing, checking and
deliberating, and answers in JSON. Read its JSON; do not re-derive or overrule it.

All commands run from any directory. `SKILL_DIR` is the folder this file is in.

```bash
python SKILL_DIR/scripts/cos.py calc   "1,200*5 + sqrt(144)"
python SKILL_DIR/scripts/cos.py assure "Total: 1,000+2,000+3,000 = 6,000"
python SKILL_DIR/scripts/cos.py decide '{"options":["A","B"],"criteria":["cost","speed"],"weights":[0.6,0.4],"scores":{"A":[8,5],"B":[6,9]}}'
python SKILL_DIR/scripts/cos.py council "the task" "your draft answer"
python SKILL_DIR/scripts/cos.py selftest
```

Exit code 0 = ok, 1 = the check found a problem, 2 = bad input. Standard library only.
If no code execution is available, apply the same discipline by hand and **say that nothing was
machine-checked**.

## Choose the depth

| Situation | Mode | What to run |
|---|---|---|
| A fact, a definition, a small talk question | **DIRECT** | Nothing. Just answer |
| Any number that matters | **LIGHT** | `calc` for every computation, `assure` on the final draft |
| A choice between options | **LIGHT** | `decide` with weights and scores you state openly |
| Consequential, costly or hard to reverse | **FULL** | All of the above, then `council` on the draft |

Using FULL on a simple question makes the answer worse, not more rigorous.

## The four rules

1. **Compute, don't guess.** A number that matters comes from `calc`, with the expression shown.
2. **Check before you trust.** Run `assure` on the draft. If it reports an error, correct it and
   run it again; never present the uncorrected draft.
3. **Frameworks over prose.** Options → `decide` (state where each weight and score came from);
   money → show the formula (NPV, margin, payback) and compute it; risk → severity × likelihood;
   assumption-sensitive results → report a range, not a point.
4. **A veto is resolved, never outvoted.** If `council` returns `REJECT`, fix what the
   Skeptic/Verifier named. Do not average it away with the other lenses.

## What the body can and cannot vouch for

Each step carries a determinism class: **D** (deterministic — may decide), **P** (probabilistic —
advisory), **M** (model judgment — advisory). A conclusion is only as trustworthy as its least
deterministic step; name that step in the answer.

| Hard — holds whatever the model does | Soft — only as good as the model |
|---|---|
| Arithmetic from `calc` | The weights and scores you feed `decide` |
| `assure`: wrong arithmetic (single and multi-term, percentages), leaked secrets (private keys, AWS/GitHub/API keys) | Whether a claim is *true* — `assure` checks arithmetic, not facts |
| `decide`: the ranking, given its inputs | The judgment lenses of `council` |
| The council veto and the empty-answer rule | Any confidence number |

**Council modes — read `mode` in the JSON.**
- `offline` (no model key): only Skeptic and Verifier decide, by real checks. The other five
  lenses (Architect, Analyst, Strategist, Forecaster, Governor) return fixed checklist reminders,
  marked `advisory`; they did not vote. Use them as a checklist and say the council ran offline.
- `model` (a key is set — see `references/architecture.md`): every lens is a model call and votes;
  `revise` counts against acceptance.

Confidence numbers in the output are fixed priors offline and model self-reports online. They are
**not calibrated** — never present them as probabilities.

## Honesty invariants

- Never fabricate data, sources, numbers or results.
- Never claim a check ran that did not run; quote the command and its result.
- Surface the weakest step of the answer.
- "I can't verify this" is a valid, high-quality answer.

## More detail

- `references/architecture.md` — layers, the CLI contract, modes, adapters, trust model
- `references/capability-model.md` — primitives, capabilities, computed maturity
