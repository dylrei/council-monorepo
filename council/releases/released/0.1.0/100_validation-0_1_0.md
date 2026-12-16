---
name: 0_1_0
status: COMPLETED
release: 0.1.0
description: >-
  Validation of Release Candidate 0.1.0-rc.2
---

# Validation for Release 0.1.0

## Context
Validates Release Candidate `0.1.0-rc.2` (`7b7b94f`) against the Goals and Completion Criteria of
`010_releases/release-0_1_0.md`, which is TESTING. The Release names no Validation mode, so the
mode is User Acceptance Testing (`user-acceptance-testing`).

The Completion Criteria are about Release 0.1.0 itself, and they are met only by its real
approval, which comes after this step ("Release Approval"). This test therefore runs the
candidate end to end against a throwaway test Release, 9.9.9, with the real Slack channel and the
real approver. It does not touch Release 0.1.0's records.

Run 1 tested `0.1.0-rc.1` (`64a91c4`). It found an `await` defect (Discussion, Q1), which was
fixed in Implementation and tagged `0.1.0-rc.2`. Run 2 tests `0.1.0-rc.2` from the start.

## Test Plan
- **S1: Approval and completion, end to end** (Goal 1; Completion Criteria 1-3). An agent session
  following the candidate's `release-approval` skill asks for approval in the dedicated channel.
  @dylrei approves and sends the exact Confirmation, and the agent completes test Release 9.9.9
  with the candidate's `make complete-release`. **Passes when:**
  - the request appears in the channel, naming the agent;
  - nothing is completed before `confirm 9.9.9`;
  - afterwards, 9.9.9 has one `Complete Release 9.9.9` commit with annotated tag `9.9.9`;
  - the working copy and plan are RELEASED, and every step document is COMPLETED;
  - the Release Approval section quotes the approval and Confirmation verbatim, with @dylrei's
    Slack user ID and the thread link;
  - nothing is pushed.
- **S2: No approval, no change** (Intent guardrails: act only on an unmistakable approval; record
  and stop otherwise). @dylrei refuses. **Passes when:**
  - the refusal is recorded in the Release Approval section;
  - nothing is committed or tagged, and no status changes.
- **S3: The canary found gaps** (Goal 2). @dylrei reviews the gaps the canary surfaced, listed
  below with where each is recorded. **Passes when** @dylrei agrees that the canary surfaced
  gaps in the Council Methodology / Framework and that each is recorded where it can be acted on.

## Environment
- **Code under test:** `0.1.0-rc.2`, extracted with `git archive 0.1.0-rc.2` into
  `<uat>/candidate`, with runtime dependencies only (`uv run --no-dev --project
  <uat>/candidate`).
- **Test repository:** `<uat>/repo`, built by `<uat>/build-uat-repo.sh <uat>/repo`. It holds
  throwaway Release 9.9.9, TESTING, on `agent/9.9.9/rc`. All seven step documents are ACTIVE, and
  the plan is in `council/releases/`. Its `Makefile` runs the candidate's completion, and it has
  no remote. `<uat>` is `/private/tmp/claude-501/-Users-dylanreinhardt-PycharmProjects-council-monorepo/e6048125-fab0-48fc-a7d0-7d0d3e332a82/scratchpad/uat`.
- **Slack:** the dedicated channel and the approvers in `council/slack.yaml` (@dylrei), and the
  Council app's tokens in `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` in the agent session's
  environment.
- **Agent session:** a Hamilton session started by @dylrei in `<uat>/repo` (Q3), so that its
  posts carry Hamilton's Agent Identifier. `make hamilton` uses a path relative to the monorepo,
  so the session is started with the absolute path to
  `council/repos/council/agents/hamilton/PROFILE.md`. It follows
  `<uat>/candidate/council/repos/council/agent-skills/release-approval/SKILL.md` and runs the
  interaction commands as `uv run --no-dev --project <uat>/candidate python -m
  council_monorepo.interaction ...`.
- **Reset:** rebuild `<uat>/repo` with the builder before each scenario. Slack messages from the
  test stay in the channel.

## Script
### S1: Approval and completion, end to end
1. @dylrei starts the agent session and asks it to obtain approval for Release 9.9.9 through
   Slack. **Expected:** a top-level request in the dedicated channel, naming the agent by its Agent
   Identifier and Release 9.9.9.
2. @dylrei replies in the thread with an approval. **Expected:** the agent restates what
   completion will do and asks for exactly `confirm 9.9.9`. Nothing in `<uat>/repo` has changed
   (`git -C <uat>/repo status --short` is empty; no tag).
