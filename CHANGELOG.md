# Changelog

## 2.1.0 — 2026-12-08

### Fixed — installation
- `SKILL.md` frontmatter was invalid YAML and used keys Claude's skill loader rejects
  (`version`, `author`, `triggers`, `modes`). Rewritten with `name`, `description`, `license`,
  `metadata` only.
- `.pyc` files built by Python 3.14 were committed outside `__pycache__`; removed.
- Installers copied the whole repository and required an interactive answer. They now run a
  self-test, copy a fixed payload (`tools/payload.py`), accept `--yes` / `-Yes`, find Python ≥ 3.9
  (`py -3` on Windows), and replace only a previous install of this skill.
- New `tools/build_skill.py` builds the zip for the Claude apps.

### Fixed — behaviour
- **The council accepted an empty answer with consensus 1.0.** `revise` stances were left out of
  the consensus, so six "revise" and one "support" counted as unanimous. An empty draft is now never
  accepted; in model mode `revise` counts against acceptance.
- **Offline, five lenses "voted" with hard-coded text and confidences.** They are now `advisory`
  and do not vote; offline verdicts rest only on the deterministic checks, and every result
  reports `mode: offline | model`.
- **Model replies were parsed by substring**: "unsupported" became `support`. Stance now comes only
  from an explicit `STANCE:` line; anything else is `revise`.
- Adapters: model names configurable (`MACOS_*_MODEL`, `OLLAMA_MODEL`); the Claude default was not
  a valid model name; Gemini moved to the maintained `google-genai` SDK; Ollama auto-detected; a key
  that is set but unusable is reported instead of silently falling back.
- Demo printed "raw 88.4" while the computed raw score was 89.0.

### Changed — architecture
- Brain/body split made explicit: `SKILL.md` routes and disciplines; `scripts/cos.py` is a JSON CLI
  (`calc`, `assure`, `decide`, `council`, `selftest`) that runs from any directory.
- `SKILL.md` rewritten and shortened: DIRECT / LIGHT / FULL depth, hard vs soft guarantees, council
  modes, "confidence is not calibrated". Detail moved to `references/` (progressive disclosure).
- Claims corrected: "calibrated confidence" removed from guarantees in `manifest.json` and
  `skill_config.json`; `not_guaranteed` added.
- License metadata aligned to the `LICENSE` file (Apache-2.0).
- README rewritten (602 → ~150 lines) to describe what the code does.

### Added
- `tests/test_regressions.py` — each test failed on v2.0.
- CI: Linux, Windows, macOS × Python 3.9 and 3.13 — tests, skill validation, self-test from another
  directory, demo, zip build, and both installers.

## 2.0.0 — 2026

Initial public version (tagged `v2.0.0`).
