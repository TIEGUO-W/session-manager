#!/bin/bash
# Install Claude Code Session Manager plugin
set -euo pipefail

CLAUDE_DIR="$HOME/.claude"
SCRIPTS_DIR="$CLAUDE_DIR/scripts"
COMMANDS_DIR="$CLAUDE_DIR/commands/sessions"

echo "=== Claude Code Session Manager Installer ==="

mkdir -p "$SCRIPTS_DIR"
mkdir -p "$COMMANDS_DIR"

# Core tool
cp session_tool.py "$SCRIPTS_DIR/session_tool.py"
chmod +x "$SCRIPTS_DIR/session_tool.py"
echo "[OK] session_tool.py → $SCRIPTS_DIR/"

# Slash commands
cp commands/*.md "$COMMANDS_DIR/"
echo "[OK] Slash commands → $COMMANDS_DIR/"

# Sync script
cp sync-sessions.sh "$CLAUDE_DIR/sync-sessions.sh"
chmod +x "$CLAUDE_DIR/sync-sessions.sh"
echo "[OK] sync-sessions.sh → $CLAUDE_DIR/"

echo ""
echo "=== Installation complete ==="
echo "Try: /sessions:list"
echo "Try: /sessions:search <keyword>"
echo "Try: /sessions:resume 1"
echo ""
echo "Manual sync: bash ~/.claude/sync-sessions.sh"
