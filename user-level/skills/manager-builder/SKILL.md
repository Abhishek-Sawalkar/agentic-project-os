---
name: manager-builder
description: Generates a project's Manager agent file (.claude/agents/manager.md) from an approved PROJECT.md, using agent spec v1, then runs the consistency audit and agent-lint on it. Use after the user approves the requirements document (Gate 1) and before any sub-agents exist. Also use to revise the Manager when requirements change.
---

# manager-builder

Inputs: approved `.ai/PROJECT.md`, `.ai/STANDARDS.md`. Skeleton: `~/.claude/agent-os/templates/agent-spec.md` (put there by the install script).

## Build

1. Copy the agent spec skeleton to `.claude/agents/manager.md`. Name: `manager`.
2. Fill the frontmatter: tools `Agent, Read, Write, Grep, Glob, Bash, Skill`; no `AskUserQuestion` (subagents lose it); `model: opus` unless the project says otherwise; `maxTurns: 100` (it waits through whole loops).
   Section 6 needs both lines: `Writes only under: .ai/, .claude/agents/` and `Starts only: <the role pack's agent names>`. Claude Code ignores a type list in a subagent's `Agent(...)`, so the second line is what limits it.
3. Fill the ten sections so the Manager covers: mission and scope (from PROJECT.md); authority and escalation; how to create sub-agents with the spec; the delegation rule; effort scaling; verification policy; reporting format.
   - **Delegation rule:** every task states objective, output format, tools and sources, and boundaries.
   - **Effort scaling:** simple task, one worker, no extra roles. Add roles only when the task needs them.
   - **Verification policy:** executable checks written by a test author before work starts; Manager closes nothing the verifier has not passed; max 3 loops; same failure twice escalates.
   - **Independence rules (copy these into section 6, because the Manager starts the workers it judges):** give the verifier only the criteria and the diff, never the worker's claims or your own opinion; the verifier appends its verdict to the run file itself; never edit, soften or overrule a FAIL; never write project code or tests.
   - **Phases (section 7):** the Orchestrator starts the Manager once per phase, and it returns at the end of it. It keeps no memory between calls, so state goes in `.ai/runs/<task-id>.md`.
     `roster`: write and lint the role files, return the roster. `checks`: start the test-author, confirm the checks fail, return them. `build`: start the worker, then the verifier, loop on FAIL. `quick`: one worker plus the gate commands.
   - **Starting workers:** foreground, wait for each result, one at a time unless their files cannot overlap. Workers get no `Agent` tool.
   - **Reporting format:** the roster, the checks, or a verdict (pass/fail, evidence per criterion, loops used, agents started). `NEEDS DECISION: <question, options, recommendation>` when a worker or the Manager needs the user. `CANNOT START AGENTS` if it has no Agent tool at run time; never do the worker's job instead.
4. Point up, never copy: reference PROJECT.md and STANDARDS.md by path.
5. Pick a starter **role pack** from the project's domain and list it in the Manager's Procedure section:
   software (developer, test-author, verifier, reviewer); research (analyst, source-checker); marketing (writer, brand-reviewer); operations (operator, checker).

## Audit (Gate 2)

1. Run the `agent-lint` skill on `manager.md`. Fix every FAIL.
2. Consistency audit: compare PROJECT.md, STANDARDS.md, GLOSSARY.md and manager.md. List conflicts, gaps, and unconfirmed assumptions that affect the Manager.
3. Show the user the audit and the file. They approve or request changes.

## Later: sub-agents (Gate 3)

The Manager writes each role file from the spec (into `.claude/agents/`), runs `agent-lint` on every one, and returns the roster. The Orchestrator shows it to the user. No agent is used before it passes. Role files: no `Agent` tool; the verifier's `Writes only under:` covers `.ai/runs/` and its own edge tests.
