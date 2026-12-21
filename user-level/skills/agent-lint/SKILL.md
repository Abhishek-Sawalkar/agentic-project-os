---
name: agent-lint
description: Checks Claude Code agent files (.claude/agents/*.md or ~/.claude/agents/*.md) against agent spec v1, which requires specific frontmatter fields, ten fixed body sections in order, a unique name, a distinct description and least-privilege tools. Use whenever an agent file is created or changed, and before activating any agent. Returns PASS or FAIL per file with the reasons.
---

# agent-lint

An agent is not active until this passes. The spec is `~/.claude/agent-os/templates/agent-spec.md`.

## Steps

1. Run the mechanical checks. Pass the changed files, and `--peers` for the other agent folders so name and description clashes are caught:
   ```
   python "${CLAUDE_SKILL_DIR}/scripts/lint.py" .claude/agents/new-agent.md --peers .claude/agents ~/.claude/agents
   ```
   It checks: frontmatter present and parseable; fields `name, description, tools, model, maxTurns, spec-version`; name format and uniqueness; description under 1,024 chars and not near-identical to another agent's; no wildcard tools; `AskUserQuestion` only on `orchestrator`; `Agent` only on `orchestrator` and `manager`, and the Manager names its workers in a `Starts only:` line; edit-capable agents have `isolation: worktree` or a `Writes only under:` line; the ten sections numbered 1-10 in order; file length.
2. Do the two checks a script cannot:
   - **Hierarchy:** read the agent's "Read first" files and the agent above it (worker below Manager, Manager below `.ai/PROJECT.md`). Report any instruction that contradicts a higher file or copies it instead of pointing to it.
   - **Tool fit:** each tool must be needed by the Procedure and Outputs. Flag tools never used, and work the agent cannot do with its tools.
3. Report per file: `PASS`, or `FAIL` with numbered fixes. WARN items do not block. Fix FAILs in the agent file, then re-run until clean.

## Rules

- Do not change what an agent is for while fixing lint. If a fix needs a decision, escalate to whoever owns the agent.
- Never mark PASS from reading alone. The script's exit code decides the mechanical part.
