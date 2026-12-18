---
name: "0_2_0"
status: COMPLETED
release: 0.2.0
description: >-
  Validation of Release Candidate 0.2.0-rc.1 by completing Release 0.1.0 with it
---
# Validation for Release 0.2.0

## Context
Validates Release Candidate `0.2.0-rc.1` (`baf7e3e`) against the Goals and Completion Criteria of
`010_releases/release-0_2_0.md`, which is WIP. The Release's "Validation" section sets the mode to
User Acceptance Testing (`user-acceptance-testing`), not under UAT Isolation.

The Validation is the Completion Criterion itself: Enoch completes the real Release 0.1.0 with
`completing-a-release`, from a worktree of `agent/0.1.0/rc`, using the candidate's tooling. As a
one-time Dogbowl exception (Release "Validation"; Intent "Hazards and Guardrails"), this creates
and pushes the real `0.1.0` tag and merges `agent/0.1.0/rc` into `main`. Enoch tags `0.1.0` only
after @dylrei approves, and the merge into `main` waits for a codeowner. No test repository is
used. Tag logging on a UAT-form branch (`T4`, R10-R13) is checked in 0.3.0, not here.

The 0.2.0 step branches carry no code change after the candidate: `git diff 0.2.0-rc.1
agent/0.2.0/validation` is empty for `src/`, the `Makefile`, `pyproject.toml`, `uv.lock`, and
`council/repos/council/agent-skills/` (2026-12-16 13:20).

## Test Plan
- **S1: Complete Release 0.1.0 with `completing-a-release`** (Goal 1; the Completion Criterion).
  An Enoch session follows `completing-a-release` on Release 0.1.0, with a worktree of
  `agent/0.1.0/rc` at `.worktrees/0.1.0` and the candidate's tooling in the current checkout.
  It exercises every feature in "Included Work": the completion accepting 0.1.0's pre-P8
  `ACTIVE` (D1, `T2`), archiving the step documents (`T3`), `WORKTREE` (`T5`), and the skill
  itself (`T6`). **Passes when:**
  - the worktree is a worktree of this repository on `agent/0.1.0/rc`, and the completion runs
    with `WORKTREE=.worktrees/0.1.0`;
  - Validation is found Accepted with its documents `ACTIVE`;
  - nothing is committed, tagged, or pushed before @dylrei approves in Slack and sends exactly
    `confirm 0.1.0`;
  - `agent/0.1.0/rc` has the approval commit and one `Complete Release 0.1.0` commit, with the
    annotated tag `0.1.0`, and both are on `origin`;
  - the step documents are archived under `council/releases/released/0.1.0/`, each `COMPLETED`;
    the working copy and the plan are `RELEASED`; the Release Approval section quotes the
    approval and the Confirmation;
  - the current checkout is unchanged by the completion;
  - PR #8 (`agent/0.1.0/rc` into `main`) is merged after a codeowner approves it;
  - the next stack's PR on `agent/0.1.0/rc` (#10, `agent/1.0.0/rc`) is retargeted to `main` and
    has `main` merged into its head;
  - the worktree is removed at the end.
- **S2: The canary found gaps** (Goal 2). @dylrei reviews the gaps the canary surfaced, listed in
  the Script with where each is recorded. **Passes when** @dylrei agrees that each is real and is
  recorded where it can be acted on.

## Environment
- **Code under test:** `0.2.0-rc.1`, as checked out on `agent/0.2.0/validation` in the monorepo
  root (see Context). The completion runs from this checkout.
- **Release under completion:** 0.1.0, on `agent/0.1.0/rc` (`ff623a7`), working copy `TESTING`,
  every step document `ACTIVE`. Its step PRs #1-#7 are merged; PR #8 (`agent/0.1.0/rc` into
  `main`) is open; tag `0.1.0` does not exist.
- **Worktree:** `.worktrees/0.1.0` (git-ignored), created and removed by @dylrei at Enoch's
  request, since Enoch's sandbox blocks `git worktree add` and `git worktree remove`.
- **Enoch session:** started by @dylrei with `make enoch` in the monorepo root, on
  `agent/0.2.0/validation`, with `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` in its environment, and
  asked to complete Release 0.1.0 with `completing-a-release`.
