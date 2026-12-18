---
name: start-step
status: REVIEW
description: Use when a session starts for a step whose branch does not exist yet, to create that step's branch from the step above it.
---

# Start Step Skill
An agent that holds the Author Role for a step (`council/ROLES.md`) creates that step's branch once
the step above it is Accepted.

## Preconditions
All of these MUST hold. If any does not, the agent MUST stop and tell the Operator.
 - The session was started for a named step (e.g. `STEP=requirements`), and the agent holds the
   Author Role for that step.
 - The session starts on the parent step's branch, `agent/<release-tag>/<parent>`: the branch
   directly above the step in the stack (`METHODOLOGY.md`).
 - The working tree is clean.
 - `agent/<release-tag>/<step>` does not exist locally or on `origin`.
 - The parent branch's acceptance PR is approved by a codeowner, and the parent step's documents
   for the Release are `WIP`.

## Steps
1. `git fetch origin`
2. `git switch --no-track -c agent/<release-tag>/<step> origin/agent/<release-tag>/<parent>`
   (`--no-track`, so that no upstream tracking is written to `.git/config`)
3. `git push origin agent/<release-tag>/<step>` (no `-u`; see `commit-and-push`)
4. Tell the Operator the branch exists. Work on the step continues on it.

The agent does not open a PR here: GitHub cannot open one with no changes, so `commit-and-push`
opens it after the first commit.

## Open Questions

## Proposals

## Discussion
- Updated at the Operator's request in session. Step 3 now pushes with `git push origin
  agent/<release-tag>/<step>`, without `-u`, as `commit-and-push` requires. (@dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 14:26)
- Updated for P14 in `council/projects/council-automation.md`. Step 2 now creates the branch with
  `--no-track`, so creating it writes no upstream tracking to `.git/config`, which the agent
  sandbox blocks. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:04)
- Adopted PARK P6 in `council/projects/parking-lot.md`. Step 2 now puts `--no-track` before
  `-c` (`git switch --no-track -c ...`): as written, `-c` took `--no-track` as the new branch's
  name and the command failed. The note on why `--no-track` is used is unchanged. (@dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-16 14:41)

## Future
