# Agentic Project OS toolkit

An Orchestrator agent, six general skills and project templates, installed once and reused on any project. Design: `Agentic Project OS Master Plan v1.md`. This folder is the toolkit, not a project.

**Mode:** nested. The Orchestrator (main session) starts only the Manager, and the Manager starts the workers. Needs Claude Code 2.1.219 or later. The Manager cannot talk to you, so it returns to the Orchestrator at each gate. Because it starts the workers it judges, it may not overrule the Verifier, and the Orchestrator re-runs the gates itself before reporting a pass.

## What is here

| Path | Purpose |
| --- | --- |
| `user-level/agents/orchestrator.md` | The main-session agent |
| `user-level/skills/` | `project-bootstrap` (with `scripts/bootstrap.py`), `discovery-interview`, `project-plan`, `plan-grill`, `manager-builder`, `agent-lint` (with `scripts/lint.py`) |
| `templates/` | Agent spec, PROJECT / PLAN / STANDARDS / GLOSSARY / PROGRESS / AGENTS, `hooks/` (gates, protected paths, flow view) |
| `scripts/install-user-level.{sh,ps1}` | Installer, dry run by default |
| `evals/README.md` | Format for the toolkit's own test tasks (no tasks yet) |

## Install

Check your Claude Code first: `claude --version`. It must be 2.1.219 or later (VS Code bundles its own copy). Needs `python` on PATH for `agent-lint`, `project-bootstrap` and the hooks.

```
# macOS / Linux / Git Bash                      # Windows PowerShell
sh scripts/install-user-level.sh                .\scripts\install-user-level.ps1
sh scripts/install-user-level.sh --apply        .\scripts\install-user-level.ps1 -Apply
```

Without `--apply` it only prints the plan. It installs:

- agent -> `~/.claude/agents/`
- skills -> `~/.claude/skills/` and `~/.agents/skills/` (Codex reads that one; skip with `--no-codex`). To update after editing the toolkit, re-run with `--force`; replaced files are backed up under `~/.claude/agent-os/backups/`
- templates -> `~/.claude/agent-os/templates/` (the skills read them from there)

Shell default is symlinks (toolkit edits go live; `--copy` to copy). PowerShell default is copy (`-Symlink` needs Developer Mode). An existing different file is never overwritten without `--force`.

## Start a project (inside Claude Code, no command prompt)

1. Open the project folder in VS Code (empty for a new project, or your existing repo) and start a **new conversation**.
2. Type: `/project-bootstrap` (or "set this folder up with the project-bootstrap skill"). It shows a plan, you say yes, and it runs `git init` if needed, creates `.ai/`, `AGENTS.md`, `CLAUDE.md` and `.claude/settings.json`.
3. Start another **new conversation** in the same folder. It now starts as the Orchestrator because settings contain `"agent": "orchestrator"`. Describe what you want to build, or say "take over this project".

Claude Code asks you to trust the folder the first time; accept it, or the project's permission rules are ignored. Writes into `.claude/` (the Manager and role files) always prompt once per session: that is a Claude Code safety rule that settings cannot switch off. A new agent file loads at your next message in the same conversation (bootstrap creates `.claude/agents/` up front so the very first one does too). If the Orchestrator ever says an agent is "not found", just send "continue".

How a project runs, in order:

1. **Interview.** The Orchestrator asks 2-4 questions at a time and writes `.ai/PROJECT.md`.
2. **Plan.** `project-plan` writes `.ai/PLAN.md` in plain words: features, how someone uses it, milestones, approach, risks.
3. **Grill.** `plan-grill` asks you scenario questions one at a time ("this input gives this result, is that right?"), fixes the plan wherever your answer shows a misunderstanding, and logs each fix. You never have to read the files. **Gate 1:** approve both.
4. **Manager.** Built from the approved files (**Gate 2**). Its `setup` phase writes `STANDARDS.md`, `TASKS.md` and the roles it needs (**Gate 3**).
5. **Tasks, on their own.** After Gate 3 the Orchestrator works through every task alone: brief, failing checks, build, verify, its own re-check, next task. You are asked nothing routine. It stops only for a **major** matter: a change the plan does not cover, a requirement still unmet after 3 loops, or something only you can do or allow (live API or real money, credentials, installs, pushing, deleting data). Even then it parks that task and carries on with the rest, and asks once, with all questions together, when nothing else can move. Small decisions it takes itself, marks `(auto)` and lists in the final report; reviewer nitpicks go to `.ai/BACKLOG.md`. The run ends with one report. Agent worktrees and branches are removed after merging, without asking.

**Older project?** Run `python ~/.claude/skills/project-bootstrap/scripts/bootstrap.py --apply --upgrade` in it yourself (agents may not touch the hook scripts), then let the Orchestrator revise the Manager. A project records the toolkit version it was made with in `.ai/.toolkit-version`, and the Orchestrator tells you when it differs.

