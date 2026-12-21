---
name: discovery-interview
description: Runs a structured requirements interview with the user and ends in a PROJECT.md with an assumptions ledger, handed to project-plan and plan-grill before approval. Use at the start of any new project, when taking over an existing one, or when a task request is too vague to write executable acceptance checks. Must run in the main session, because subagents cannot ask the user questions.
---

# discovery-interview

Template for the output: `~/.claude/agent-os/templates/PROJECT.md` (copy it into `.ai/PROJECT.md`).

## Before asking anything

Existing project: read the repo, README, config and recent git history first. Draft what you can, and ask only to confirm. New project: skip this.

## Interview rules

- Ask 2-4 questions at a time, never a wall.
- Ask only **behavior-changing** questions. If both likely answers lead to the same build, pick a default and record it as an assumption.
- Offer a recommended default with each question so the user can answer "yes".
- After each topic, restate what you understood in 2-3 lines and let the user correct it.
- Keep the **assumptions ledger** in PROJECT.md: every guess, marked `confirmed` or `unconfirmed`, with the topic it came from.
- Use AskUserQuestion for choices; plain text for open answers.

## Topics, in order

1. You and how you like to work (role, expertise, review habits)
2. Goal and users
3. Inputs and outputs
4. Scope in and out
5. Stack and tools
6. Coding and testing preferences (house rules, existing conventions; the Manager writes STANDARDS.md from them)
7. **Satisfaction criteria** (what makes you say "good")
8. Constraints (time, budget, compliance, data)
9. Autonomy (what agents may do alone: commit, install, delete, spend)

## Exit test

Discovery is finished only when you can write an **executable acceptance check** for each satisfaction criterion from the answers. For each criterion, write the check's form (test, command, query, or source-link check). If you cannot, name the missing answer and ask for it. Where a domain has no executable signal, record "human review" as the check and say so.

## Finish

1. Write `.ai/PROJECT.md` from the template, including the ledger and one acceptance-check line per criterion.
2. Use skill `project-plan`, then skill `plan-grill`. Do not ask for approval before grilling: the client may never read the files.
3. **Gate 1:** the client approves PROJECT.md and PLAN.md together, after grilling. Do not build the Manager before that.
