#!/usr/bin/env python3
"""SubagentStop hook for the developer: run the gate commands; block finishing (exit 2) while any is red.

Usage in settings.json: python .claude/hooks/run-gates.py "python -m pytest -q" "python -m ruff check ."
Dry run (the Orchestrator does this before the first build): python .claude/hooks/run-gates.py --check "<same commands>"

Exit 0 = allow. Exit 2 = send the agent back to work, stderr is shown to it. Not on Stop: that fires for the Orchestrator.
Runs in the agent's own directory (hook input `cwd`), so a worktree is tested, not the main copy.
A command that starts with `python` or `python3` runs with the project's own interpreter when one exists
(.venv or venv, looked up in CLAUDE_PROJECT_DIR then the agent's directory), so the gates need no edit once the
environment exists. Three outcomes per command: PASS, RED (the code fails the check: the agent is sent back) and
CANNOT RUN (the tool or module is missing: not the agent's fault, so it is not blocked; a note goes to
.ai/runs/GATE-CANNOT-RUN.txt and the Orchestrator's own gate run reports it). Claude Code ends the turn anyway
after 8 consecutive blocked stops (documented cap). Needs `python` on PATH.
"""
import json
import os
import re
import subprocess
import sys

check = "--check" in sys.argv
cmds = [c for c in sys.argv[1:] if c != "--check"]
hook = None
if not check:
    try:
        hook = json.load(sys.stdin)
    except Exception:
        hook = None
cwd = hook.get("cwd") if isinstance(hook, dict) else None
if not (cwd and os.path.isdir(cwd)):
    cwd = None
project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def project_python():
    for base in (project, cwd):
        for rel in (".venv/Scripts/python.exe", ".venv/bin/python", "venv/Scripts/python.exe", "venv/bin/python"):
            if base and os.path.isfile(os.path.join(base, rel)):
                return os.path.join(base, rel).replace("\\", "/")
    return None


def resolve(cmd, py):
    m = re.match(r"\s*(python3?)(?=\s|$)", cmd)
    return f'"{py}"' + cmd[m.end():] if (m and py) else cmd


def cannot_run(cmd, r):
    out = r.stdout + r.stderr
    mod = re.search(r"-m\s+([\w.]+)", cmd)
    return (r.returncode in (127, 9009)
            or re.search(r"is not recognized as an internal or external command|command not found", out) is not None
            or bool(mod and re.search(rf"No module named '?{re.escape(mod.group(1))}", out)))


py = project_python()
results = []  # (status, shown command, tail)
for cmd in cmds:
    run = resolve(cmd, py)
    r = subprocess.run(run, shell=True, capture_output=True, text=True, cwd=cwd or (os.getcwd() if check else None))
    tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-20:])
    results.append(("PASS" if r.returncode == 0 else "CANNOT RUN" if cannot_run(cmd, r) else "RED", run, tail, r.returncode))

if check:
    for status, run, tail, rc in results:
        print(f"{status:10} {run} (exit {rc})" + (f"\n{tail}" if status != "PASS" else ""))
    print("\nInterpreter: " + (py or "system python (no .venv found)"))
    sys.exit(0)

broken = [x for x in results if x[0] == "CANNOT RUN"]
if broken:
    try:
        os.makedirs(os.path.join(project, ".ai", "runs"), exist_ok=True)
        with open(os.path.join(project, ".ai", "runs", "GATE-CANNOT-RUN.txt"), "a", encoding="utf-8") as f:
            for _, run, tail, rc in broken:
                f.write(f"{run} (exit {rc})\n{tail}\n\n")
    except OSError:
        pass

red = [x for x in results if x[0] == "RED"]
if red:
    flow = os.path.join(project, ".ai", "flow", "events.jsonl")
    if os.path.exists(flow) and isinstance(hook, dict) and hook.get("agent_id"):  # shows 'sent back' in the flow view
        with open(flow, "a", encoding="utf-8") as f:
            f.write(json.dumps({"hook_event_name": "GateRed", "session_id": hook.get("session_id"), "agent_id": hook["agent_id"]}) + "\n")
    msg = "\n\n".join(f"GATE FAILED: {run} (exit {rc})\n{tail}" for _, run, tail, rc in red)
    print(msg + "\n\nFix the failures before finishing. Do not mark the task done.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