**Stretch goals (deliberately ambitious, used sparingly):** where a project gains from it, the plan lists up to three, such as "make it 100x faster" or "delete half the code without breaking anything". Each is tried once after its milestone, on its own branch, and kept only if every check still passes and you accept it. They never become requirements. The verifier always works this way: it assumes the code is wrong, hunts implicit invariants with property-style tests, and turns every bug it finds into a permanent test.

**Live view:** open `.ai/flow/index.html` in a browser. It redraws every 2 seconds and shows only the agent tree (who started whom), which agent is working now, and how many have run. It is not committed to git.

From then on every prompt in that folder goes to the Orchestrator. Small tasks take the quick path; larger work goes through the gates. Check it is active: ask "which agent are you?" in a new conversation.

Terminal alternative: `claude --agent orchestrator` in the folder (works even before bootstrap). The flag overrides the setting for that session.

What the settings do: `"agent": "orchestrator"` makes new conversations in this folder start as the Orchestrator, and `"env": {"CLAUDE_CODE_FORK_SUBAGENT": "0"}` lets it wait for the Manager, and the Manager for its workers (on Claude Code 2.1.302+ interactive and VS Code sessions otherwise run subagents in the background). Only bootstrapped folders are affected. Setting `"agent"` in `~/.claude/settings.json` would apply it to every folder; the agent's prompt replaces the normal Claude Code prompt, so that is not recommended.

Existing project: bootstrap keeps every file that exists and never edits your code. The Orchestrator then reads the repo, README, config and git history, drafts the files, and asks you only to confirm gaps. It writes only `.ai/`, `.claude/`, `AGENTS.md` and `CLAUDE.md`. Layout changes are proposed, never applied.

Enforcement is opt-in: once the build, lint and test commands and the protected paths are approved, the Orchestrator re-runs `project-bootstrap` with `--gates` and `--protect`, which copies the hook scripts to `.claude/hooks/` and merges the hooks into settings. The gates run when the `developer` agent tries to finish (`SubagentStop`), not when the Orchestrator pauses for you.

## Use it on another machine (for example, at work)

```
git clone <this repository's URL> agentic-project-os
cd agentic-project-os
.\scripts\install-user-level.ps1 -Apply        # or: sh scripts/install-user-level.sh --apply
```

Then follow "Start a project" above. To update later: `git pull`, then re-run the installer with `-Force` (`--force`). The toolkit holds no project data. Before using it on a work project, check that your employer allows Claude Code on that code: your project's files are sent to the model either way.

## External add-ons (not installed by this toolkit)

| Item | Link | Check before installing |
| --- | --- | --- |
| icm-architect (folder layout skill) | https://github.com/RinDig/icm-architect (MIT) | Read `SKILL.md` and any scripts; pin a commit, not `main`. Plan departures: no per-folder markdown, many agents. Test on a throwaway folder first. Our templates already cover the layout, so it is optional. |
| Codex plugin for Claude Code (`/codex:review`) | https://github.com/openai/codex-plugin-cc (Apache-2.0) | Install steps and exact command names in its README; what it sends to OpenAI; that Codex is installed and logged in; pin a release. Treat its findings as claims to check. Not verified by us. |
| grill-me (Matt Pocock) | https://github.com/mattpocock/skills (MIT) | Not needed: `plan-grill` is our own version of the idea and also fixes the plan. |
| Spec Kit, Superpowers | https://github.com/github/spec-kit, Superpowers plugin | Not needed: `project-plan` borrows Spec Kit's plan and consistency-check structure. Both run their own build pipelines, which would compete with the Manager. |
| eval-agents (agent audit checks) | https://github.com/FlorianBruniaux/claude-code-ultimate-guide | Read it before copying any check into `agent-lint`. License CC-BY-SA-4.0 applies to copied text. |

## Verified on this machine (Claude Code 2.1.84 to 2.1.353)

- `claude --agent <name>` runs the main session as that agent.
- 2.1.84: one subagent layer, no nesting. 2.1.330: three layers, matching the docs' default cap. This design uses two.
- 2.1.351: the Manager starts workers itself in the foreground, and the gate hook holds a nested `developer` while red.
- `Agent(manager)` on the Orchestrator also limits what the Manager can start, so it must be plain `Agent`; `agent-lint` rejects the list. "Starts only" is therefore a written rule, not a lock.
- Hook data links each started agent to the agent that started it (`PreToolUse` on `Agent` carries the caller's `agent_id`), so the flow view draws the real tree at any depth.
- Planning: `project-plan` and `plan-grill` ran live on 2.1.351; the first grilling question found a real mismatch and fixed both files. The Manager's `setup` phase wrote STANDARDS.md, TASKS.md and three linted roles.
- Subagents have no `AskUserQuestion`. Unknown frontmatter such as `spec-version` is ignored without error.
- Not verified: `skills:` preload when an agent runs as the main session (docs describe subagents only; the Orchestrator also has the `Skill` tool as fallback); the Codex plugin; the VS Code panel itself (only its bundled CLI was run).
