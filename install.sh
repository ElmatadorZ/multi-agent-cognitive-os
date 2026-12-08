#!/usr/bin/env bash
# Multi-Agent Cognitive OS — installer for Claude Code (macOS / Linux)
#   ./install.sh            ask before installing
#   ./install.sh --yes      install without asking
#   CLAUDE_SKILLS_DIR=/path ./install.sh --yes
# For the Claude apps (claude.ai, desktop) build a zip instead:  python3 tools/build_skill.py
set -euo pipefail
cd "$(dirname "$0")"

YES=0
[[ "${1:-}" == "--yes" || "${1:-}" == "-y" ]] && YES=1
NAME="multi-agent-cognitive-os"

echo "⬢ Multi-Agent Cognitive OS — installer"

PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
    PY="$c"; break
  fi
done
[[ -z "$PY" ]] && { echo "✗ Python ≥ 3.9 not found. Install it and re-run." >&2; exit 1; }
echo "  using $("$PY" --version) (standard library only)"

echo "  running self-test…"
if ! "$PY" scripts/cos.py selftest >/tmp/macos-selftest.json 2>&1; then
  echo "✗ self-test failed:" >&2; cat /tmp/macos-selftest.json >&2; exit 1
fi
echo "  ✓ calculator, assurance gate, decision engine and council veto verified"

SKILL_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
DEST="$SKILL_DIR/$NAME"
if [[ $YES -ne 1 ]]; then
  read -r -p "  Install into $DEST ? [y/N] " ans || ans=""
  [[ "$ans" =~ ^[Yy]$ ]] || { echo "  skipped. Run with --yes to install without asking."; exit 0; }
fi

# replace a previous install of this skill only (never another folder)
if [[ -d "$DEST" ]]; then
  if grep -q "^name: $NAME\$" "$DEST/SKILL.md" 2>/dev/null; then rm -rf "$DEST"
  else echo "✗ $DEST exists and is not this skill — not touching it." >&2; exit 1; fi
fi
mkdir -p "$DEST"
PAYLOAD=$("$PY" -c 'import sys; sys.path.insert(0, "tools"); from payload import PAYLOAD; print(" ".join(PAYLOAD))')
for item in $PAYLOAD; do cp -R "$item" "$DEST/"; done
find "$DEST" -name __pycache__ -type d -prune -exec rm -rf {} +
echo "  ✓ installed to $DEST"
echo "✅ Done. Restart Claude Code; try:  $PY \"$DEST/scripts/cos.py\" calc \"1,200*5\""
