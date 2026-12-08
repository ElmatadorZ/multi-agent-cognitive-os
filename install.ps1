# Multi-Agent Cognitive OS — installer for Claude Code (Windows PowerShell)
#   .\install.ps1          ask before installing
#   .\install.ps1 -Yes     install without asking
# For the Claude apps (claude.ai, desktop) build a zip instead:  python tools\build_skill.py
param([switch]$Yes)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
$Name = "multi-agent-cognitive-os"
Write-Host "Multi-Agent Cognitive OS - installer"

$py = $null
foreach ($c in @("py", "python", "python3")) {
  if (Get-Command $c -ErrorAction SilentlyContinue) {
    $tryArgs = @(); if ($c -eq "py") { $tryArgs = @("-3") }
    & $c @tryArgs -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
    if ($LASTEXITCODE -eq 0) { $py = $c; $pyArgs = $tryArgs; break }
  }
}
if (-not $py) { Write-Error "Python >= 3.9 not found. Install it from python.org and re-run."; exit 1 }
Write-Host "  using $(& $py @pyArgs --version)"

$env:PYTHONIOENCODING = "utf-8"
Write-Host "  running self-test..."
$out = & $py @pyArgs scripts\cos.py selftest 2>&1
if ($LASTEXITCODE -ne 0) { Write-Host $out; Write-Error "self-test failed"; exit 1 }
Write-Host "  OK calculator, assurance gate, decision engine and council veto verified"

$skillDir = if ($env:CLAUDE_SKILLS_DIR) { $env:CLAUDE_SKILLS_DIR } else { Join-Path $HOME ".claude\skills" }
$dest = Join-Path $skillDir $Name
if (-not $Yes) {
  $ans = Read-Host "  Install into $dest ? [y/N]"
  if ($ans -notmatch '^[Yy]$') { Write-Host "  skipped. Run with -Yes to install without asking."; exit 0 }
}
if (Test-Path $dest) {
  $skill = Join-Path $dest "SKILL.md"
  if ((Test-Path $skill) -and (Select-String -Path $skill -Pattern "^name: $Name$" -Quiet)) {
    Remove-Item -Recurse -Force $dest
  } else { Write-Error "$dest exists and is not this skill - not touching it."; exit 1 }
}
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$payload = (& $py @pyArgs -c "import sys; sys.path.insert(0, 'tools'); from payload import PAYLOAD; print(' '.join(PAYLOAD))").Split(" ")
foreach ($item in $payload) { Copy-Item -Recurse -Force $item $dest }
Get-ChildItem -Path $dest -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
Write-Host "  OK installed to $dest"
Write-Host "Done. Restart Claude Code; try:  $py $dest\scripts\cos.py calc `"1,200*5`""
