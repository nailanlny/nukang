# Install Nukang for every agent found: Claude Code, Codex, Antigravity (Windows PowerShell 5.1+).
# Usage: .\install.ps1 [claude] [codex] [antigravity]   (no argument = all detected)
# Your profile.md and ledger.md are kept if they already exist.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot 'skills\nukang'
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$targets = @{
  claude      = @((Join-Path $HOME '.claude'), (Join-Path $HOME '.claude\skills\nukang'))
  codex       = @($codexHome, (Join-Path $codexHome 'skills\nukang'))
  antigravity = @((Join-Path $HOME '.gemini'), (Join-Path $HOME '.gemini\config\skills\nukang'))
}
$agents = if ($args.Count) { $args } else { @('claude', 'codex', 'antigravity') }
$done = $false
foreach ($a in $agents) {
  $t = $targets[$a]
  if (-not $t -or -not (Test-Path $t[0])) { Write-Host "skip $a (not installed)"; continue }
  $dst = $t[1]
  New-Item -ItemType Directory -Force (Join-Path $dst 'scripts') | Out-Null
  Copy-Item (Join-Path $src 'SKILL.md'), (Join-Path $src 'profile.example.md') $dst -Force
  Copy-Item (Join-Path $src 'scripts\digest.py') (Join-Path $dst 'scripts') -Force
  if (-not (Test-Path (Join-Path $dst 'ledger.md'))) { Copy-Item (Join-Path $src 'ledger.md') $dst }
  if (-not (Test-Path (Join-Path $dst 'profile.md'))) { Copy-Item (Join-Path $src 'profile.example.md') (Join-Path $dst 'profile.md') }
  Write-Host "installed for ${a}: $dst"
  $done = $true
}
if (-not $done) { Write-Host 'No supported agent found.'; exit 1 }
Write-Host 'Next: edit profile.md in the folder above, then type /nukang in your agent.'
