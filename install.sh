#!/usr/bin/env bash
# Install the ChatPruner skill into your AI coding agent's skills folder.
set -euo pipefail

RAW_BASE="https://raw.githubusercontent.com/Daya180407/ChatPruner/main"
SKILL="chatpruner"
FILES="SKILL.md scripts/ledger.py references/triggers.md references/anti-patterns.md references/examples.md"
TOOL=""

usage() {
  cat <<'EOF'
Usage: install.sh [--tool=claude|cursor|windsurf|copilot]

Copies the ChatPruner skill files into your agent's skills folder.

  --tool=claude     ~/.claude/skills/chatpruner
  --tool=cursor     ./.cursor/skills/chatpruner
  --tool=windsurf   ~/.windsurf/skills/chatpruner
  --tool=copilot    ./.github/skills/chatpruner

Without --tool, install.sh checks for ~/.claude, ./.cursor, ~/.cursor,
~/.windsurf, ~/.codeium/windsurf, and ./.github in that order.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --tool=*) TOOL="${1#--tool=}"; shift ;;
    --tool)
      [ $# -ge 2 ] || { echo "error: --tool needs a value" >&2; exit 2; }
      TOOL="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "error: unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
done

detect_tool() {
  if [ -d "$HOME/.claude" ]; then echo claude; return 0; fi
  if [ -d "$PWD/.cursor" ] || [ -d "$HOME/.cursor" ]; then echo cursor; return 0; fi
  if [ -d "$HOME/.windsurf" ] || [ -d "$HOME/.codeium/windsurf" ]; then echo windsurf; return 0; fi
  if [ -d "$PWD/.github" ]; then echo copilot; return 0; fi
  return 1
}

if [ -z "$TOOL" ]; then
  if ! TOOL="$(detect_tool)"; then
    echo "error: no supported agent found. Run again with --tool=claude|cursor|windsurf|copilot" >&2
    exit 1
  fi
fi

case "$TOOL" in
  claude)   DEST="$HOME/.claude/skills/$SKILL" ;;
  cursor)   DEST="$PWD/.cursor/skills/$SKILL" ;;
  windsurf) DEST="$HOME/.windsurf/skills/$SKILL" ;;
  copilot)  DEST="$PWD/.github/skills/$SKILL" ;;
  *) echo "error: unknown tool '$TOOL'. Use claude, cursor, windsurf, or copilot." >&2; exit 2 ;;
esac

SCRIPT_DIR=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

mkdir -p "$(dirname "$DEST")"
STAGE="$(mktemp -d "$(dirname "$DEST")/.chatpruner-stage.XXXXXX")"
trap 'rm -rf "$STAGE"' EXIT

fetch() {
  rel="$1"
  target="$STAGE/$rel"
  mkdir -p "$(dirname "$target")"
  if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/$rel" ]; then
    cp "$SCRIPT_DIR/$rel" "$target"
    return 0
  fi
  url="$RAW_BASE/$rel"
  if command -v curl >/dev/null 2>&1; then
    curl --connect-timeout 15 --max-time 120 -fsSL "$url" -o "$target"
  elif command -v wget >/dev/null 2>&1; then
    wget --timeout=30 --tries=2 -qO "$target" "$url"
  else
    echo "error: curl or wget is required to download $rel" >&2
    return 1
  fi
}

fetch "SKILL.md" || { echo "error: could not install SKILL.md" >&2; exit 1; }

for rel in $FILES; do
  [ "$rel" = "SKILL.md" ] && continue
  fetch "$rel" || { echo "error: required file $rel was not installed; existing installation unchanged" >&2; exit 1; }
done

mkdir -p "$DEST"
cp -R "$STAGE/." "$DEST/"

cat <<EOF
ChatPruner installed for $TOOL
  $DEST/SKILL.md
  $DEST/scripts/ledger.py
  $DEST/references/triggers.md
  $DEST/references/anti-patterns.md
  $DEST/references/examples.md

Start a new agent session so it loads the skill.
EOF
