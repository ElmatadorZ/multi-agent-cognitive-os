#!/usr/bin/env bash
# SkynetClaw Cognitive OS — installer (macOS / Linux)
set -euo pipefail

echo "⬢ SkynetClaw Cognitive OS — installer"

# 1. Python check (stdlib only; ≥3.9)
if ! command -v python3 >/dev/null 2>&1; then
  echo "✗ python3 not found. Install Python ≥ 3.9 and re-run." >&2; exit 1
fi
PYV=$(python3 -c 'import sys;print("%d.%d"%sys.version_info[:2])')
echo "  python $PYV detected (no third-party packages required)"

# 2. Smoke test — proves the deterministic core works before you rely on it
echo "  running self-verification…"
if python3 main.py >/dev/null 2>&1; then
  echo "  ✓ deterministic core + council verified (offline)"
else
  echo "  ✗ self-verification failed" >&2; exit 1
fi

# 3. Optional: install as a Claude skill
SKILL_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
read -r -p "  Install as a Claude skill into ${SKILL_DIR}? [y/N] " ans || true
if [[ "${ans:-N}" =~ ^[Yy]$ ]]; then
  mkdir -p "$SKILL_DIR/multi-agent-cognitive-os"
  cp -R ./* "$SKILL_DIR/multi-agent-cognitive-os/"
  echo "  ✓ installed to $SKILL_DIR/multi-agent-cognitive-os"
fi

echo "✅ Done.  Try:  python3 main.py \"Should we adopt On-Prem?\""
echo "   Optional models: export ANTHROPIC_API_KEY / OPENAI_API_KEY / GOOGLE_API_KEY"
