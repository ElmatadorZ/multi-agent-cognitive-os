# Multi-Agent Cognitive OS

**v2.1.0 · Apache-2.0 · Python standard library only**

[![CI](https://github.com/ElmatadorZ/multi-agent-cognitive-os/actions/workflows/ci.yml/badge.svg)](https://github.com/ElmatadorZ/multi-agent-cognitive-os/actions/workflows/ci.yml)

A Claude skill, usable with any model, that makes an answer **checked rather than merely
plausible**. It computes with a safe calculator, checks a draft for wrong arithmetic and leaked
secrets before it is given, scores options in a weighted decision matrix, and runs a seven-lens
council whose Skeptic/Verifier veto cannot be outvoted.

> **Brain and body, never merged.** `SKILL.md` is the brain — it decides when to compute, check
> or deliberate. The Python is the body — it does the work and answers in JSON. Read more in
> [`references/architecture.md`](references/architecture.md).

> **Status.** v2.0 was marked superseded in August 2026. v2.1 fixes the install, corrects the
> council, and is maintained again. Its ideas also live on, re-derived, in
> [Meta-Cognition Agent OS](https://github.com/ElmatadorZ/Meta-Cognition-Agent-OS) (how an
> agent's thinking is checked) and [Genesis OS Blueprint](https://github.com/ElmatadorZ/genesis-os-blueprint)
> (a runnable reference runtime). Use this one when you want the deterministic checks as a skill.

---

## Install

**Claude apps (claude.ai, desktop)**

```bash
python tools/build_skill.py          # → dist/multi-agent-cognitive-os.zip
```

Upload the zip as a skill in Claude's settings.

**Claude Code**

```bash
./install.sh --yes                   # macOS / Linux
.\install.ps1 -Yes                   # Windows PowerShell
```

Both run a self-test first, then copy only the skill files to `~/.claude/skills/multi-agent-cognitive-os/`
(set `CLAUDE_SKILLS_DIR` to change it). A previous install of this skill is replaced; any other
folder at that path is left alone.

**Any other model** — use `system_prompt.txt` as the system prompt and call `scripts/cos.py` from
your tool runner.

### Why v2.0 would not install

| Cause | Fixed in v2.1 |
|---|---|
| `SKILL.md` frontmatter was not valid YAML (`- "quantitative" / "financial" / …`) | Rewritten; checked in CI by `tools/validate_skill.py` |
| Frontmatter used keys Claude's skill loader rejects (`version`, `author`, `triggers`, `modes`) | Only `name`, `description`, `license`, `metadata` |
| Installers copied the whole repository (incl. `.git`, committed `.pyc` built by Python 3.14) and stopped at an interactive prompt | Copy a fixed payload; `--yes` / `-Yes` for unattended installs; `.pyc` removed |
| No zip for the Claude apps | `tools/build_skill.py` |

---

## Use

```bash
python scripts/cos.py calc   "1,200*5 + sqrt(144)"
python scripts/cos.py assure "Total: 1,000+2,000+3,000 = 7,000"      # exit 1: caught
python scripts/cos.py decide '{"options":["A","B"],"criteria":["cost","speed"],"weights":[0.6,0.4],"scores":{"A":[8,5],"B":[6,9]}}'
python scripts/cos.py council "Should we expand?" "Draft answer…"
python scripts/cos.py selftest
python main.py                                                       # guided demo
```

Every command prints one JSON object. Exit code 0 = ok, 1 = a problem was found, 2 = bad input.

### Modes

| Mode | When | Runs |
|---|---|---|
| DIRECT | a fact, a definition, chat | nothing |
| LIGHT | any number that matters; a choice between options | `calc`, `assure`, `decide` |
| FULL | consequential, costly or hard to reverse | LIGHT + `council` |

### The council, honestly

| | Offline (no key) | With a model |
|---|---|---|
| Skeptic, Verifier | real deterministic checks; can veto | model call **plus** the deterministic gate |
| Architect, Analyst, Strategist, Forecaster, Governor | fixed checklist reminders — **advisory, no vote** | model calls that vote |
| Verdict | ACCEPT only if the draft is non-empty and passes the gate | as offline, and consensus ≥ 0.6 (revise counts against) |

Set `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY` or `OLLAMA_MODEL`; choose the model
with `MACOS_CLAUDE_MODEL`, `MACOS_OPENAI_MODEL`, `MACOS_GEMINI_MODEL`. The result always says
which mode ran.

---

## What it guarantees — and what it does not

| Guaranteed (deterministic) | Not guaranteed |
|---|---|
| Arithmetic from the calculator (no `eval`) | That a claim is *true* — the gate checks arithmetic, not facts |
| The gate catches wrong arithmetic (single, multi-term, percentages) and common secrets (private keys, AWS, GitHub, `sk-` keys) | Secrets in other formats |
| The decision ranking, given your weights and scores | That your weights and scores are right |
| A Skeptic/Verifier veto rejects; an empty answer is never accepted | Judgment quality of the other lenses |
| Runs offline, standard library only | Calibrated confidence — confidences are fixed priors offline and model self-reports online |

---

## Repository

| Path | What |
|---|---|
| `SKILL.md` | The brain |
| `scripts/cos.py` | The body's command line (JSON) |
| `core/`, `engines/`, `agents/`, `orchestrator/` | Calculator, assurance gate, kernel, decision engine, lenses, council |
| `adapter.py` | Optional model adapters (lazy imports, no hard dependency) |
| `references/` | Architecture and capability model — loaded by the skill when needed |
| `tools/` | Zip builder, skill validator, shared payload list |
| `tests/` | Regression tests; CI runs them on Linux, Windows, macOS × Python 3.9 and 3.13 |

See [CHANGELOG.md](CHANGELOG.md).

---

## Principles

Truth before plausibility · evidence before confidence · verification before execution ·
governance before capability · architecture before implementation.

## License

[Apache-2.0](LICENSE). v2.0 metadata said "Open Cognitive License v1.0" while the repository's
`LICENSE` file was Apache-2.0; v2.1 aligns everything to the `LICENSE` file.

```bibtex
@software{elmatadorz2026macos,
  author = {Bunyawat Dechanon},
  title  = {Multi-Agent Cognitive Operating System},
  year   = {2026},
  url    = {https://github.com/ElmatadorZ/multi-agent-cognitive-os}
}
```
