---
name: release-0_1_0
tag: 0.1.0
status: RELEASED
description: >-
  The working copy for Release 0.1.0
---

# Release 0.1.0

## Goals
1. To create a feature needed by the Council Methodology / Framework
2. To serve as a "canary" project to discover gaps and opportunities for improvement in the 
   Council Methodology / Framework

## Included Work
### METHOD
 - Establish a process for completing a Release
 - Establish a process for approving the completion of a Release step
 - ~~The agent that obtains the Confirmation completes the Release, under a grant the Operator
   adds to `council/ROLES.md` (METHOD D2)~~ (dropped in Design Choices; tabled by the Operator in
   session 2026-12-11 15:51, `030_design_choices/0_1_0-METHOD.md` Future Q1)

### INFRA
 - Establish a capability for receiving and routing events
 - Begin by enabling receiving and routing of approval events, but anticipate that there will be 
   others in the future and don't constrain capability to the single event we're starting with.

### INTR
#### Slack Interaction Mechanic
 - Establish a capability for conducting a Council Interaction via Slack.

## Completion Criteria (Definition of "Done")
 - Agent begins a Council Interaction via Slack to obtain approval for a Release
 - @dylrei approves Release via Slack
 - Agent acts on approval and uses established process to complete a Release

## Intent
Intent documents for METHOD, INFRA, and INTR are ACTIVE (`council/artifacts/020_intent/0_1_0-*.md`).
 - METHOD: build an end-to-end process for completing a Release (tag, RELEASED, write-back to
   `council/releases/`, step documents COMPLETED), started by @dylrei's approval via Slack; write
   down, but do not build, a process for approving a step. Release 0.1.0 runs every step before
   approval is requested.
 - INFRA: receive and route Slack approval events only, without locking the design to that one
   event; an Operator triggers the request. GitHub PR monitoring and Agent Dispatch are deferred.
 - INTR: Slack Interaction Mechanic only, in one dedicated channel; only @dylrei's approval
   counts; the agent confirms before acting, stops if approval does not come, and records the
   outcome in this document.

## Design Choices
Design Choices for METHOD, INFRA, and INTR are Accepted and ACTIVE (2026-12-12) 
(`council/artifacts/030_design_choices/0_1_0-*.md`).
 - INFRA: Python in this repo; Slack events through Socket Mode; a source-neutral Event and a
   Router, so new sources and event types are additions; no standing service in 0.1.0 (the agent
   runs a command that awaits the routed event, and may receive events sent before it started);
   one Slack app for the Council.
 - INTR: one request message and thread in the dedicated channel; approvers checked by Slack user
   ID from `council/slack.yaml`; the agent judges the first reply, then acts only on an exact
   `confirm 0.1.0`; 60-minute default wait; outcome recorded in a new "Release Approval" section;
   `post`, `await`, `record` commands; `await` ignores messages older than the agent's latest
   message in the thread. Refines the INFRA / INTR boundary.
 - METHOD: `make complete-release TAG=0.1.0` runs on `agent/0.1.0/rc` after the stack merges up,
   checks preconditions first and changes nothing if any fail, then commits and tags `0.1.0`; the
   Operator pushes. Step approval stays PR approval; the Slack process for it is written, not
   built.
 - Prototype `agent/0.1.0/prototype-slack-roundtrip` (run 2026-12-12): the app posts in the
   channel; thread replies arrive over Socket Mode with the author's Slack user ID; off-thread
   messages, edits, and the app's own messages are told apart; Slack redelivers events sent while
   no listener is connected, not always in order.

## Plans
Plans for METHOD, INFRA, and INTR are Accepted and ACTIVE (2026-12-14)
(`council/artifacts/040_plans/0_1_0-*.md`).
 - INFRA: T1 Event, Router, Subscription; T2 Slack adapter and await-first-Event.
 - INTR: T1 Slack config and `post`; T2 `await` (after INFRA T2); T3 `record` (after METHOD T1);
   T4 the approval procedure as an agent skill (last).
 - METHOD: T1 Release Approval section; T2 `complete-release` checks; T3 `complete-release`
   actions.

