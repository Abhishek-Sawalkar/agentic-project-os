# AGENTS.md

Entry point for every agent (Claude Code, Codex). Keep it short. `CLAUDE.md` contains one line: `@AGENTS.md`.

## Project
<one line: what this is> . Requirements: `.ai/PROJECT.md`. Plan: `.ai/PLAN.md`. Tasks: `.ai/TASKS.md`.

## Commands
- Build:
- Test:
- Lint:

## Hard rules
- Read `.ai/STANDARDS.md` before editing. Find code via `.ai/GLOSSARY.md`.
- Do not mark a task done until the full test suite is green.
- Never edit: <protected paths>.
- Unclear requirement: stop and ask; do not guess.

## Where state lives
`.ai/PROGRESS.md` (status), `.ai/runs/` (per task). Agents: `.claude/agents/`.
