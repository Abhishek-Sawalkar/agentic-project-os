#!/usr/bin/env python3
"""SubagentStop hook for the developer: run the gate commands; block finishing (exit 2) while any is red.

Not on Stop: that fires for the Orchestrator, which must be able to pause at Gate 4 with red checks.

Usage in settings.json: python .claude/hooks/run-gates.py "npm run lint" "npm test"
Exit 0 = allow. Exit 2 = send the agent back to work, stderr is shown to it.
Runs in the agent's own directory (hook input `cwd`), so a worktree is tested, not the main copy.
Claude Code ends the turn anyway after 8 consecutive blocked stops (documented cap).
Needs `python` on PATH (use `python3` on macOS/Linux if that is the name there).
"""
import json
import os
import subprocess
import sys

try:
    cwd = json.load(sys.stdin).get("cwd")
except Exception:
    cwd = None
if not (cwd and os.path.isdir(cwd)):
    cwd = None

failed = []
for cmd in sys.argv[1:]:
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-20:])
        failed.append(f"GATE FAILED: {cmd} (exit {r.returncode})\n{tail}")

if failed:
    print("\n\n".join(failed) + "\n\nFix the failures before finishing. Do not mark the task done.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
