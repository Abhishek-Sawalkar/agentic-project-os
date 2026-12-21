#!/usr/bin/env python3
"""project-bootstrap: set a project up for the Orchestrator. Plan by default; --apply to write.

  python bootstrap.py [--dir DIR] [--apply] [--no-git]
                      [--gates CMD ...] [--gate-agent NAME] [--protect PATTERN ...] [--no-flow] [--upgrade] [--templates DIR]

Creates only what is missing and never overwrites: git repo, .ai/ (PROJECT, PLAN, STANDARDS, BACKLOG, GLOSSARY,
PROGRESS, runs/, flow/, .toolkit-version), .claude/agents/ (exists before the session starts, so the first agent file
loads without a restart), AGENTS.md, CLAUDE.md (@AGENTS.md), .claude/settings.json (agent + fork-mode env,
merged into any existing file, plus read access to the installed templates and standing permission to remove the
worktrees and branches agents create). --upgrade also refreshes the hook scripts already in .claude/hooks/ from the
templates (old copy kept as .bak) and re-stamps the toolkit version, for a project made with an older toolkit. Unless --no-flow it adds the flow-view hooks (.claude/hooks/flow.py -> .ai/flow/index.html). With --gates/--protect it also copies the hook scripts to
.claude/hooks/ and merges SubagentStop / PreToolUse hooks. Stdlib only.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AGENT = "orchestrator"
ALLOW = ["Read(~/.claude/agent-os/**)",  # skills read the installed templates from outside the project
         "Bash(git worktree remove:*)", "Bash(git worktree prune:*)",  # standing permission: agents clean up their own worktrees
         "Bash(git branch -D worktree-agent-*)", "Bash(git branch -d worktree-agent-*)"]
ENV = {"CLAUDE_CODE_FORK_SUBAGENT": "0"}  # lets the Orchestrator wait for the Manager, and the Manager for workers (v2.1.302+ default is background)
MIN_VERSION = (2, 1, 219)  # nested agents: the Manager starts the workers


def version_note():
    """Nested mode needs MIN_VERSION. Checks the terminal CLI only; VS Code bundles its own copy."""
    exe = shutil.which("claude")
    if not exe:
        return []
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", out)
    if m and tuple(map(int, m.groups())) < MIN_VERSION:
        return [f"NOTE     terminal Claude Code is {m.group(0)}; nested agents need {'.'.join(map(str, MIN_VERSION))}+: update it"]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument("--gates", nargs="*", default=[])
    ap.add_argument("--gate-agent", default="developer", help="agent that may not finish while a gate is red")
    ap.add_argument("--no-flow", action="store_true", help="skip the live agent-flow view")
    ap.add_argument("--upgrade", action="store_true", help="refresh hook scripts and the version stamp of an older project")
    ap.add_argument("--protect", nargs="*", default=[])
    ap.add_argument("--templates", default=str(Path.home() / ".claude" / "agent-os" / "templates"))
    a = ap.parse_args()

    root, tpl = Path(a.dir).resolve(), Path(a.templates)
    if not tpl.is_dir():
        print(f"ERROR templates not found: {tpl} (run the toolkit installer first)")
        return 2
    log = []

    def do(msg, fn=None):
        log.append(msg)
        if a.apply and fn:
            fn()

    def copy_if_missing(src, dst):
        if dst.exists() and a.upgrade and dst.parent.name == "hooks" and dst.read_bytes() != src.read_bytes():
            do(f"upgrade  {dst.relative_to(root)} (old copy kept as {dst.name}.bak)",
               lambda: (shutil.copyfile(dst, dst.with_name(dst.name + ".bak")), shutil.copyfile(src, dst)))
        elif dst.exists():
            log.append(f"keep     {dst.relative_to(root)} (exists)")
        else:
            do(f"create   {dst.relative_to(root)}", lambda: (dst.parent.mkdir(parents=True, exist_ok=True), shutil.copyfile(src, dst)))

    # git
    in_repo = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
                             capture_output=True, text=True).returncode == 0 if root.exists() else False
    if in_repo:
        log.append("keep     git repository (exists)")
    elif a.no_git:
        log.append("skip     git init (--no-git)")
    else:
        do("run      git init", lambda: (root.mkdir(parents=True, exist_ok=True),
                                         subprocess.run(["git", "init", "-q", str(root)], check=True)))
    if not root.exists():
        do(f"create   {root}", lambda: root.mkdir(parents=True))

    # .ai files and AGENTS.md / CLAUDE.md
    for n in ("PROJECT.md", "PLAN.md", "STANDARDS.md", "BACKLOG.md", "GLOSSARY.md", "PROGRESS.md"):
        copy_if_missing(tpl / n, root / ".ai" / n)
    runs = root / ".ai" / "runs" / ".gitkeep"
    if not runs.exists():
        do("create   .ai/runs/", lambda: (runs.parent.mkdir(parents=True, exist_ok=True), runs.touch()))
    agents = root / ".claude" / "agents" / ".gitkeep"
    if not agents.parent.exists():
        do("create   .claude/agents/ (must exist before the session starts, or the first agent file needs a restart to load)",
           lambda: (agents.parent.mkdir(parents=True, exist_ok=True), agents.touch()))
    ver_src, ver_dst = tpl / "VERSION", root / ".ai" / ".toolkit-version"
    ver = ver_src.read_text(encoding="utf-8").strip() if ver_src.exists() else "0"
    old = ver_dst.read_text(encoding="utf-8").strip() if ver_dst.exists() else None
    if old is None or (a.upgrade and old != ver):
        do(f"{'create' if old is None else 'update'}   .ai/.toolkit-version ({old or 'none'} -> {ver})",
           lambda: (ver_dst.parent.mkdir(parents=True, exist_ok=True), ver_dst.write_text(ver + "\n", encoding="utf-8")))
    elif old != ver:
        log.append(f"NOTE     project was made with toolkit version {old}, installed is {ver}: run with --upgrade, then have the Orchestrator revise the Manager (manager-builder)")
    copy_if_missing(tpl / "AGENTS.md", root / "AGENTS.md")
    claude_md = root / "CLAUDE.md"
    if not claude_md.exists():
        do("create   CLAUDE.md (@AGENTS.md)", lambda: claude_md.write_text("@AGENTS.md\n", encoding="utf-8"))
    elif "@AGENTS.md" not in claude_md.read_text(encoding="utf-8", errors="replace"):
        log.append("NOTE     CLAUDE.md exists without '@AGENTS.md': add that line yourself, not changed")
    else:
        log.append("keep     CLAUDE.md (already imports AGENTS.md)")

    # settings.json merge
    sp = root / ".claude" / "settings.json"
    cur = {}
    if sp.exists():
        try:
            cur = json.loads(sp.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"ERROR cannot parse {sp}: {e}")
            return 2
    new, notes = json.loads(json.dumps(cur)), []
    if new.get("agent") in (None, AGENT):
        new["agent"] = AGENT
    else:
        notes.append(f"NOTE     settings 'agent' is '{new['agent']}', left as is (use --agent {AGENT} to override per session)")
    env = new.setdefault("env", {})
    for k, v in ENV.items():
        if k not in env:
            env[k] = v
        elif env[k] != v:
            notes.append(f"NOTE     env {k}={env[k]!r} kept; needs {v!r} so agents can wait for the agents they start")
    depth = env.get("CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH")
    if depth in ("0", "1"):
        notes.append(f"NOTE     env CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH={depth!r} blocks nested agents; needs 2 or more")
    notes += version_note()

    allow = new.setdefault("permissions", {}).setdefault("allow", [])
    for r in ALLOW:
        if r not in allow:
            allow.append(r)

    hdir = root / ".claude" / "hooks"
    hooks = new.setdefault("hooks", {})

    def add(event, matcher, script, args):
        cmd = (f'python "$CLAUDE_PROJECT_DIR/.claude/hooks/{script}" ' + " ".join(json.dumps(x) for x in args)).rstrip()
        groups = hooks.setdefault(event, [])
        if any(h.get("command") == cmd for g in groups for h in g.get("hooks", [])):
            return
        g = {"hooks": [{"type": "command", "command": cmd, "timeout": 600 if script == "run-gates.py" else 10}]}
        if matcher:
            g["matcher"] = matcher
        groups.append(g)

    if not a.no_flow:
        copy_if_missing(tpl / "hooks" / "flow.py", hdir / "flow.py")
        for event, matcher in (("PreToolUse", "Agent|Task"), ("PostToolUse", "Agent|Task"), ("SubagentStart", None), ("SubagentStop", None)):
            add(event, matcher, "flow.py", [])
        ign = root / ".ai" / "flow" / ".gitignore"
        if not ign.exists():
            do("create   .ai/flow/ (live agent-flow view, not committed)", lambda: (ign.parent.mkdir(parents=True, exist_ok=True), ign.write_text("*\n", encoding="utf-8")))
    if a.upgrade:  # hook scripts this project already has
        for n in ("run-gates.py", "protect-paths.py", "flow.py"):
            if (hdir / n).exists():
                copy_if_missing(tpl / "hooks" / n, hdir / n)
    if a.gates or a.protect:
        for n in ("run-gates.py", "protect-paths.py"):
            copy_if_missing(tpl / "hooks" / n, hdir / n)
        if a.gates:
            add("SubagentStop", a.gate_agent, "run-gates.py", a.gates)
            if any("run-gates.py" in h.get("command", "") for g in hooks.get("Stop", []) for h in g.get("hooks", [])):
                notes.append("NOTE     run-gates.py is also on the Stop hook: remove it there, it blocks the Orchestrator while checks are red")
        if a.protect:
            add("PreToolUse", "Edit|Write|NotebookEdit|Bash|PowerShell", "protect-paths.py", a.protect)

    if not hooks:
        new.pop("hooks")
    if new != cur:
        do(("update   " if sp.exists() else "create   ") + ".claude/settings.json",
           lambda: (sp.parent.mkdir(parents=True, exist_ok=True), sp.write_text(json.dumps(new, indent=2) + "\n", encoding="utf-8")))
    else:
        log.append("keep     .claude/settings.json (already set)")
    log += notes

    print(("APPLIED" if a.apply else "PLAN (nothing written; add --apply)") + f" for {root}")
    print("\n".join("  " + x for x in log))
    if a.apply:
        if new.get("agent") == AGENT:
            print("\nNew conversations in this folder now start as the Orchestrator.")
        if not a.no_flow:
            print(f"Live agent flow: open {root / '.ai' / 'flow' / 'index.html'} in a browser.")
        else:
            print(f"\nNot the default here: settings 'agent' is '{new.get('agent')}'. Use `claude --agent {AGENT}` or change it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
