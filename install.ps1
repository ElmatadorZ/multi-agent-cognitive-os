# SkynetClaw Cognitive OS — installer (Windows PowerShell)
$ErrorActionPreference = "Stop"
Write-Host "SkynetClaw Cognitive OS - installer"

# 1. Python check
$py = (Get-Command python -ErrorAction SilentlyContinue)
if (-not $py) { Write-Error "python not found. Install Python >= 3.9 and re-run."; exit 1 }
$ver = (python -c "import sys;print('%d.%d'%sys.version_info[:2])")
Write-Host "  python $ver detected (no third-party packages required)"

# 2. Smoke test - verify the deterministic core before relying on it
Write-Host "  running self-verification..."
python main.py *> $null
if ($LASTEXITCODE -ne 0) { Write-Error "self-verification failed"; exit 1 }
Write-Host "  OK deterministic core + council verified (offline)"

# 3. Optional: install as a Claude skill
$skillDir = if ($env:CLAUDE_SKILLS_DIR) { $env:CLAUDE_SKILLS_DIR } else { "$HOME\.claude\skills" }
$ans = Read-Host "  Install as a Claude skill into $skillDir ? [y/N]"
if ($ans -match '^[Yy]$') {
  $dest = Join-Path $skillDir "multi-agent-cognitive-os"
  New-Item -ItemType Directory -Force -Path $dest | Out-Null
  Copy-Item -Recurse -Force .\* $dest
  Write-Host "  OK installed to $dest"
}

Write-Host "Done.  Try:  python main.py `"Should we adopt On-Prem?`""
Write-Host "  Optional models: set ANTHROPIC_API_KEY / OPENAI_API_KEY / GOOGLE_API_KEY"
