# PLAN: <name>

Status: draft | grilled | approved on <date>. How the project gets built. Requirements live in `PROJECT.md`; this file points there and never contradicts it. Plain words, no code.

## In one paragraph
What will exist when this is finished, and who uses it, in words the client would use.

## What gets built
| # | Feature (plain words) | Serves criterion # | Milestone |
| - | --------------------- | ------------------ | --------- |
| F1 |                      |                    | M1        |

## How someone uses it
2-5 short flows, numbered steps, from the user's side. Include what happens when something goes wrong.

1. Flow name: step, step, step. If <problem>: <what happens>.

## Milestones
Each one works on its own and can be shown to the client.

| # | Milestone | Done when (points to criteria) |
| - | --------- | ------------------------------ |
| M1 |          |                                |

## Approach
High level only: the main parts, how they connect, where data lives, the stack from `PROJECT.md`. The Manager turns this into `STANDARDS.md` and `TASKS.md`.

## Stretch goals (optional, never criteria)
At most 3 deliberately unreasonable targets, only where the project gains from them. Each is tried once, after its milestone, on its own branch, and kept only if every check and the verifier still pass. Failing one is a fine result. Delete this section if none fit.

| # | Stretch goal | Why it is worth trying here | How we would know |
| - | ------------ | --------------------------- | ----------------- |
| S1 |             |                             |                   |

## Risks and unknowns
| Risk or unknown | What we do about it |
| --------------- | ------------------- |
|                 |                     |

## Consistency check
- Every criterion in `PROJECT.md` is served by at least one feature: yes / list the gaps
- Nothing here is out of scope in `PROJECT.md`: yes / list
- Unconfirmed assumptions this plan depends on: list

## Grill log
Questions that found a mismatch, and what changed. Filled by `plan-grill`.

| # | Question (short) | Client's answer | Change made |
| - | ---------------- | --------------- | ----------- |
