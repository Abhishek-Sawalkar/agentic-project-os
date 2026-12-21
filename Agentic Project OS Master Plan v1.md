# Agentic Project OS: Master Plan v1

*Status (2026-12-21): toolkit built, installed at user level and tested on one small task. Mode: nested. Sections 15 and 16 say what is verified and what is still open; `README.md` says how to use it.*

You act as the client. A project-agnostic **Orchestrator** interviews you, builds a project-specific **Manager**, and the Manager builds and runs the **sub-agents**. Every agent follows one written standard, and every result is checked by signals from the real environment, not by an agent’s opinion of its own work.

## 1. What the research changed

| Finding | Consequence for the plan |
| --- | --- |
| Anthropic’s subagent docs say subagents cannot spawn subagents. A GitHub issue reports nesting up to 5 levels in newer versions, and a bug report says some built-in types lack the launch tool. | **Resolved by testing:** 2.1.84 allows one subagent layer; 2.1.330 allows three, and current docs say the same. We use nested mode (section 6). |
| The runtime removes the question tool from subagents, so they cannot ask you anything. | The interview runs in the main session, so the Orchestrator is the main-session agent. |
| ETH Zurich study (2026): LLM-generated context files slightly lowered task success and raised cost by over 20%. Developer-written files helped by about 4% on average. | Context files stay small, hold only facts an agent cannot find in the code, and you approve every one. We measure the glossary instead of assuming it helps. |
| Controlled verification studies: a model approves its own errors more often; where no executable check exists, several AI judges fail together; one study found 71% of failing patches still passed the existing tests. | Verification rests on executable checks written by a different agent before the work starts, plus a second model family. More AI judges alone add nothing. |
| MAST (UC Berkeley): 14 failure modes of multi-agent systems in three groups: system design, inter-agent misalignment, task verification. Many come from design, not from model limits. | Each named failure mode gets a guard (section 8). |
| Developer workflow tools (Spec Kit; Superpowers; Matt Pocock's grill-me): a written plan before code, and an interview that tests the plan against what the person means. | `project-plan` and `plan-grill` borrow both ideas as our own short skills; the tools themselves are not installed, because each brings its own build pipeline. |
| Ambig-SWE and later work: models struggle to tell clear requests from underspecified ones, targeted questions drive the gains, and writing a requirements document before coding beats coding from the raw request. | The interview asks only questions that change behavior, keeps an assumptions ledger, and ends in a requirements document you approve. |
| GitHub Spec Kit: constitution, clarify (up to 5 questions saved into the spec), analyze (consistency check before implementation), checklist, converge. | A consistency audit runs at every gate (section 8). |
| BMAD-METHOD is the closest existing system: PM, architect, developer and QA agents, story files as handoffs, a brownfield flow, a master orchestrator. | We reuse its handoff files and its scale-to-the-task idea. Its roster is fixed; ours is generated per project. |
| Agent Skills is an open standard under the Linux Foundation, integrated by 70+ platforms. AGENTS.md is a shared standard too. | Behavior lives in skills and AGENTS.md, so it works in Claude Code and Codex. |
| Anthropic: multi-agent runs use about 15 times the tokens of chat. Claude Code treats CLAUDE.md as advice, not enforcement. | Effort scaling and a quick path for small tasks. Rules that must hold go into hooks and tests. |

## 2. The model

```
YOU (client)
 └─ Orchestrator   senior manager; main-session agent; runs ANY project
     └─ Manager    project lead; built by the Orchestrator; lives for the project
         └─ Sub-agents   developer, test author, verifier, analyst, and so on; built by the Manager
```

- You talk to the Orchestrator by default and can ask any layer about its work.
- Context is a hierarchy: **requirements document** (your intent) → **Manager file** (how to run this project) → **sub-agent files** (how each role works). Each level adds detail, never contradicts the level above, and points up instead of copying.
- The Orchestrator never writes project code. It starts only the Manager, and the Manager starts the workers. The Manager never closes a task the verifier has not passed.

## 3. Lifecycle and gates

1. **Install once.** The Orchestrator and its general skills live at user level, so every project gets them. Then, once per project, `/project-bootstrap` sets the folder up so new conversations there start as the Orchestrator.
2. **Discovery.** Long interview in the main session: requirements in `PROJECT.md`.
3. **Plan and grill.** The Orchestrator writes `PLAN.md` (features, user flows, milestones, approach, risks), then grills you with plain-language scenario questions and fixes the plan wherever your answers show a misunderstanding. **Gate 1:** you approve both files.
4. **Build the Manager.** The Orchestrator writes it from the requirements and the plan. **Gate 2:** a consistency audit passes and you approve it.
5. **Set up the team.** The Manager writes the standards (`STANDARDS.md`), the task list (`TASKS.md`) and the roles this project needs. **Gate 3:** every agent file passes the conformance check and you see the roster, standards and tasks. This is the last routine approval.
6. **Autonomous run.** For every task in order, with no approval: brief with acceptance criteria → failing acceptance checks written and confirmed red → work → verification stack → the Orchestrator's own re-check → clean up worktrees → next task. It stops only for a **major** matter: a change `PLAN.md` does not cover, a criterion still unmet after 3 loops, something only the client can do or allow (live API, money, credentials, installs, push, deleting data), or anything beyond the autonomy level. A blocked task is parked and the independent tasks continue; the questions are asked together when nothing else can move. Minor decisions are taken by the Orchestrator, logged `(auto)` and reported at the end. One final report closes the run. (A real run on 2026-12-21 asked for approval at Gates 4 and 5 for each task: about 7.5 of 11.7 hours were waiting, so these gates were removed.)

**Quick path:** small, low-risk tasks skip planning and extra roles. One worker plus deterministic checks, no multi-agent run.

## 4. One standard for every agent

| Layer | Standard | What goes there |
| --- | --- | --- |
| Project context | AGENTS.md (CLAUDE.md imports it) | Commands, hard rules, pointers to deeper files |
| Reusable procedures | Agent Skills (a folder with SKILL.md) | Interview, manager building, verification routines, role procedures |
| Role identity | Claude Code subagent file with frontmatter | Who the agent is, its tools, which skills it preloads |

**Thin agents, rich skills.** Procedures live in skills, which load only when needed. Anthropic’s skill rules apply: keep them short, write a specific description that says what the skill does and when to use it (third person, up to 1,024 characters), name them in lowercase with hyphens (up to 64 characters), and test them on every model you use.

### The agent spec (identical for Orchestrator, Manager and sub-agents)

Frontmatter:

- `name`: lowercase with hyphens, unique across the whole agents tree (duplicate names load only one file, chosen by read order).
- `description`: what the agent does and when to delegate to it. This is the routing key, so overlap between agents is a defect.
- `tools`: least-privilege allow-list. Only the Orchestrator may talk to you.
- `model`, `maxTurns`, `skills` (preloaded), and either `isolation: worktree` or a `Writes only under:` line for any agent that edits files.
- Only the Orchestrator and the Manager may hold the `Agent` tool. The Manager names its workers in a `Starts only:` line.
- `spec-version`: which version of our template it follows.

Body, in this fixed order:

1. **Role** and mindset
2. **Mission** (one sentence)
3. **Read first** (which files, in order)
4. **Inputs** it expects
5. **Outputs** and their exact format
6. **Authority and boundaries**
7. **Procedure** (points to skills)
8. **Done when**
9. **Escalate when**
10. **Log** (what it writes to the run file)

### Conformance check

An `agent-lint` skill checks every new or changed agent file: loadable frontmatter, unique name, no description overlap, tool scope, all ten sections present, no contradiction with the file above it in the hierarchy. A community audit skill (`eval-agents`) already covers loadability, description overlap, model tier and tool scope, so we start from it. No agent is activated until it passes.

## 5. Discovery interview

The Orchestrator behaves like a senior manager taking a brief.

- Questions come in groups of 2 to 4, never a wall.
- Only **behavior-changing** questions: if both plausible answers would produce the same result, it picks a default and records it.
- It reads the repo, README and config first and asks you only to confirm what it found.
- It offers a recommended default so you can answer yes.
- It keeps an **assumptions ledger**: every guess it made, marked confirmed or unconfirmed. You review the ledger at Gate 1.
- It restates what it understood after each topic.

Topics: you and how you like to work; goal and users; inputs and outputs; scope in and out; stack and tools; coding and testing standards; **satisfaction criteria**; constraints; autonomy (what agents may do alone).

**Exit test:** the Orchestrator must be able to write executable acceptance checks from your answers. If it cannot, discovery is not finished. The result is one requirements document (`PROJECT.md`) that you approve.

## 6. Manager and sub-agents

The Manager file has these parts: mission and scope; authority and escalation; how to create sub-agents (the agent spec above); delegation rules; effort scaling; verification policy; reporting format.

- **Delegation rule.** Every task handed down states an objective, an output format, which tools and sources to use, and clear boundaries. Anthropic found vague instructions made subagents duplicate work or misread the task.
- **Effort scaling.** Simple task, one worker. Complex task, several. The Manager does not staff a task beyond what it needs.
- **Role packs.** The Orchestrator picks starter roles from the project’s domain: software (developer, test author, verifier, reviewer), research (analyst, source checker), marketing (writer, brand reviewer), operations. The same hierarchy works for any department.

### Invocation mode: nested (decided 2026-12-21)

| Mode | How it works | Status |
| --- | --- | --- |
| A. Nested | Orchestrator starts the Manager, the Manager starts the workers. | **In use.** Tested on 2.1.351. Needs 2.1.219 or later. |
| B. Hub-and-spoke | The Manager returns a plan and a verdict. The Orchestrator starts the workers and the verifier. | Built first, then replaced. The only option on versions before 2.1.219. |
| C. Agent teams | Teammates share a task list and message each other. | Experimental, off by default. Later option. |

How nested mode works:

- **One call per phase.** The Orchestrator calls the Manager for `roster`, `checks`, `build` or `quick`. The Manager cannot ask you anything, so it returns at each gate, or with `NEEDS DECISION`, and the Orchestrator asks you. State between calls lives in the run file.
- **Independence.** The Manager starts the workers it judges, so it may not edit, soften or overrule a FAIL. The verifier gets only the criteria and the diff, and writes its own verdict in the run file. The Orchestrator re-runs the gates and reads that verdict before it reports a pass.
- **Written rule, not a lock.** Limiting the Orchestrator's tools to `Agent(manager)` also stops the Manager from starting workers (found in testing), so "start only the Manager" is an instruction.

## 7. Verification stack

**Principle:** the signal comes from the environment (tests, builds, data, sources), not from an AI’s opinion. Layers, in order:

1. **Acceptance checks first.** A test-author agent, different from the worker, turns the acceptance criteria into executable checks before any work starts. They are written and confirmed failing without a pause, and the verifier and reviewer check their quality.
2. **Deterministic gates.** Build, lint, type check, the full test suite. A hook stops the developer from finishing while any of these is red.
3. **Independent verifier.** Fresh context. It receives the criteria and the diff, not the worker’s claims. It writes extra edge and differential tests, checks each criterion with evidence, and returns a structured verdict: pass or fail, evidence per criterion, specific issues.
4. **Second model family.** Because you have both Claude Code and Codex, a different model reviews risky changes. An official-style Codex plugin for Claude Code exposes `/codex:review` and `/codex:adversarial-review`; we verify the exact install before relying on it (not wired yet). Treat its findings as claims to check, not orders.
5. **Consistency and assumptions audit.** A Spec Kit style analysis compares requirements, standards, brief, plan, glossary and agent files for conflicts, gaps and unconfirmed assumptions. It runs at Gates 1 to 4 and after each task.
6. **Human gate.** You approve briefs and accept results. Where a domain has no executable signal, this gate is the check, because extra AI judges would fail together.

### What counts as an executable signal outside code

| Domain | Signal |
| --- | --- |
| Software | Tests, build, lint, type check, runtime checks |
| Research | Every claim linked to a source that a script or person can open and check |
| Data and analytics | Reproducible query, numbers reconciled against a second source |
| Marketing and content | Brand checklist, claim-to-source check, human review |

### Stretch goals (deliberately ambitious, used sparingly)

- **Always, in the verifier:** assume the diff is wrong, find every implicit invariant and prove it or find a counterexample, and turn every bug found into a permanent property test.
- **Opt-in, in the plan:** up to three unreasonable targets where they fit ("100x faster", "half the code", "every past bug as a property test"). Tried once after their milestone on a separate branch, kept only on a full pass and the client's acceptance. Never criteria, never in the interview, gates or reports.

### Loop control

- Maximum 3 loops per task, then it is a major matter and goes to you (the task is parked, independent work continues).
- Reviewer minors go to `.ai/BACKLOG.md` and never start a loop or widen a task.
- One worker edits at a time, with checkpoint commits. A git worktree only for workers running in parallel; it is merged and removed afterwards without asking. (The first real run left 5 worktrees, a cleanup approval and a blocked developer.)
- Test rules: fail-closed cases first for any check that detects a state; outside-system behaviour from recorded real answers; tests named per feature; probe-first task order when an outside fact is unknown.
- Calibrate any AI judge against your own judgment, and read sample transcripts regularly.

## 8. Failure guards and enforcement

Guards mapped to named failure modes from the MAST study:

| Failure mode | Guard |
| --- | --- |
| Fail to ask for clarification | Interview rules; workers must stop and ask the Manager when a requirement is unclear |
| Task derailment | Every task carries objective and boundaries; verifier checks scope against the brief |
| Loss of conversation history | State lives in `PROGRESS.md` and the run file, never only in chat |
| Conversation reset | Agents re-read their read-first list at the start of every run |
| Ignored input from another agent | Verifier issues return to the worker as numbered items it must answer one by one |
| Premature termination | Done only when the verification stack passes, never on a worker’s say-so |
| No or incomplete verification | Acceptance checks exist before work starts; hook stops the developer while they are red |
| Incorrect verification | Independent verifier, second model family, human calibration |

**Enforcement.** Context files are advice. Anything that must always happen goes into a hook or a test: a subagent-stop hook that runs the gates when the developer tries to finish, and a pre-edit hook that blocks protected paths for edits and shell commands. The gates are not on the main `Stop` hook, because that would block the Orchestrator while checks are red. The gate hook uses the project's `.venv` Python once it exists, tells RED (code fails) from CANNOT RUN (tool missing, never blocks the developer), and has a `--check` dry run. The pre-edit hook matches whole path components, so a commit message that mentions `.env` is no longer blocked. A hook that validates the log format is not built. Project-level agents can carry hooks; agents shipped through a plugin cannot, so these agents stay project-level.

## 9. Folder structure and the glossary

The layout follows ICM architect, with two departures: no per-folder or per-file markdown inside the code, and multiple agents instead of one. The skill itself is not installed: `project-bootstrap` creates the files from our templates.

```
project/
├─ AGENTS.md            short entry point; CLAUDE.md imports it
├─ .ai/
│  ├─ PROJECT.md        requirements, you, goals, satisfaction criteria, assumptions ledger
│  ├─ PLAN.md           features, flows, milestones, approach, risks, grill log
│  ├─ TASKS.md          the Manager's task list, in milestone order
│  ├─ STANDARDS.md      coding, testing, git, security rules
│  ├─ GLOSSARY.md       the ONE map of where code lives
│  ├─ PROGRESS.md       done, in progress, remaining, decisions, lessons
│  ├─ runs/             one file per task: brief, checks, plan, worker logs, verdicts
│  └─ flow/             live agent-flow page (not committed)
└─ .claude/
   ├─ agents/           manager.md, then the sub-agents the Manager creates
   ├─ hooks/            gate and protected-path scripts (optional)
   └─ settings.json     default agent, waiting for subagents, hooks
```

**Glossary rules:** one file, grouped by feature, one line per entry (feature → entry point, key files, tests, where errors surface), plus a symptom index for debugging. Shorten entries instead of splitting the file. The verifier flags drift.

**Caution from the research:** one summary of the ETH study says context files did not noticeably help agents reach the right files faster. Everything in `.ai/` therefore earns its place: keep only what an agent cannot discover quickly from the code (non-obvious entry points, symptom index, hard rules), keep each file well under 200 lines (Anthropic’s guidance for CLAUDE.md), and test the glossary by running the same tasks with and without it.

## 10. Talking to any layer, and watching it

A live page, `.ai/flow/index.html`, shows the agent tree as it runs: who started whom, who is working now, how many agents have run. Hooks record each start and finish; nothing else is shown.

By default you talk to the Orchestrator. To inspect another layer, ask it by name. Every agent writes its decisions and checks to the run file, so answers come from that record without interrupting a running task.

## 11. New and existing projects

- **New:** run `/project-bootstrap`, then open a new conversation. Discovery, Manager and files come from nothing.
- **Existing:** the Orchestrator reads the repo, README, config and git history, drafts the requirements document, standards and glossary from what exists, and interviews you only to confirm gaps. Bootstrap keeps every file that exists; any change to your code layout is proposed and never applied without your approval.

## 12. What we take from existing systems

| System | Take | Skip |
| --- | --- | --- |
| [BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD) | Handoff files between roles, scale-adaptive depth, brownfield flow, party-mode discussion | Fixed roster, heavy planning for small tasks |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Constitution, clarify, analyze, checklist, converge | Its full command pipeline for every task |
| [icm-architect](https://github.com/RinDig/icm-architect) | Folder layout, new and existing modes | Per-folder context files, one-agent philosophy |
| [claude-loop](https://github.com/aronprins/claude-loop) | Orchestrator that verifies and stops on blockers | PRD-only input |
| [Ruflo](https://github.com/ruvnet/ruflo) | Ideas on shared memory and hooks | Its runtime; we stay on native Claude Code features |
| [oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode) | Cross-provider routing idea | Its runtime |
| Codex plugin for Claude Code | Second-model review | Delegating whole builds to a second model |
| [awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) | Role templates | Copying roles unchanged |
| [eval-agents skill](https://github.com/FlorianBruniaux/claude-code-ultimate-guide) | Agent file audit checks | Nothing |

## 13. Testing the system itself

Anthropic’s eval guidance: combine code-based, model-based and human graders, prefer code-based where possible, run several trials per task, and read transcripts. For our system:

- Build 20 to 50 representative tasks per role pack, each with a known good outcome.
- Run them before and after any change to a prompt, skill or template, so a tweak that breaks something shows up.
- Keep capability tasks (can it do this at all) apart from regression tasks (can it still do this).
- Layer the checks so no single method has to catch everything.

## 14. Assumptions to retire

| Assumption | Finding | Fix |
| --- | --- | --- |
| A glossary file speeds up navigation | Evidence is thin and mixed | Test with and without; keep it minimal |
| A verifier agent is enough | Same-model verifiers share blind spots | Executable checks first, second model family, human gate |
| The Manager can be a subagent that asks you questions | Subagents cannot ask the user | Interview in the Orchestrator’s main session |
| Nesting is impossible | False on 2.1.219 and later: three layers by default | Nested mode is in use |
| More agents mean better results | Cost is about 15 times chat; gains concentrate in breadth-heavy work | Quick path and effort scaling |
| Written rules will be followed | Context files are advisory | Hooks and tests for anything mandatory |
| One rubric fits every domain | No executable signal outside code unless designed | Per-domain signal table and human gate |

## 15. Verification status

1. **Done.** Nesting: one layer on 2.1.84, three on 2.1.330. This design uses two.
2. **Done.** Agents go in `~/.claude/agents`, skills in `~/.claude/skills`.
3. **Open.** Codex plugin: the repository exists (`openai/codex-plugin-cc`), but install and behavior are untested.
4. **Checked in the docs only.** Codex reads `AGENTS.md` and `~/.agents/skills`, not `.claude/skills`. Agent files are Claude-specific.
5. Third-party skills carry security risk: review and pin versions before installing any. One vendor blog also reports that since April 2026 Pro and Max subscriptions cannot be used with most third-party agent frameworks; unverified, and another reason to stay on native features.
6. **Partly done.** One small task, from building the Manager to the final report: about $3.30 at API prices. A larger project is not measured.
7. **Open.** The VS Code panel itself (only its bundled Claude Code was run), large tasks, and workers running in parallel.

## 16. Build phases

| # | Phase | Status |
| --- | --- | --- |
| 1 | Agent spec template and the `agent-lint` skill | Done |
| 2 | Install ICM architect and test it on a throwaway folder | Not done; optional, our templates cover the layout |
| 3 | Orchestrator and the discovery skill with the assumptions ledger | Done |
| 4 | Manager-building skill | Done; it generates the Manager from the agent spec |
| 5 | Test-author, verifier and developer roles; hooks | Done; the Manager writes the roles per project |
| 6 | Codex second-model review | Not done |
| 7 | Evaluation task set | Format only, no tasks |
| 8 | Test on one new and one existing project; refine | Partly: one small new project. The verifier caught a real bug that all 7 approved checks missed, and the second loop fixed it. No existing project yet. **Real project, 2026-12-21 (Nifty paper trading, new project):** nested mode, gates, verifier and reviewer all worked on a real build, and found two false-OK bugs a green suite missed. It was slow: 2 of 15 tasks in 11.7 hours, 94 minutes of it agent work and the rest waiting (restarts, a gate hook running the wrong Python, a protected settings file only the user could edit, approvals at every task, a worktree cleanup approval). Changes made from it: autonomous run after Gate 3, venv-aware gate hook, path-aware protect hook, no default worktrees, backlog for minors, probe-first task order, fail-closed test rules, version stamp and `--upgrade`. Not yet re-run on a real project. |

## 17. Decisions for you

- Which role packs you want first (software, research, marketing, operations)
- Autonomy level: may agents commit, or only propose diffs
- Whether to require the second-model review on every task or only risky ones
- Which project to test on first

## 18. Sources

- [Claude Code subagents docs](https://code.claude.com/docs/en/sub-agents)
- [GitHub issue: subagent nesting up to 5 levels](https://github.com/anthropics/claude-code/issues/67240)
- [GitHub issue: general-purpose subagents lack the launch tool](https://github.com/anthropics/claude-code/issues/80036)
- [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams)
- [Agent Skills moves to the Agentic AI Foundation](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation)
- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Anthropic: multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Anthropic: demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [Why Do Multi-Agent LLM Systems Fail? (MAST)](https://arxiv.org/abs/2503.13657)
- [Evaluating AGENTS.md (ETH Zurich)](https://arxiv.org/abs/2602.11988)
- [What brings a verifier to reliability](https://neurips.cc/virtual/2026/173082)
- [Ambig-SWE: interactive agents and underspecification](https://arxiv.org/abs/2502.13069)
- [Spec Kit agentic SDD reference](https://github.github.com/spec-kit/reference/agentic-sdd.html)
- [BMAD-METHOD docs](https://www.mintlify.com/bmad-code-org/BMAD-METHOD/reference/agents/overview)
- [Codex lanes in Code-Ultra (lists the Codex plugin commands)](https://github.com/InverseAltruism/Code-Ultra)
- [ICM architect](https://github.com/RinDig/icm-architect)
