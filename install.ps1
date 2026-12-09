# Install Nukang into ~/.claude/skills/nukang (Windows PowerShell 5.1+).
# Your profile.md and ledger.md are kept if they already exist.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot 'skills\nukang'
$dst = Join-Path $HOME '.claude\skills\nukang'
New-Item -ItemType Directory -Force (Join-Path $dst 'scripts') | Out-Null
Copy-Item (Join-Path $src 'SKILL.md'), (Join-Path $src 'profile.example.md') $dst -Force
Copy-Item (Join-Path $src 'scripts\digest.py') (Join-Path $dst 'scripts') -Force
if (-not (Test-Path (Join-Path $dst 'ledger.md'))) { Copy-Item (Join-Path $src 'ledger.md') $dst }
if (-not (Test-Path (Join-Path $dst 'profile.md'))) { Copy-Item (Join-Path $src 'profile.example.md') (Join-Path $dst 'profile.md') }
Write-Host "Nukang installed in $dst"
Write-Host "Next: edit $dst\profile.md, then type /nukang in Claude Code."
