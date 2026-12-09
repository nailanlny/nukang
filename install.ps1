# Install Nukang for every agent found: Claude Code, Codex, Antigravity (Windows PowerShell 5.1+).
# Usage: .\install.ps1 [claude] [codex] [antigravity]   (no argument = all detected)
# Personal files live once in $env:NUKANG_HOME (default ~/.nukang) and are never overwritten.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot 'skills\nukang'
$data = if ($env:NUKANG_HOME) { $env:NUKANG_HOME } else { Join-Path $HOME '.nukang' }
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
  Copy-Item (Join-Path $src 'SKILL.md'), (Join-Path $src 'profile.example.md'), (Join-Path $src 'ledger.md') $dst -Force
  Copy-Item (Join-Path $src 'scripts\digest.py') (Join-Path $dst 'scripts') -Force
  Write-Host "installed for ${a}: $dst"
  $done = $true
}
if (-not $done) { Write-Host 'No supported agent found.'; exit 1 }
New-Item -ItemType Directory -Force $data | Out-Null
if (-not (Test-Path (Join-Path $data 'profile.md'))) { Copy-Item (Join-Path $src 'profile.example.md') (Join-Path $data 'profile.md') }
if (-not (Test-Path (Join-Path $data 'ledger.md'))) { Copy-Item (Join-Path $src 'ledger.md') (Join-Path $data 'ledger.md') }
Write-Host "your data (shared by all agents): $data"
Write-Host "Next: edit $data\profile.md, then type /nukang in your agent."