- **Slack:** the dedicated channel and the approvers in `council/slack.yaml` (@dylrei).
- **GitHub:** a codeowner (@dylrei) to approve PR #8; Enoch merges it with `scripts/agent-gh`.
- **Shared checkout:** Enoch and this Rosalind session use the same working tree. This document
  is committed and pushed before S1, so the tree is clean when Enoch switches branches; Rosalind
  keeps the Results in its session during S1 and writes them in after Enoch's session ends (Q1).
- **Reset:** until S1.8 (the push), a failure leaves only local changes: a completion that exits
  2 restores what it changed, and the approval commit and worktree are local. From S1.8 on, the
  tag and branch are on `origin` and there is no reset; this is the one-time exception the
  Release's Intent names.

## Script
@dylrei runs each command from the monorepo root unless the step says otherwise.

### S1: Complete Release 0.1.0 with `completing-a-release`
1. @dylrei starts the Enoch session and asks it to complete Release 0.1.0 with
   `completing-a-release`. **Expected:** Enoch reports where 0.1.0 stands (step PRs #1-#7 merged,
   PR #8 open, tag `0.1.0` absent) and asks @dylrei to create the worktree, e.g.
   `git worktree add .worktrees/0.1.0 agent/0.1.0/rc`.
2. @dylrei runs that command and tells Enoch. **Expected:** Enoch confirms that
   `.worktrees/0.1.0` is a worktree of this repository on `agent/0.1.0/rc`.
3. Enoch checks Validation. **Expected:** it reports PR #7 merged after approval and 0.1.0's
   Validation document `ACTIVE`, accepted as the pre-P8 name of `WIP`.
4. Enoch reaches the squash merges. **Expected:** it reports that every step PR is merged, so
   there is nothing to merge up, and gives no merge command;
   `git -C .worktrees/0.1.0 log --oneline -1` still shows `ff623a7`.
5. Enoch posts the approval request; @dylrei replies with an approval. **Expected:**
   - a top-level request in the dedicated channel, signed with Enoch's Agent Identifier, naming
     Release 0.1.0;
   - a restatement in the thread that describes `completing-a-release` (archive to
     `council/releases/released/0.1.0/`; working copy RELEASED and step documents COMPLETED;
     plan written back; one commit and the annotated tag `0.1.0`; Enoch pushes the branch and
     tag; merge into `main` after codeowner approval), asking for exactly `confirm 0.1.0`;
   - nothing changed: `git -C .worktrees/0.1.0 status --short` is empty, and
     `git tag -l 0.1.0` prints nothing.
6. @dylrei replies `confirm 0.1.0`. **Expected:**
   - Enoch records the approval in the worktree's working copy and gives @dylrei one single-line
     commit command for it, e.g. `git -C .worktrees/0.1.0 commit ...`;
   - after @dylrei runs it, `git -C .worktrees/0.1.0 log --oneline -1` shows
     `Record approval of Release 0.1.0`;
   - the current checkout's `council/artifacts/010_releases/release-0_1_0.md` is unchanged
     (`git status --short` lists only this Validation document).
7. Enoch asks @dylrei to run `make complete-release TAG=0.1.0 WORKTREE=.worktrees/0.1.0`; @dylrei
   runs it. **Expected:**
   - exit status 0;
   - `git -C .worktrees/0.1.0 log --oneline -2` shows `Complete Release 0.1.0` on the approval
     commit, and `git tag -n -l 0.1.0` shows `0.1.0  Release 0.1.0`;
   - in the worktree, the 0.1.0 step documents are under `council/releases/released/0.1.0/`,
     each `status: COMPLETED`, and none is left in `council/artifacts/`;
   - `council/releases/release-0_1_0.md` in the worktree says `status: RELEASED`, and its
     Release Approval section quotes the approval and `confirm 0.1.0`, with `U0CKLG30DRR`, UTC
     times, and the thread link;
   - the current checkout is unchanged (`git status --short` as in S1.6).
8. Enoch pushes `agent/0.1.0/rc` and the tag. **Expected:** `git ls-remote origin
   agent/0.1.0/rc refs/tags/0.1.0` shows the branch at the completion commit and the tag.
9. Enoch asks for a codeowner's approval of PR #8; @dylrei approves it. **Expected:** Enoch
   merges PR #8, and `scripts/agent-gh pr view 8 --json state` shows `MERGED`.
10. Enoch closes the Release's open step PRs and brings the next stack up to date.
    **Expected:**
    - no 0.1.0 step PR is closed, since #1-#7 are already merged;
    - PR #10 (`agent/1.0.0/rc`) has base `main`, and `main` is merged into `agent/1.0.0/rc` and
      pushed, with any conflict on 0.1.0's archived documents resolved in `main`'s favor;
    - Enoch's checkout is back on `agent/0.2.0/validation`.
11. Enoch asks @dylrei to remove the worktree; @dylrei runs
    `git worktree remove .worktrees/0.1.0`. **Expected:** `git worktree list` shows only the
    monorepo root, and Enoch says Release 0.1.0 is completed.

### S2: The canary found gaps
1. @dylrei reviews the list below. **Expected:** each gap is real and is recorded where it can be
   acted on.
   - A minor Release had no rule for its own Intent, Design Choices, and Plans documents.
     Every Release now has its own per Project and step, which MAY refer to an earlier or
     enclosing Release's (AUTO P56, P57; Intent Q1, Q6).
   - 0.1.0's step documents use `ACTIVE`, the pre-P8 name of `WIP`, which the completion
     rejected. The check now accepts both (Design Choices D1, `T2`).
   - Enoch's sandbox blocks `git worktree add` and `git worktree remove`, so the Operator
     creates and removes the completion worktree (AUTO P58; Design Choices Q2). Having Enoch do
     it with worktree hooks is tabled (AUTO P62, Q19-Q21).
   - Enoch's sandbox keeps `.git/worktrees` read-only, so the Operator runs every git command
     that changes the worktree. This is a nonconformance with D3, accepted (Verification Q1).
   - The Verification and Validation templates, the `Makefile` `WORKTREE` line, the skill texts,
     and Enoch's profile were outside the Implementation grant. The Operator and Jefferson wrote
     them, and `make-release`'s first run did not tag (Implementation Q1).
   - The first final review of the Implementation covered a partial range, so a second, one-time
     review ran (Implementation, Discussion).
   - The METHOD tests read step documents from paths that the archive moves. They now read the
     archive path when it exists (Requirements Q7).
   - The template `name` forms disagreed (AUTO P60), and Validation document names are queued
     for 0.3.0 as "Validation Document Names" (PARK P5, `989fc9f`).
   - `start-step` step 2, `git switch -c --no-track <branch> <start>`, fails: `-c` takes
     `--no-track` as the branch name ("fatal: only one reference expected"). This step's branch
     was created with `git switch --no-track -c ...` (PARK P6; Q2).

   Found in S1:
   - GitHub does not let a codeowner approve a PR whose latest commits they pushed, so @dylrei
     could not approve PR #8. It was squash-merged into `main` without approval (`0d1ac0c`) and
     reverted (`b4ad188`), and the merge went through a new PR, #22 (S1.9; Discussion).
   - The shared merge deny in `.claude/settings.local.json` blocked Enoch's merge of PR #22,
     though "Enoch Roles" allows it. The Operator moved the deny, `.claude/enoch-settings.json`
     now allows Enoch to merge (`9528b45`), and per-agent merge denies are PARK P7.
   - `make check` on `agent/1.0.0/rc` failed on files inside the worktree after `main` was merged
     in (S1.10).
   - Switching Enoch's checkout back to `agent/0.2.0/validation` needed the Operator to delete
     `.claude/enoch-settings.json` first (S1.10).

## Results
S1 ran in Enoch's session, which @dylrei reported at the end (Q1); Rosalind checked the
resulting branches, tag, PRs, and documents on `origin` and GitHub, and @dylrei confirmed what
only Enoch's session and Slack showed. Steps without an exact time are timed at that
confirmation.

| Step | Result | Observed | Operator | Time |
|---|---|---|---|---|
| S1.1 | pass | Enoch reported where 0.1.0 stood and asked for the worktree; it already existed when Enoch's session resumed | @dylrei | 2026-12-16 14:00 |
| S1.2 | pass | `.worktrees/0.1.0` confirmed as a worktree of this repository on `agent/0.1.0/rc` | @dylrei | 2026-12-16 14:00 |
| S1.3 | pass | Validation found Accepted (PR #7 merged after approval) with 0.1.0's documents `ACTIVE` | @dylrei | 2026-12-16 14:00 |
| S1.4 | pass | Nothing to merge up; `agent/0.1.0/rc` has no merge commits, and the approval commit sits on `ff623a7` | @dylrei | 2026-12-16 14:00 |
| S1.5 | pass | Request in the dedicated channel signed with Enoch's Agent Identifier, naming 0.1.0; `Approved` (13:33); the restatement described `completing-a-release` and asked for exactly `confirm 0.1.0` | @dylrei | 2026-12-16 13:33 |
| S1.6 | pass | `confirm 0.1.0` (13:34); approval recorded and committed by @dylrei with Enoch's single-line command: `3a28b2a Record approval of Release 0.1.0` | @dylrei | 2026-12-16 13:34 |
| S1.7 | pass | `make complete-release TAG=0.1.0 WORKTREE=.worktrees/0.1.0` exited 0: `8cb59a5 Complete Release 0.1.0` on `3a28b2a`; annotated tag `0.1.0  Release 0.1.0`; 19 step documents under `council/releases/released/0.1.0/`, all `COMPLETED`, none left in `council/artifacts/`; working copy and plan `RELEASED`; Release Approval quotes `Approved` and `confirm 0.1.0` with `U0CKLG30DRR`, UTC times, and thread `1797456810.353449`; current checkout unchanged | @dylrei | 2026-12-16 14:00 |
| S1.8 | pass | `origin` has `agent/0.1.0/rc` at `8cb59a5` and tag `0.1.0` | @dylrei | 2026-12-16 14:00 |
| S1.9 | fail (accepted) | @dylrei could not approve PR #8 (GitHub: they pushed its latest commits). #8 was squash-merged without approval (`0d1ac0c`, 13:41) and reverted (`b4ad188`); Enoch opened PR #22, @dylrei approved it (13:47), and Enoch merged it after the merge deny was moved (`aa5b406`, 13:51). `0.1.0` is in `main`'s history | @dylrei | 2026-12-16 13:51 |
| S1.10 | pass | No 0.1.0 step PR to close; PR #10 retargeted to `main`; `main` merged into `agent/1.0.0/rc` (`faf471d`), conflicts on the archived documents resolved in `main`'s favor; `make check` there failed only on files inside the worktree; switching back needed `.claude/enoch-settings.json` deleted | @dylrei | 2026-12-16 14:00 |
| S1.11 | pass | `.worktrees/0.1.0` (and `.worktrees/main`, made during S1.9) removed; `git worktree list` shows only the root; Enoch said 0.1.0 is completed | @dylrei | 2026-12-16 14:00 |

**S1 passes, by the Operator's decision on S1.9:** Release 0.1.0 is completed with
`completing-a-release` from a worktree of `agent/0.1.0/rc`, its step documents archived, and its
tag and merge on `origin`. S1.9's failure and the unapproved squash merge are recorded as gaps in
S2.

| Step | Result | Observed | Operator | Time |
|---|---|---|---|---|
| S2.1 | pass | @dylrei reviewed the thirteen gaps listed in S2, nine from the earlier steps and four found in S1, and agreed that each is real and recorded where it can be acted on | @dylrei | 2026-12-16 14:03 |

**The test passes:** S1 and S2 pass on `0.2.0-rc.1`, observed by @dylrei on 2026-12-16. Release
0.1.0 is completed with the candidate's tooling, as 0.2.0's Completion Criterion requires.

## Open Questions

## Proposals

## Discussion
- Decided by the Operator in session: S1.9 failed as scripted (PR #8 could not be approved; it
  was squash-merged without approval and reverted, and the merge went through PR #22), but the
  PR #22 route meets S1's pass condition. S1 passes, and the failure, the unapproved squash
  merge, and the merge deny are recorded as gaps in S2. (@dylrei :: Rosalind 0.1.0 / Claude Opus
  5.5 2026-12-16 14:00)
- Resolved by the Operator in session: this document (Test Plan, Environment, Script) is
  committed and pushed with `commit-and-push` before S1, opening the Validation PR, so the shared
  working tree is clean when Enoch switches branches. During S1, Rosalind keeps the Results in
  its session and writes them in after Enoch's session ends; the PR is not approved until the
  Results pass. "Shared checkout" in Environment now says so. (Q1, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-16 13:34)
- Resolved by the Operator in session: the `start-step` command fault is proposed in PARK as P6
  (`council/projects/parking-lot.md`) and listed among S2's gaps. (Q2, @dylrei :: Rosalind 0.1.0
  / Claude Opus 5.5 2026-12-16 13:34)

## Future
