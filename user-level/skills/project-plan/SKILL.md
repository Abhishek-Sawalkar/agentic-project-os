---
name: project-plan
description: Writes the project's build plan, .ai/PLAN.md, from the requirements in .ai/PROJECT.md, in plain words: features, how someone uses it, milestones, approach, risks, and a check that every requirement is covered. Use right after the discovery interview and before plan-grill, or when requirements change enough that the plan no longer fits.
---

# project-plan

Template: `~/.claude/agent-os/templates/PLAN.md`. Input: `.ai/PROJECT.md` (draft or approved). Runs in the main session; the client sees the result only through `plan-grill`.

## Steps

1. Read `.ai/PROJECT.md`. Existing project: also read the README and the code layout, so the plan builds on what exists.
2. Copy the template to `.ai/PLAN.md` (keep an existing one and revise it instead).
3. Fill it:
   - **Features:** each one tied to at least one criterion number. A feature that serves no criterion is out, or the criteria are missing something: flag it.
   - **Flows:** from the user's side, including what happens when something goes wrong. Flows are where misunderstandings show up, so make them concrete.
   - **Milestones:** ordered, each usable on its own. The first one is the smallest thing worth showing.
   - **Approach:** main parts and how they connect. No file lists, no code, no task breakdown: that is the Manager's job.
   - **Risks and unknowns:** what could go wrong or is not known yet, and the response. An unknown that changes the build is a question for `plan-grill`, not an assumption.
4. **Consistency check** (from Spec Kit's analyze step): every criterion covered by a feature; nothing out of scope; list the unconfirmed assumptions the plan depends on. Fix what you can; list the rest.
5. Plain words throughout, as if the client will read it aloud. No jargon the client did not use.
6. Set Status to `draft` and hand over to skill `plan-grill`. Do not ask for approval yet: approval comes after grilling (Gate 1).