## Requirements
Requirements for METHOD, INFRA, and INTR are Accepted and ACTIVE (2026-12-14)
(`council/artifacts/050_requirements/0_1_0-*.md`), with one requirement test each in
`src/council_monorepo/tests/{infra,method,intr}/`, marked `xfail(strict=True)` until Implementation
makes it pass and removes the marker. Tests use fakes and temporary repositories (no network or
tokens); Slack behaviour a fake cannot show also has live checks performed by the Operator.
 - INFRA (R1-R15): `Event`, `Subscription`, `Router` in `council_monorepo.events`; a Slack adapter
   that acks every envelope, keeps only plain messages and thread broadcasts, drops its own
   messages and duplicate event IDs, and supplies its own CA bundle; `await_first_event` returns
   the first matching Event or `None` on timeout.
 - METHOD (R1-R12): a Release Approval section after Validation; `make complete-release TAG=`
   runs seven named checks and reports every failure before changing anything, then sets the
   statuses, writes back the plan, makes one commit and an annotated tag, never pushes, and
   restores everything if a later step fails.
 - INTR (R1-R16): `post`, `await`, `record` under `python -m council_monorepo.interaction`;
   approvers come from one lookup in `council/slack.yaml`; `await` ignores messages older than the
   agent's latest, and `--expect` requires an approver and an exact match; `record` fetches
   verbatim messages from Slack and appends entries; the approval skill is checked by a live
   rehearsal.

