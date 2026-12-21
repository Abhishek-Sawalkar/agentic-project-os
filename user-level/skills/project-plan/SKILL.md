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
   - **Risks and unknowns:** what could go wrong or is not known yet, and the response. An unknown that changes the build is a question for `plan-grill`, not an assumption. For every outside system the build depends on (an API, a data feed, a service), name what we do not know about it (is it available on this account, what does it really answer) and make the first milestone's first task a small probe of exactly that, run by the client if only they can. Nothing is hardened before the probe answers.
4. **Stretch goals:** pick 0-3 deliberately unreasonable targets, only where they fit, and never as criteria:
   - speed matters (hot paths, trading, data jobs): "make it 100x faster";
   - an existing codebase that grew: "delete half the code without breaking anything";
   - an existing repo with bug-fix history: "turn every bug we ever fixed into a property test";
   - correctness is money or safety: "find every implicit invariant; prove it or find a counterexample".
   None for a small or throwaway project. Never put one in PROJECT.md or in a task's acceptance criteria.
5. **Consistency check** (from Spec Kit's analyze step): every criterion covered by a feature; nothing out of scope; list the unconfirmed assumptions the plan depends on. Fix what you can; list the rest.
6. Plain words throughout, as if the client will read it aloud. No jargon the client did not use.
7. Set Status to `draft` and hand over to skill `plan-grill`. Do not ask for approval yet: approval comes after grilling (Gate 1).
