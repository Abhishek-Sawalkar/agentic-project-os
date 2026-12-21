#!/usr/bin/env python3
"""PreToolUse hook: block edits, and shell commands, that touch protected paths (exit 2).

Usage in settings.json: python .claude/hooks/protect-paths.py ".env" "secrets/" ".git/" ".ai/PROJECT.md"
Each argument is a plain substring matched against the file path (Edit/Write) or the command text (Bash/PowerShell),
with / separators. Avoid a leading / (some shells rewrite it). A command that merely mentions a pattern is blocked too.
Windows paths arrive with backslashes, so they are normalized first (documented behavior).
"""
import json
import sys

try:
    data = json.load(sys.stdin)
except Exception:
    print("protect-paths: cannot read hook input, blocking to be safe", file=sys.stderr)
    sys.exit(2)

ti = data.get("tool_input", {})
path = str(ti.get("file_path") or ti.get("command") or "").replace("\\", "/")
for pat in sys.argv[1:]:
    if pat.replace("\\", "/") in path:
        print(f"Blocked: this call matches protected pattern '{pat}'. Ask the user to change it: {path[:120]}", file=sys.stderr)
        sys.exit(2)
sys.exit(0)
