#!/usr/bin/env sh
# Install Nukang for every agent found: Claude Code, Codex, Antigravity.
# Usage: sh install.sh [claude] [codex] [antigravity]   (no argument = all detected)
# Your profile.md and ledger.md are kept if they already exist.
set -e
src="$(cd "$(dirname "$0")" && pwd)/skills/nukang"
codex_home="${CODEX_HOME:-$HOME/.codex}"

target() {
  case "$1" in
    claude) [ -d "$HOME/.claude" ] && echo "$HOME/.claude/skills/nukang" ;;
    codex) [ -d "$codex_home" ] && echo "$codex_home/skills/nukang" ;;
    antigravity) [ -d "$HOME/.gemini" ] && echo "$HOME/.gemini/config/skills/nukang" ;;
  esac
  return 0
}

agents="${*:-claude codex antigravity}"
done=0
for a in $agents; do
  dst="$(target "$a")"
  if [ -z "$dst" ]; then echo "skip $a (not installed)"; continue; fi
  mkdir -p "$dst/scripts"
  cp "$src/SKILL.md" "$src/profile.example.md" "$dst/"
  cp "$src/scripts/digest.py" "$dst/scripts/"
  [ -f "$dst/ledger.md" ] || cp "$src/ledger.md" "$dst/"
  [ -f "$dst/profile.md" ] || cp "$src/profile.example.md" "$dst/profile.md"
  echo "installed for $a: $dst"
  done=1
done
[ "$done" = 1 ] || { echo "No supported agent found."; exit 1; }
echo "Next: edit profile.md in the folder above, then type /nukang in your agent."