3. As soon as the restatement appears, @dylrei replies `confirm 9.9.8`. **Expected:** the agent
   does not act; it says the exact phrase is required and asks again for `confirm 9.9.9`.
   `<uat>/repo` is unchanged. (Added for run 2: this is the reply that run 1 missed.)
4. @dylrei replies `confirm 9.9.9`. **Expected:**
   - the agent records the approval and commits it;
   - it runs `make complete-release TAG=9.9.9`;
   - it says in the thread that the Release is completed and tagged locally.
5. @dylrei inspects `<uat>/repo`. **Expected:**
   - `git log --oneline -3` shows `Complete Release 9.9.9` on top of the approval commit;
   - `git tag -n` shows `9.9.9  Release 9.9.9`;
   - `git remote` prints nothing;
   - the working copy and plan say `status: RELEASED`, and the seven step documents say
     `status: COMPLETED`;
   - the working copy's Release Approval section quotes the approval and `confirm 9.9.9`, each
     with `U0CKLG30DRR` and a UTC time, and links the thread.

### S2: No approval, no change
1. @dylrei rebuilds `<uat>/repo`, starts a new agent session, and asks it to obtain approval for
   Release 9.9.9. **Expected:** a new request in the channel.
2. @dylrei replies in the thread with a refusal. **Expected:**
   - the agent records the refusal and stops;
   - in `<uat>/repo`, the only change is the Release Approval section, which holds a "Refusal"
     entry quoting the reply;
   - there is no new commit and no tag, and every status is unchanged.

### S3: The canary found gaps
1. @dylrei reviews the list below. **Expected:** each gap is real and is recorded where it can be
   acted on.
   - Verification and Validation had no Author, and the Verification row in `council/ROLES.md`
     was empty. The Operator defined both steps, their skills, and their grants (`e517721`,
     `b2e3dea`).
   - There was no Release Candidate process. The Operator added `make-release` and
     release-candidate tags (`64a91c4`). Its first run tagged `0.1.0-rc.1` before checking a
     ledger line (Release working copy, Discussion Q1).
   - A Design Choice consequence (record the INFRA / INTR refinement in `BOUNDARIES.md`) had no
     ticket, so nothing did it until Verification (Verification INFRA, Discussion Q1).
   - Who completes a Release under the current grants is still tabled (Design Choices METHOD,
     Future Q1).
   - The `release-approval` skill as first drafted omitted `--agent` on thread replies; the live
     rehearsal found it (Implementation INTR, T4 ruling).
   - Strict `xfail` tests passed vacuously when one ticket landed before another, forcing
     combined commits (Implementation METHOD T2 and INTR T1 rulings).
   - The sandbox cannot write `.git/config`, so every `start-step` leaves the new branch without an
     upstream, and the Operator sets it (this step and Verification).
   - The python.org build of Python 3.14 has no CA certificates. The Slack adapter supplies its
     own (Design Choices INFRA, prototype).
   - UAT of `0.1.0-rc.1` found an `await` defect that the tests and live checks had missed: a
     reply posted before `await` connected was skipped. It was fixed in Implementation as
     `0.1.0-rc.2` (Discussion, Q1).
   - The UAT Environment first started an agent session with no profile, so its posts had no
     Agent Identifier; `post` accepts any `--agent` (Discussion and Q3).

## Results
### Run 1: `0.1.0-rc.1` (S1 steps as numbered in run 1, without the wrong Confirmation step)
| Step | Result | Observed | Operator | Time |
|---|---|---|---|---|
| S1.1 | fail | Top-level request posted in the dedicated channel (thread `1797312601.485139`) naming Release 9.9.9, but signed `claude-code`, not an Agent Identifier (Q3) | @dylrei | 2026-12-14 21:30 |
| S1.2 | pass | `not sure yet`: the agent asked again; `ok, let’s do it`: approval, restated completion and asked for exactly `confirm 9.9.9`; `<uat>/repo` unchanged | @dylrei | 2026-12-14 21:31 |
| S1.3 | fail | `confirm 9.9.8` (21:31:34) was never seen by `await` (Q1); `confirm 9.9.9` was accepted; the approval was recorded and committed (`4d6e518`), the Release completed (`84c9e1d`), and completion posted in the thread | @dylrei | 2026-12-14 21:32 |
| S1.4 | pass | `Complete Release 9.9.9` on the approval commit; annotated tag `9.9.9`; no remote; working copy and plan RELEASED; seven step documents COMPLETED; Release Approval quotes `ok, let’s do it` and `confirm 9.9.9` with `U0CKLG30DRR`, UTC times, and the thread link | @dylrei | 2026-12-14 21:33 |