## Implementation
Implementation for METHOD, INFRA, and INTR is Accepted and ACTIVE (2026-12-14) (PR #5;
`council/artifacts/060_implementation/0_1_0-*.md`). All 108 requirement tests pass with their
xfail markers removed, plus 12 tests from the final review (120 in all), and every live check
passed on 2026-12-14 (INFRA LC1-LC2, INTR LC1-LC4).
 - INFRA: `council_monorepo.events` (Event, Subscription, Router) and
   `council_monorepo.events.slack` (Socket Mode adapter, certifi CA bundle, `await_first_event`).
 - METHOD: `make complete-release TAG=<release-tag>` (`python -m
   council_monorepo.complete_release`): seven named checks, then status changes, write-back, one
   commit and an annotated tag, never pushed, restored on any later failure or interrupt. The
   Release Approval section is in `METHODOLOGY.md`, the plan template, and this document.
 - INTR: `python -m council_monorepo.interaction` `post`, `await`, `record`, and the
   `release-approval` agent skill. An approval is recorded and committed locally before the
   completion runs. LC4 found that the skill omitted `--agent` on thread replies; the skill now
   requires it on every `post`.
 - Final whole-branch review by a fresh reviewer: 4 Important findings fixed (Slack and network
   errors reported as JSON; posting only into an existing thread; restore on interrupt; failed
   restores reported); 13 minors deferred, listed in the Implementation documents.
 - Sent back from Validation (2026-12-15; PR #5 re-approved): UAT of `0.1.0-rc.1` found that
   `await` missed an approver's reply posted before it connected. `await_first_event` now takes a
   `backlog` of messages already posted, read after connecting, and the earliest match wins;
   `await` passes the request thread. 7 new tests (131 in all); new live check INTR LC5 passed
   (2026-12-15).

## Verification
Verification for METHOD, INFRA, and INTR is completed, Accepted, and ACTIVE (2026-12-14) (PR #6;
`council/artifacts/090_verification/0_1_0-*.md`). Rosalind and Hamilton each assessed the
Implementation at `0.1.0-rc.1` against the Design Choices and the Completion Criteria, and agree on
every row. The Release working copy is now TESTING.
 - Re-verification at `0.1.0-rc.2` (2026-12-15), after the `await` fix: Rosalind re-assessed the
   Design Choices the fix reaches (INFRA D3, D4, D6; INTR D3, D8, D9); they still conform.
   Hamilton re-assessed INFRA D4 and INTR D8 and agrees. Accepted (2026-12-15, PR #6 re-approved).
 - Every Design Choice conforms, except INTR D2, which the Operator accepted: code checks only the
   Confirmation against `approvers`, and the `release-approval` skill limits the approval to an
   approver. METHOD D2 is not reached (dropped).
 - INFRA D6 / INTR D9: the INFRA / INTR boundary refinement was missing from
   `council/projects/BOUNDARIES.md`; the Operator added it.
 - All three Completion Criteria are not yet testable: for 0.1.0 they are shown only by the real
   approval, after Validation.

## Release Candidate
`make-release` was run on the approved Implementation, the head of `agent/0.1.0/implementation`
(`64a91c4`), and tagged it `0.1.0-rc.1` (2026-12-14). Every feature is implemented or a decided
drop. INTR T4's completion is its LC4 ledger line, as the Operator decided (Q1).

Validation of `0.1.0-rc.1` sent an `await` defect back to Implementation. After the fix was
approved, `make-release` ran again on the head of `agent/0.1.0/implementation` (`7b7b94f`) and
tagged it `0.1.0-rc.2` (2026-12-15). The feature list is unchanged, every feature is still
implemented or a decided drop, and `make test` gives 131 passed.

### Feature Coverage
| Feature | Origin | Decided by | Traces to | Implemented | Evidence |
|---|---|---|---|---|---|
| METHOD: a process for completing a Release | listed | Release document | METHOD D1, D3-D7; METHOD T1-T3; METHOD R1-R12 | yes | `make test` 124 passed, no `xfail` markers (`tests/method/`); METHOD ledger T1, T2, T3 complete; INTR LC4 completed test Release 9.9.9 |
| METHOD: a process for approving the completion of a step | listed | Release document; Intent METHOD ("written, not built") | METHOD D8; no ticket (Plans METHOD Context) | yes (written) | `030_design_choices/0_1_0-METHOD.md` D8 |
| METHOD: the agent completes the Release under an Operator-added grant | dropped | Operator, in session 2026-12-11 15:51 (`030_design_choices/0_1_0-METHOD.md` Future Q1) | METHOD D2 | n/a | — |
| INFRA: a capability for receiving and routing events | listed | Release document | INFRA D1-D7; INFRA T1-T2; INFRA R1-R15 | yes | `tests/infra/` pass; INFRA ledger T1, T2, Validation fix complete; INFRA LC1, LC2 pass (2026-12-14, @dylrei); INTR LC5 pass (2026-12-15, @dylrei) |
| INFRA: approval events first, not constrained to them | listed | Release document | INFRA D3, D4; INFRA T1; INFRA R2, R4, R5 | yes | `test_r2_event_for_a_non_slack_source`, `test_r5_new_source_and_type_need_only_a_subscription` |
| INTR: Slack Interaction Mechanic | listed | Release document | INTR D1-D9; INTR T1-T4; INTR R1-R16 | yes (T4 by its LC4 ledger line, Q1) | `tests/intr/` pass; INTR ledger T1, T2, T3, Validation fix complete; INTR LC1-LC4 pass (2026-12-14, @dylrei); INTR LC5 pass (2026-12-15, @dylrei) |
| Completion Criterion: agent begins a Council Interaction via Slack to obtain approval | listed | Release document | INTR D3, D8; INTR T1, T4; INTR R4-R6, R15 | yes | INTR LC1, LC4 |
| Completion Criterion: @dylrei approves the Release via Slack | listed | Release document | INTR D2, D4, D7; INTR T2, T4; INTR R7-R10, R16 | yes | INTR LC2, LC4 |
| Completion Criterion: agent acts on approval and completes the Release | listed | Release document | METHOD D1, D6, D7, INTR D4; METHOD T3, INTR T4; METHOD R6-R12, INTR R16 | yes | INTR LC4 runs 1-2 |

## Validation
Mode: User Acceptance Testing (the default; this section named none). Release Candidate
`0.1.0-rc.2` passed on 2026-12-15 and is Accepted and ACTIVE (2026-12-15) (`council/artifacts/100_validation/0_1_0.md`; PR #7), with
@dylrei observing every step against throwaway Release 9.9.9 in the dedicated channel.
 - S1, approval and completion end to end: a Hamilton session posted the request, asked again
   after an unclear reply, refused `confirm 9.9.8`, and completed and tagged 9.9.9 locally only
   after `confirm 9.9.9`, recording both messages verbatim.
 - S2, refusal: recorded and stopped, with no commit, no tag, and no status change.
 - S3, the canary's gaps: @dylrei agreed that the ten gaps listed are real and recorded where
   they can be acted on.
 - Run 1, on `0.1.0-rc.1`, failed: `await` missed a reply posted before it connected. The fix
   went back to Implementation and became `0.1.0-rc.2`.

## Release Approval

### Approval (recorded 2026-12-16T21:34:32Z)
- **Outcome:** Approval
- **Summary:** @dylrei approved completing Release 0.1.0 in Slack and sent the exact Confirmation; Enoch completes it with completing-a-release using 0.2.0-rc.1's tooling.
- **Request thread:** https://harneycorp.slack.com/archives/C0CS0R73ATU/p1797456810353449?thread_ts=1797456810.353449&cid=C0CS0R73ATU
- **Approval** from Slack user `U0CKLG30DRR` at 2026-12-16T21:33:48Z (`ts` 1797456828.630879), verbatim:
  > Approved
- **Confirmation** from Slack user `U0CKLG30DRR` at 2026-12-16T21:34:21Z (`ts` 1797456861.850839), verbatim:
  > confirm 0.1.0

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the INTR ledger's LC4 line counts as T4's completion, so
  `0.1.0-rc.1` stands. Release Candidate and Feature Coverage updated. (Q1, @dylrei :: Rosalind
  0.1.0 / Claude Opus 5.5 2026-12-14 21:09)

## Future
