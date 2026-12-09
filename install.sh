#!/usr/bin/env sh
# Install Nukang for every agent found: Claude Code, Codex, Antigravity.
# Usage: sh install.sh [claude] [codex] [antigravity]   (no argument = all detected)
# Personal files live once in $NUKANG_HOME (default ~/.nukang) and are never overwritten.
set -e
src="$(cd "$(dirname "$0")" && pwd)/skills/nukang"
codex_home="${CODEX_HOME:-$HOME/.codex}"
data="${NUKANG_HOME:-$HOME/.nukang}"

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
  cp "$src/SKILL.md" "$src/profile.example.md" "$src/ledger.md" "$dst/"
  cp "$src/scripts/digest.py" "$dst/scripts/"
  echo "installed for $a: $dst"
  done=1
done
[ "$done" = 1 ] || { echo "No supported agent found."; exit 1; }
mkdir -p "$data"
[ -f "$data/profile.md" ] || cp "$src/profile.example.md" "$data/profile.md"
[ -f "$data/ledger.md" ] || cp "$src/ledger.md" "$data/ledger.md"
echo "your data (shared by all agents): $data"
echo "Next: edit $data/profile.md, then type /nukang in your agent."
