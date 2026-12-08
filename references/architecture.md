# Architecture — Multi-Agent Cognitive OS v2.1

A portable, offline-capable distillation of the SkynetClaw cognitive architecture, packaged as a
Claude skill that also runs on its own.

## Principle: brain and body, never merged

| | Brain | Body |
|---|---|---|
| File | `SKILL.md` (or `system_prompt.txt` for other hosts) | Python packages + `scripts/cos.py` |
| Decides | *When* to compute, check, decide or deliberate; how deep to go | *What* the number, the defects, the ranking and the veto are |
| Strength | As good as the host model's instruction-following | Deterministic; holds whatever the model does |
| Contract | Calls the body and reads its JSON | Prints one JSON object and an exit code |

The brain never re-derives what the body computed, and the body never decides what to answer.
Everything the body vouches for is listed in `SKILL.md` under "Hard"; everything else is soft.

## Layers

```
   Brain       │ SKILL.md · system_prompt.txt                        ← routing, discipline, honesty
   ────────────┼──────────────────────────────────────────────────────────────────────────────
   Interface   │ scripts/cos.py (JSON CLI) · main.py (demo) · adapter.py (model adapters)
   Orchestration│ orchestrator/council.py                            ← 7 lenses, veto, verdict
   Agents      │ agents/ (Architect … Governor)                      ← lenses; 2 deterministic
   Kernel      │ core/kernel.py                                      ← Observe→Diagnose→Repair→Decide + audit
   Assurance   │ core/assurance.py                                   ← deterministic gate
   Engines     │ engines/decision_matrix.py                          ← deterministic analysis
   Primitives  │ core/primitives.py · core/safe_math.py              ← the ISA (D / P / M)
```

Dependencies point downward only. Standard library only; model SDKs are imported lazily by
`adapter.py` and never required.

## CLI contract (`scripts/cos.py`)

| Command | Input | Output (JSON) | Exit |
|---|---|---|---|
| `calc EXPR` | arithmetic, `,` thousands, `sqrt`, `%`, … | `value`, `formatted`, `determinism: D` | 0 / 2 bad expression |
| `assure TEXT` | a draft answer | `ok`, `findings`, `errors`, `repair_prompt`, `explanation` | 0 clean / 1 defects |
| `decide JSON` | `{options, criteria, weights, scores}` | `winner`, `margin`, `ranking` with breakdowns | 0 / 2 bad spec |
| `council TASK [DRAFT]` | a task and a draft answer | `mode`, `verdict`, `reason`, `veto`, `contributions[role]`, `audit` | 0 / 1 REJECT |
| `selftest` | — | each check true/false | 0 / 1 |

The script adds its own parent directory to `sys.path`, so it runs from any working directory —
which is how Claude runs a skill's scripts.

## Council modes

| | `offline` (no adapter) | `model` (adapter present) |
|---|---|---|
| Skeptic, Verifier | Run `assure`; oppose = veto | Model call **and** the deterministic veto still applies through the kernel gate |
| Five judgment lenses | Fixed checklist text, `role: advisory`, **no vote** | Model call, `role: vote` |
| Consensus | `null` | weighted support ÷ weighted (support + oppose + revise) |
| ACCEPT when | non-empty draft, no veto, gate passes | non-empty draft, no veto, gate passes, consensus ≥ 0.6 |

In every mode: a veto or a failed gate → `REJECT`; an empty draft → `REVISE`, never `ACCEPT`.

A model reply is read only through an explicit `STANCE: support|oppose|revise` line; anything else
is read as `revise`, so prose such as "unsupported" or "I do not support" cannot become support.

## Adapters

`auto_adapter()` picks the first that is configured: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`,
`GOOGLE_API_KEY` (uses the `google-genai` SDK), `OLLAMA_MODEL` (local, no key). Model names come
from `MACOS_CLAUDE_MODEL`, `MACOS_OPENAI_MODEL`, `MACOS_GEMINI_MODEL`, `OLLAMA_MODEL`; the defaults
in code may be out of date. A key that is set but unusable is reported on stderr, and the result
says `mode: offline` — never a silent fallback.

## Trust model

Each primitive has a determinism class: `D` (deterministic — may gate), `P` (probabilistic —
advisory), `M` (model judgment — advisory). A capability is only as trustworthy as its least
deterministic primitive (`core.primitives.least_deterministic`). Confidence values are fixed
priors offline and model self-reports online; neither is calibrated against outcomes.

## Computed maturity

`core/capability.py` scores a capability from benchmark, validator, coverage and reliability, with
hard gates and a dependency ceiling: a capability is only as mature as its weakest dependency
(demo: Decision raw 89.0 → effective 80.7, capped by Forecast).

## Packaging

| Target | How |
|---|---|
| Claude apps | `python tools/build_skill.py` → `dist/multi-agent-cognitive-os.zip`; upload it as a skill |
| Claude Code | `./install.sh --yes` (or `install.ps1 -Yes`) → `~/.claude/skills/multi-agent-cognitive-os/` |
| Any model | `system_prompt.txt` as the system prompt; call `scripts/cos.py` from the host's tool runner |

The payload is the same everywhere: `SKILL.md`, `LICENSE`, `references/`, `scripts/`, `core/`,
`engines/`, `agents/`, `orchestrator/`, `adapter.py`, `main.py`, `system_prompt.txt`. Tests, CI,
installers and history are not shipped.

## What is not here

Governed side effects, a durable audit spine and policy-enforced tool execution belong to a full
runtime (SkynetClaw, Genesis Security). This package checks answers; it does not police actions.