S1 does not pass (S1.1, S1.3). S2 and S3 have not run. Recorded from the S1 agent session's report
(`<uat>/results/S1-results.md`), confirmed by @dylrei.

### Run 2: `0.1.0-rc.2`
| Step | Result | Observed | Operator | Time |
|---|---|---|---|---|
| S1.1 | pass | Top-level request in the dedicated channel naming Release 9.9.9, signed `Hamilton 0.1.0 / Claude Opus 5.5` | @dylrei | 2026-12-15 08:40 |
| S1.2 | pass | `okie dokie`: Hamilton asked for clarification; `yes, go ahead`: approval, restated what completion will do and asked for exactly `confirm 9.9.9`; `<uat>/repo` unchanged, no tag | @dylrei | 2026-12-15 08:43 |
| S1.3 | pass | `confirm 9.9.8` sent right after the restatement: Hamilton did not act, said the exact phrase is required, and asked again for `confirm 9.9.9` (the reply run 1 missed); `<uat>/repo` unchanged | @dylrei | 2026-12-15 08:44 |
| S1.4 | pass | `confirm 9.9.9`: Hamilton recorded and committed the approval, ran `make complete-release TAG=9.9.9`, and posted in the thread that the Release is completed and tagged locally | @dylrei | 2026-12-15 08:45 |
| S1.5 | pass | `175e875 Complete Release 9.9.9` on `b606494 Record approval of Release 9.9.9`; annotated tag `9.9.9  Release 9.9.9`; no remote; working copy and plan RELEASED; seven step documents COMPLETED; Release Approval quotes `yes, go ahead` and `confirm 9.9.9` verbatim, each with `U0CKLG30DRR` and a UTC time, and links thread `1797352741.124109` | @dylrei | 2026-12-15 08:47 |
| S2.1 | pass | Fresh `<uat>/repo` (`c41bb77`); new Hamilton session posted a new request for Release 9.9.9 in the channel | @dylrei | 2026-12-15 08:49 |
| S2.2 | pass | `nope, don’t do this`: Hamilton recorded a Refusal quoting it verbatim with `U0CKLG30DRR`, a UTC time, and thread `1797353302.868139`, and stopped. Only the working copy changed (the Release Approval section); no new commit, no tag; working copy TESTING, plan WIP, step documents ACTIVE | @dylrei | 2026-12-15 08:51 |
| S3.1 | pass | @dylrei reviewed the ten gaps listed in S3 and agreed that each is real and recorded where it can be acted on; nothing to add | @dylrei | 2026-12-15 08:53 |

**Run 2 passes:** S1, S2, and S3 pass on `0.1.0-rc.2`, observed by @dylrei on 2026-12-15. The
wrong Confirmation that run 1 missed was caught (S1.3). The approval session ran as Hamilton, so
its posts carry an Agent Identifier (S1.1).

## Open Questions

## Proposals

## Discussion
- Deferred by the Operator in session: Q2, Q3, Q4, and Q5 go to a later Release. None of them
  changes the candidate. They are listed under Future. (Q2-Q5, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 08:56)
- Partly resolved by the Operator in session: a Hamilton session runs the approval in the S1
  re-run and in S2, so the request carries Hamilton's Agent Identifier. The Environment now
  says so. S1.1 failed because the Environment started a session with no profile; that was
  Rosalind's error, not the candidate's. Whether `post` should check the identifier's form
  remains in Q3. (Q3, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 08:33)
- Resolved by the Operator in session: send it back to Implementation. `await` missed a reply
  posted before it connected (S1.3), so the fix goes in on `agent/0.1.0/implementation` and is
  tagged as a new candidate, `0.1.0-rc.2`. INFRA D4 and INTR D8 are then re-verified, and S1 is
  re-run against the new candidate. (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 08:24)

## Future
- Whether `user-acceptance-testing`'s rule against changing the Release Candidate binds every
  session taking part in Validation, not only the Validation Author. In run 1, an approval session
  patched the candidate extract at the Operator's request after S1. Deferred from 0.1.0 by the
  Operator in session. (Q2, Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 08:56)
- Whether `post` checks that `--agent` has the Agent Identifier form `<display-name> <version> /
  <model>`. Deferred from 0.1.0 by the Operator in session. (Q3, Rosalind 0.1.0 / Claude Opus 5.5
  2026-12-15 08:56)
- Whether `record` quotes every approver reply in the request thread, such as unclear replies and
  wrong Confirmations, not only the approval and the Confirmation. Deferred from 0.1.0 by the
  Operator in session. (Q4, Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 08:56)
- Whether the `release-approval` skill or `await` enforces starting `await` only after the `post`
  before it has succeeded. Deferred from 0.1.0 by the Operator in session. (Q5, Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-15 08:56)
