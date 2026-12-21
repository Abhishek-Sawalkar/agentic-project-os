---
name: plan-grill
description: Checks that the plan matches what the client means by asking them plain-language scenario questions about .ai/PLAN.md one at a time, fixing the plan (and PROJECT.md if a requirement changes) wherever an answer reveals a misunderstanding, and logging each change. Use after project-plan and before Gate 1, and whenever the client says the plan may be off. Must run in the main session, because subagents cannot ask the user questions.
---

# plan-grill

The client approves a plan they may never read. This skill makes that approval real: it tests their understanding instead of asking "do you approve?". Idea from Matt Pocock's `grill-me` (MIT); this version also fixes the plan.

## Prepare

Read `.ai/PROJECT.md` and `.ai/PLAN.md`. List what to check, most costly misunderstanding first: each flow, each milestone, each risk response, each unconfirmed assumption, every boundary between in and out of scope.

## Ask

- **One question at a time.** Use AskUserQuestion with 2-4 concrete options and a recommended one; plain text if it is unavailable.
- **Scenarios, not sections.** "You upload a file with a missing date. The plan skips that row and warns you. Is that right?" Never "Do you approve section 3?". No file names, no jargon the client did not use.
- **Follow the branches.** When an answer opens a new question, ask it next.
- For each check that reports a state ("is it available", "did it work"), ask what a wrong answer that looks like success would be, for example "the service replies OK but the message inside is an error: should that count as available?". These become fail-closed tests.
- Ask whether the client can run the first probe of an outside system themselves, and when.
- If the plan has stretch goals, ask once whether each is worth a try; drop the ones the client does not want.
- Now and then ask the client to say in their own words what gets built first. A wrong summary is a finding.

## After each answer

- **Matches the plan:** move on.
- **Does not match:** it is a misunderstanding. Fix `.ai/PLAN.md` at once, then tell the client in one line what changed. If the answer changes a requirement or criterion, also fix `.ai/PROJECT.md` and its acceptance check, and say so. Add a row to the Grill log.
- **Client unsure:** record it under Risks and unknowns with your recommended default, and move on.

## Stop when

Every flow, milestone and unconfirmed assumption has been asked about and the last three answers changed nothing; or the client says stop. Usually 8-20 questions.

## Finish

1. Re-run the plan's consistency check after the changes.
2. Give the client a summary of at most 10 plain lines: what gets built, in which order, what is out, and what changed during grilling.
3. Set PLAN.md Status to `grilled`. **Gate 1:** the client approves PROJECT.md and PLAN.md together. Then set both to `approved on <date>`.
