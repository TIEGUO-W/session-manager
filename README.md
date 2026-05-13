# Claude Code Session Manager

A lightweight plugin that adds session management capabilities to Claude Code — browse, search, resume past sessions, and sync transcripts across projects.

## Features

- **List sessions** — view recent sessions with timestamps and first-message previews
- **Search sessions** — full-text search across all session transcripts
- **Resume sessions** — jump to any past session by index or ID prefix
- **Sync sessions** — bidirectional sync of session files across all project directories

## Installation

```bash
bash install.sh
```

This copies the slash commands to `~/.claude/commands/sessions/`, the main script to `~/.claude/scripts/`, and the sync script to `~/.claude/`.

## Usage

### Slash Commands

| Command | Description |
|---------|-------------|
| `/sessions:list [N]` | List the N most recent sessions (default 20) |
| `/sessions:search <keyword>` | Search sessions by keyword |
| `/sessions:resume <index\|id-prefix>` | Resolve index or ID prefix to full session UUID |

### CLI Tool

```bash
python ~/.claude/scripts/session_tool.py list 20
python ~/.claude/scripts/session_tool.py search "bug fix"
python ~/.claude/scripts/session_tool.py resume 3
```

### Session Sync

```bash
bash ~/.claude/sync-sessions.sh
```

This bidirectional sync collects sessions from all project directories into a central hub (`d--code`) and distributes them back, ensuring every project has the full set.

## File Structure

```
~/.claude/
├── commands/sessions/
│   ├── list.md          # /sessions:list
│   ├── search.md        # /sessions:search
│   └── resume.md        # /sessions:resume
├── scripts/
│   └── session_tool.py  # Core CLI
└── sync-sessions.sh     # Session sync script
```

## How It Works

Claude Code stores session transcripts as JSONL files in `~/.claude/projects/{project-name}/`. Each line is a JSON object representing a user message, assistant response, or tool call.

`session_tool.py` reads these JSONL files to extract:
- Session ID (from filename)
- First user message (as a preview)
- Message count
- Last modified time

The sync script (`sync-sessions.sh`) uses file modification times to intelligently merge sessions across project directories — newer files overwrite older ones, and unique sessions are distributed everywhere.

## License

MIT
