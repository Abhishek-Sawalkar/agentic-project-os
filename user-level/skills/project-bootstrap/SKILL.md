---
name: project-bootstrap
description: Sets a folder up as an Agentic Project OS project. Runs git init if needed, creates .ai/ (PROJECT, PLAN, STANDARDS, BACKLOG, GLOSSARY, PROGRESS, runs, a live agent-flow page, a toolkit version stamp), an empty .claude/agents/, AGENTS.md and CLAUDE.md, and writes .claude/settings.json so every new Claude Code conversation there starts as the orchestrator and can wait for workers. Optionally installs the gate and pre-edit hooks. Use first in any new or existing project, before discovery, and again to add hooks after the user approves the gate commands.
---

# project-bootstrap

Works in VS Code and the terminal alike: it only writes files. It never overwrites an existing file.

## Steps

1. Run the plan and read it to the user. Nothing is written yet:
   ```
   python "${CLAUDE_SKILL_DIR}/scripts/bootstrap.py"
   ```
   It lists what it would create, keep or merge. It runs `git init` only if the folder is not already inside a repository.
2. Ask the user to approve. Existing project: say it keeps every file that exists and changes nothing in their code.
3. Apply:
   ```
   python "${CLAUDE_SKILL_DIR}/scripts/bootstrap.py" --apply
   ```
   Add `--no-git` if the user does not want a repository.
4. Tell the user: settings take effect in a **new conversation** in this folder. The current one keeps running as it is. The live agent-flow page is `.ai/flow/index.html`: open it in a browser, it redraws every 2 seconds. Skip it with `--no-flow`.
5. Hooks, later: once PROJECT.md or STANDARDS.md names the build, lint and test commands, and the user approves them and the protected paths, re-run with:
   ```
   python "${CLAUDE_SKILL_DIR}/scripts/bootstrap.py" --apply --gates "npm run lint" "npm test" --protect ".env" "secrets/" ".git/"
   ```
   A protected pattern is a path matched by component, not by substring: `.env` matches a file named `.env` or `.env.local`, `secrets/` anything under a folder named secrets, `.claude/hooks/` anything under that folder. For Bash and PowerShell each word of the command is checked as a path; quoted text with spaces (a commit message) and heredoc bodies are not, so mentioning `.env` in prose is allowed. Write patterns without a leading slash. It copies the two hook scripts into `.claude/hooks/` and merges the SubagentStop and PreToolUse hooks into settings. The gates stop the `developer` from finishing while red; for another role pack pass `--gate-agent NAME`. A gate command that starts with `python` runs with the project's `.venv` once it exists, so gates need no edit later; a gate that cannot run at all (tool missing) does not block the developer. They are not on `Stop`, because that would block the Orchestrator while checks are red. Check them any time with `python .claude/hooks/run-gates.py --check <commands>`. It needs `python` on PATH.

## What it sets, and why

- `"agent": "orchestrator"`: new conversations in this folder start as the Orchestrator. `--agent` on the command line still overrides it.
- `"env": {"CLAUDE_CODE_FORK_SUBAGENT": "0"}`: on Claude Code 2.1.302 or later, interactive and VS Code sessions start subagents in the background and cannot wait for them. This lets the Orchestrator wait for the Manager, and the Manager for its workers.
- `"permissions": {"allow": [...]}`: `Read(~/.claude/agent-os/**)` lets the skills read the installed templates without a prompt; `git worktree remove`, `git worktree prune` and `git branch -D worktree-agent-*` are the client's standing permission for agents to clean up their own worktrees. Nothing else is pre-approved.
- `.claude/agents/` is created empty, so it exists when the session starts: a new folder created mid-session is not watched, and the first agent file would need a restart to load.
- `.ai/.toolkit-version` records which toolkit version made the project. For a project made earlier, run `bootstrap.py --apply --upgrade`: it refreshes the hook scripts (old ones kept as `.bak`), adds anything missing, and the Orchestrator then revises the Manager with `manager-builder`. A hook script is protected from agents, so the user runs the upgrade command themselves.

If the script reports a NOTE (an `agent` or env value already set differently, or a terminal Claude Code too old for nested agents), tell the user and leave it.
