#!/usr/bin/env sh
# Install Nukang into ~/.claude/skills/nukang (macOS, Linux, Git Bash).
# Your profile.md and ledger.md are kept if they already exist.
set -e
src="$(cd "$(dirname "$0")" && pwd)/skills/nukang"
dst="$HOME/.claude/skills/nukang"
mkdir -p "$dst/scripts"
cp "$src/SKILL.md" "$src/profile.example.md" "$dst/"
cp "$src/scripts/digest.py" "$dst/scripts/"
[ -f "$dst/ledger.md" ] || cp "$src/ledger.md" "$dst/"
[ -f "$dst/profile.md" ] || cp "$src/profile.example.md" "$dst/profile.md"
echo "Nukang installed in $dst"
echo "Next: edit $dst/profile.md, then type /nukang in Claude Code."
