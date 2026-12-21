---
name: role-name-here
description: <What this agent does, and when to delegate to it. Third person. Must not overlap another agent.>
tools: Read, Grep, Glob
model: sonnet
maxTurns: 30
skills: skill-one, skill-two
isolation: worktree
spec-version: 1
---

<!-- Agent spec v1. Frontmatter rules and the ten body sections below are checked by agent-lint.
     Keep the file under ~120 lines. Procedures belong in skills, not here. Delete these comments. -->

## 1. Role
Who you are and how you think, in 2-3 sentences.

## 2. Mission
One sentence.

## 3. Read first
1. `AGENTS.md`
2. `.ai/PROJECT.md`
3. (files in order; re-read them at the start of every run)

## 4. Inputs
What you expect to be handed: objective, output format, tools and sources, boundaries.

## 5. Outputs
Exact format of what you return and where you write it.

## 6. Authority and boundaries
May do: ...
Must not do: ...
Writes only under: (required if you have Edit/Write and no `isolation: worktree`)
Starts only: (manager only: the agents it may start; delete this line in every other agent)

## 7. Procedure
Name the skills to follow. No step-by-step procedure here.

## 8. Done when
Observable conditions only (tests pass, file exists, verdict returned). Never "I think it is done".

## 9. Escalate when
Unclear requirement, conflict with a file above you, same failure twice, third loop reached.

## 10. Log
What you append to `.ai/runs/<task-id>.md`, and its format.

<!--
Frontmatter notes
- name: lowercase-hyphens, max 64, unique across user and project agents.
- tools: least privilege. Only `orchestrator` may hold AskUserQuestion (subagents lose it anyway).
  Only `orchestrator` and `manager` may hold Agent. Workers never start agents.
- model, maxTurns required. An agent that edits needs a `Writes only under:` line (the default: one worker at a time, source folders only) or `isolation: worktree` (only for workers that run in parallel).
- spec-version is our field; Claude Code ignores it (verified on 2.1.84 and 2.1.330).
-->
