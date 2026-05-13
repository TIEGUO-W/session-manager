"""Claude Code Session Manager — parse JSONL sessions for browsing/search/resume."""
import json
import os
import sys
import glob
from datetime import datetime


def get_project_name(cwd: str) -> str:
    """Derive the project directory name from CWD, matching Claude Code's scheme.

    Claude Code replaces ':\\\\' with '--' and '\\\\' with '-'.
    E.g. 'D:\\\\' → 'D--', 'C:\\\\Users\\\\wangk' → 'C--Users-wangk'
    """
    env_proj = os.environ.get("CLAUDE_PROJECT_DIR", "")
    path = env_proj if env_proj else cwd
    normalized = os.path.normpath(path)
    # Replace drive letter colon-backslash pattern: "C:\" → "C--"
    result = normalized.replace(":\\", "--").replace("\\", "-").replace("/", "-").lower()
    return result


def get_session_dir() -> str:
    """Return the path to the current project's session directory."""
    cwd = os.getcwd()
    project_name = get_project_name(cwd)
    sessions_base = os.path.join(os.path.expanduser("~"), ".claude", "projects")
    session_dir = os.path.join(sessions_base, project_name)

    if os.path.isdir(session_dir):
        return session_dir

    # Fallback: scan for a directory starting with similar prefix
    for name in os.listdir(sessions_base):
        full = os.path.join(sessions_base, name)
        if os.path.isdir(full) and name.startswith(project_name[:4]):
            return full

    sys.exit(f"Session directory not found: {session_dir}")


def parse_session(filepath: str) -> dict | None:
    """Stream a JSONL file and extract session metadata."""
    sid = os.path.basename(filepath).replace(".jsonl", "")
    first_user_msg = ""
    mtime = os.path.getmtime(filepath)
    msg_count = 0

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    obj = json.loads(line.strip())
                    if obj.get("type") == "user" and not first_user_msg:
                        msg = obj.get("message", {}).get("content", "")
                        if isinstance(msg, list):
                            for block in msg:
                                if isinstance(block, dict) and block.get("type") == "text":
                                    first_user_msg = block.get("text", "")[:200]
                                    break
                        elif isinstance(msg, str):
                            first_user_msg = msg[:200]
                    if obj.get("type") in ("user", "assistant"):
                        msg_count += 1
                except (json.JSONDecodeError, KeyError):
                    pass
    except Exception:
        return None

    if not first_user_msg:
        first_user_msg = "(empty)"

    return {
        "id": sid,
        "mtime": mtime,
        "date": datetime.fromtimestamp(mtime).strftime("%m-%d %H:%M"),
        "first_msg": first_user_msg,
        "msg_count": msg_count,
    }


def cmd_list(args):
    """List recent sessions."""
    limit = int(args[0]) if args else 20
    session_dir = get_session_dir()
    sessions = []
    for f in glob.glob(os.path.join(session_dir, "*.jsonl")):
        info = parse_session(f)
        if info:
            sessions.append(info)
    sessions.sort(key=lambda x: x["mtime"], reverse=True)

    for i, s in enumerate(sessions[:limit]):
        short_id = s["id"][:8]
        msg = s["first_msg"].replace("\n", " ")[:100]
        print(f"{i+1:2d}. [{s['date']}] {short_id} | {msg}")

    print(f"\nTotal: {len(sessions)} sessions | 使用 /sessions:resume <序号> 跳转")


def cmd_search(args):
    """Search sessions by keyword."""
    if not args:
        print("Usage: session_tool.py search <keyword>")
        return
    keyword = " ".join(args).lower()
    session_dir = get_session_dir()
    matches = []

    for f in glob.glob(os.path.join(session_dir, "*.jsonl")):
        sid = os.path.basename(f).replace(".jsonl", "")
        mtime = os.path.getmtime(f)
        date_str = datetime.fromtimestamp(mtime).strftime("%m-%d %H:%M")
        first_msg = ""
        match_lines = []

        try:
            with open(f, "r", encoding="utf-8") as fh:
                for line in fh:
                    try:
                        obj = json.loads(line.strip())
                        if obj.get("type") == "user":
                            msg = obj.get("message", {}).get("content", "")
                            text = ""
                            if isinstance(msg, list):
                                for block in msg:
                                    if isinstance(block, dict) and block.get("type") == "text":
                                        text += block.get("text", "")
                            elif isinstance(msg, str):
                                text = msg
                            if not first_msg:
                                first_msg = text[:150]
                            if keyword in text.lower():
                                idx = text.lower().find(keyword)
                                start = max(0, idx - 20)
                                end = min(len(text), idx + len(keyword) + 40)
                                match_lines.append("..." + text[start:end].replace("\n", " ") + "...")
                    except (json.JSONDecodeError, KeyError):
                        pass
        except Exception:
            continue

        if match_lines:
            matches.append({
                "id": sid,
                "date": date_str,
                "mtime": mtime,
                "first_msg": first_msg[:120] or "(empty)",
                "matches": match_lines,
            })

    matches.sort(key=lambda x: x["mtime"], reverse=True)

    if not matches:
        print(f'未找到包含 "{keyword}" 的会话')
        return

    print(f'[search] "{keyword}" — found {len(matches)} sessions:\n')
    for i, m in enumerate(matches):
        print(f"{i+1:2d}. [{m['date']}] {m['id'][:8]} | {m['first_msg'][:100]}")
        for line in m["matches"][:3]:
            print(f"    -> {line.strip()[:120]}")
        print()


def cmd_resume(args):
    """Resolve index or ID prefix to full session UUID."""
    if not args:
        print("Usage: session_tool.py resume <index|id-prefix>")
        return
    target = args[0].strip().lower()
    session_dir = get_session_dir()

    sessions = []
    for f in glob.glob(os.path.join(session_dir, "*.jsonl")):
        info = parse_session(f)
        if info:
            sessions.append(info)
    sessions.sort(key=lambda x: x["mtime"], reverse=True)

    # Try index number
    try:
        idx = int(target)
        if 1 <= idx <= len(sessions):
            s = sessions[idx - 1]
            print(f"[OK] Session: {s['id']}")
            print(f"     {s['first_msg'][:120]}")
            print(f"\n    Run: /resume {s['id']}")
            return
    except ValueError:
        pass

    # Try ID prefix match
    matches = [s for s in sessions if s["id"].startswith(target)]
    if len(matches) == 1:
        s = matches[0]
        print(f"[OK] Session: {s['id']}")
        print(f"     {s['first_msg'][:120]}")
        print(f"\n    Run: /resume {s['id']}")
    elif len(matches) > 1:
        print(f"Found {len(matches)} matches, use a longer ID prefix:")
        for m in matches:
            print(f"  {m['id'][:16]}... | {m['first_msg'][:80]}")
    else:
        print(f'No match for "{target}"')
        print(f'Hint: use /sessions:list to see sessions, or use an index number (e.g. resume 3)')


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: session_tool.py <list|search|resume> [args...]")
        print("  list [N]         列出最近 N 个会话 (默认 20)")
        print("  search <keyword>  搜索包含关键词的会话")
        print("  resume <idx|id>   通过序号或 ID 前缀获取完整会话 UUID")
        sys.exit(1)

    cmd = sys.argv[1]
    args = sys.argv[2:]

    if cmd == "list":
        cmd_list(args)
    elif cmd == "search":
        cmd_search(args)
    elif cmd == "resume":
        cmd_resume(args)
    else:
        print(f"Unknown command: {cmd}")
        print("Available: list, search, resume")
        sys.exit(1)
