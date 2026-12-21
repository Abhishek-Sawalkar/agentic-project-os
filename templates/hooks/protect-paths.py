#!/usr/bin/env python3
"""PreToolUse hook: block edits, and shell commands, that touch protected paths (exit 2).

Usage in settings.json: python .claude/hooks/protect-paths.py ".env" "secrets/" ".claude/hooks/" "Options/holdout"
A pattern is a path, written with / separators and no leading /. Matching is by path component, not by substring:
  ".env"             a file or folder named .env, or .env.<anything> (not "dev.environment.py", not the word in prose)
  "credentials.json" a file with exactly that name
  "secrets/"         anything under a folder named secrets (trailing / = folder)
  ".claude/hooks/"   anything under that folder path
Edit/Write/NotebookEdit: the file path is checked. Bash/PowerShell: each word of the command is checked as a path.
Text inside quotes that contains spaces (a commit message, an echo) and heredoc bodies are prose, not paths, and are
skipped; `python -c "open('.env')"` is caught, because that word has no spaces. A guard against accidents, not an adversary.
Windows paths arrive with backslashes, so they are normalized first.
"""
import json
import re
import shlex
import sys


def parts(path):
    return [p for p in path.replace("\\", "/").split("/") if p and p != "."]


def hit(path_parts, pat):
    pp = parts(pat)
    if not pp:
        return False
    folder = pat.replace("\\", "/").endswith("/")
    n = len(pp)
    for i in range(len(path_parts) - n + 1):
        seg = path_parts[i:i + n]
        if seg[:-1] != pp[:-1]:
            continue
        last, want = seg[-1], pp[-1]
        if last == want or (not folder and want.startswith(".") and last.startswith(want + ".")):
            return True
    return False


def words(command):
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1[^\n]*\n.*?\n\s*\2\s*(?:\n|$)", "\n", command.replace("\r", ""), flags=re.S)
    try:
        toks = shlex.split(command.replace("\\", "/"), posix=True)
    except ValueError:
        toks = command.replace("\\", "/").split()
    for t in toks:
        if re.search(r"\s", t):
            continue  # quoted prose
        for w in re.split(r"[\"'()=,;<>|&:]+", t):
            if w:
                yield w


try:
    data = json.load(sys.stdin)
except Exception:
    print("protect-paths: cannot read hook input, blocking to be safe", file=sys.stderr)
    sys.exit(2)

ti = data.get("tool_input") or {}
if ti.get("command"):
    candidates = list(words(str(ti["command"])))
else:
    candidates = [str(ti.get("file_path") or ti.get("notebook_path") or "")]
for cand in candidates:
    cp = parts(cand)
    for pat in sys.argv[1:]:
        if hit(cp, pat):
            print(f"Blocked: this call touches protected path '{pat}' ({cand[:100]}). Ask the user to change it.", file=sys.stderr)
            sys.exit(2)
sys.exit(0)
