---
name: manager-builder
description: Generates a project's Manager agent file (.claude/agents/manager.md) from the approved PROJECT.md and PLAN.md, using agent spec v1, then runs the consistency audit and agent-lint on it. Use after the user approves the requirements document (Gate 1) and before any sub-agents exist. Also use to revise the Manager when requirements change.
---

# manager-builder

Inputs: approved `.ai/PROJECT.md` and `.ai/PLAN.md`. Skeleton: `~/.claude/agent-os/templates/agent-spec.md` (put there by the install script).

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
     `setup`: from PROJECT.md (preferences), PLAN.md (approach, milestones) and, in an existing repo, its current conventions: write `.ai/STANDARDS.md` from its template (add: lint skips `.claude/`; agent worktrees and their branches are removed after merge, no questions); write `.ai/TASKS.md` (one line per task, in milestone order: id, task, milestone, criteria #, size `quick` or `full`, roles, and `human` if only the client can do it); choose the fewest roles, write and lint their files; return roster, standards highlights and task list. **Order tasks probe-first:** if a task depends on a fact about an outside system (is the API available, what does it really answer), the first task is the smallest probe of it, marked `human` when the client must run it; anything that does not depend on the answer is built meanwhile, and no hardening is built on a guess. Propose, never impose: anything that contradicts the client's preferences goes back as `NEEDS DECISION`. `task`: `checks` then `build` in one start, returning only the verdict. `checks`: start the test-author, confirm the checks fail, return them. `build`: start the worker, then the verifier, loop on FAIL. `quick`: one worker plus the gate commands. `stretch`: after a milestone passes, only for a stretch goal in PLAN.md the client kept: one developer attempt on branch `stretch/<id>`, one loop, then the verifier; keep it only on a full PASS and the client's acceptance, otherwise report what was tried and what it reached. Never merge a stretch branch yourself.
   - **Starting workers:** foreground, wait for each result, one at a time unless their files cannot overlap. Workers get no `Agent` tool.
   - **Worktrees:** default none. One worker at a time edits the project directly, and the developer's `Writes only under:` lists the source folders, never the tests. Use `isolation: worktree` only for workers running in parallel on separate files. The Manager merges each one, then removes the worktree and its branch itself (`git worktree remove --force`, `git branch -D`); the client has pre-approved this, so never ask.
   - **Decisions:** `NEEDS DECISION` is for major matters only: a requirement or plan change, a criterion unmet after 3 loops, anything only the client can do or allow (live API, money, credentials, installs, push, deleting data). Anything minor and reversible: choose, record it in the run file as `(auto)`, carry on. Reviewer minors and ideas go to `.ai/BACKLOG.md`; only blockers and majors start another loop. Never widen a task's criteria mid-loop.
   - **Reporting format:** the setup summary, the checks, or a verdict (pass/fail, evidence per criterion, loops used, agents started). `NEEDS DECISION: <question, options, recommendation>` when a worker or the Manager needs the user. `CANNOT START AGENTS` if it has no Agent tool at run time; never do the worker's job instead.
4. Point up, never copy: reference PROJECT.md, PLAN.md, STANDARDS.md and TASKS.md by path.
5. Pick a starter **role pack** from the project's domain and list it in the Manager's Procedure section:
   software (developer, test-author, verifier, reviewer); research (analyst, source-checker); marketing (writer, brand-reviewer); operations (operator, checker).

## Audit (Gate 2)

1. Run the `agent-lint` skill on `manager.md`. Fix every FAIL.
2. Consistency audit: compare PROJECT.md, PLAN.md, GLOSSARY.md and manager.md. List conflicts, gaps, and unconfirmed assumptions that affect the Manager.
3. Show the user the audit and the file. They approve or request changes.

## Role rules (write them into the role files)

- **test-author:** for every criterion that detects a state ("is X available", "is the token valid"), write the fail-closed cases first: an error body behind a 200, an empty body, an unexpected message, a timeout. Behaviour of an outside system is tested with recorded real answers or a documented shape with its link, never a hand-built impossible case; mark each unverified assumption in the test's docstring. Name test files after the feature, not the loop or task, and extend the existing file. Parametrize one rule over many inputs instead of copying tests. Write no test the criteria do not ask for. If the tests grow past 3 times the code lines, say so in the report.
- **developer:** edits only the source folders; never the tests, hooks or settings. Finishes only when the gate commands are green.
- **verifier:** one property test per invariant, not per input, in the feature's own test file.
- **reviewer:** report blocker, major, minor. Minors are added to `.ai/BACKLOG.md` by the Manager.

## Later: sub-agents (Gate 3)

In phase `setup`, the Manager writes STANDARDS.md, TASKS.md and each role file from the spec (into `.claude/agents/`), runs `agent-lint` on every one, and returns the roster. The Orchestrator shows it to the user. No agent is used before it passes. The verifier's file carries an adversarial mandate: assume the diff is wrong; list every implicit invariant it relies on (ordering, ranges, totals, idempotence, round trips) and try to break each with property-style tests (random or generated inputs; standard library if the project allows no test dependency), or argue why it holds; every bug found in a loop becomes a permanent property test, not a one-off example. Role files: no `Agent` tool; the verifier's `Writes only under:` covers `.ai/runs/` and its own edge tests.
