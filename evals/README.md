# Evals

Tests for the toolkit itself. Run them before and after any change to a prompt, skill or template. Target: 20-50 tasks per role pack. **No tasks yet.**

## Layout

```
evals/<pack>/<kind>/<id>.json      pack: software | research | marketing | operations
                                   kind: capability (can it do this at all) | regression (can it still)
evals/<pack>/fixtures/<id>/        starting files for a task (small, committed)
evals/results/<date>-<change>/     one folder per run: transcripts + scores (not committed)
```

## Task format

```json
{
  "id": "sw-cap-007",
  "pack": "software",
  "kind": "capability",
  "prompt": "The exact request given to the Orchestrator.",
  "fixture": "fixtures/sw-cap-007",
  "interview_answers": ["Scripted answers if discovery runs."],
  "checks": [
    {"type": "code",  "run": "pytest -q", "expect": "exit 0"},
    {"type": "code",  "run": "git diff --stat", "expect": "touches only src/"},
    {"type": "model", "rubric": "Each claim in report.md cites a source.", "judge": "other-family"},
    {"type": "human", "question": "Would you accept this diff?"}
  ],
  "trials": 3,
  "max_loops": 3,
  "budget_tokens": 200000,
  "notes": "Why this task exists; what failure it guards."
}
```

## Rules

- Prefer `code` checks. Use `model` checks only where no executable signal exists, and calibrate them against your own judgment on a sample.
- Run several trials per task; report pass rate, not a single run.
- A task has one known good outcome, stated in `checks` before the first run.
- Capability and regression tasks are scored separately. Promote a capability task to regression once it passes reliably.
- Read a sample of transcripts every run; scores alone hide why something failed.
- Record per run: toolkit commit, Claude Code version, model, pass rate per kind, tokens per task.
