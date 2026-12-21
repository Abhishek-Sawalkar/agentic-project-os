# STANDARDS

Written by the Manager in phase `setup`, from the client's preferences in `PROJECT.md`, the approach in `PLAN.md` and the repo's existing conventions. Rules for this project. Keep under 200 lines. Keep only what an agent cannot learn quickly from the code. Anything that must always hold goes into a hook or a test, and is listed here only as a pointer.

## Commands
- Build:
- Test (full):
- Lint / type check:

## Coding
- (naming, structure, error handling: only the non-obvious rules)

## Testing
- Acceptance checks are written before the work and by a different agent than the worker.
- A task is done only when the full suite is green.
- Test files are named after the feature, not the task or loop; extend the existing file. Fail-closed cases (error body behind a 200, empty body, unexpected message) come first for any check that detects a state.
- Lint and tests skip `.claude/`; never narrow the lint rules to hide findings.

## Git
- One worker edits the project at a time, with checkpoint commits. A worktree only for workers running in parallel; the Manager merges it, then removes the worktree and its branch without asking (pre-approved by the client). Commit/push rule: see Autonomy in `PROJECT.md`.

## Security
- Never read or write: (secrets, .env, credentials paths). Enforced by the pre-edit hook.

## Verification signal for this domain
(software: tests/build/lint; research: claim-to-source links; data: reproducible query and reconciliation; content: brand checklist plus human review)
