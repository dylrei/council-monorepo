---
name: release-0_2_0
tag: 0.2.0
status: RELEASED
description: >-
  The working copy for Release 0.2.0
---

# Release 0.2.0

## Goals
1. Build the tooling to complete a Release, and complete Release 0.1.0 with it
2. Serve as a canary under AUTO's canary rules ("Development 'Canary' Context"), as a minor 
   Release of 1.0.0, using 1.0.0's Intent and Design Choices as they are

## Included Work
### AUTO
 - "Verification and Validation Templates" (`T1`)
 - "Archive a Release's Step Documents" (`T2`)
 - The tag logging in "UAT Isolation" (`T3`)
 - "Completing a Release", with `WORKTREE` (`T4`)
 - The completion accepts pre-P8 `ACTIVE` (added in Design Choices; `030_design_choices/0_2_0-AUTO.md` 
   D1, Accepted in PR #16)

From Tranche A of `council/artifacts/040_plans/1_0_0-AUTO.md`. 
Its `agent/0.2.0/rc` stacks on `agent/1.0.0/plans`.

## Completion Criteria (Definition of "Done")
 - Release 0.1.0 is completed with `completing-a-release`, from a worktree of `agent/0.1.0/rc`, 
   with its step documents archived, as the skill's first use and as 0.2.0's Validation

## Intent
Accepted: `020_intent/0_2_0-AUTO.md` (PR #15), which refers to 1.0.0's Intent 
(`020_intent/1_0_0-AUTO.md`) for whatever does not change. No new goals: 0.2.0 delivers 1.0.0's 
Release-completion tooling and completes 0.1.0 with it, and the canary goal applies unchanged. In 
scope are the four features in "Included Work"; every other 1.0.0 feature is out, and the 
UAT-branch tag-logging check moves to 0.3.0. The only priority is completing 0.1.0 early. 
Tradeoff: 0.2.0 is validated by completing the real 0.1.0, not a thrown-away test. Hazard: as a 
one-time exception to "a UAT never tags the repo and never touches `main`", Enoch tags `0.1.0` 
only after @dylrei approves, the merge into `main` waits for a codeowner, and the completion runs 
in a separate worktree of `agent/0.1.0/rc`. The step produced AUTO P57 (every Release has its own 
document per Project and step, which MAY refer to an earlier or enclosing Release's).

## Design Choices
Accepted: `030_design_choices/0_2_0-AUTO.md` (PR #16), which refers to 1.0.0's Design Choices 
(`030_design_choices/1_0_0-AUTO.md`): D2, D17, D18, and D24 apply as they are, D1 is replaced by 
AUTO P57, and the rest belong to later Tranches. New decisions for completing a real Release 
from another Release's tooling: the completion check accepts `ACTIVE`, 0.1.0's pre-P8 name for 
`WIP` (D1); the worktree sits at `.worktrees/` and, until AUTO P62 is settled, the Operator 
creates and removes it at Enoch's request (D2); step branches are squash-merged up only after 
Validation is Accepted, without new PRs (D3); `main` is merged into each retargeted PR's head 
(D4); `WORKTREE` makes the worktree the completion's root and must belong to this repository 
(D5); the new templates use the underscored release tag in `name` (D6). The step produced AUTO 
P58-P62; P62 is tabled for a later Release.

## Plans
Accepted: `040_plans/0_2_0-AUTO.md` (PR #17), which refers to 1.0.0's Plans 
(`040_plans/1_0_0-AUTO.md`) for Tranche A. Six tickets in two tranches. Tranche A, the 
completion tooling: Verification and Validation templates (`T1`), the completion accepting 
pre-P8 `ACTIVE` (`T2`), archiving step documents (`T3`), tag logging on UAT-form branches (`T4`), 
and `WORKTREE` as the completion's root (`T5`), done one after another. Tranche B: Enoch's 
`completing-a-release` skill (`T6`), blocked by `T2`-`T5`. 1.0.0 `T4` is split into `T5` and 
`T6`, and D1 is its own ticket (`T2`). Operator actions: creating and removing the worktree of 
`agent/0.1.0/rc`, the Slack approval, and the codeowner approval of the merge into `main`. Risk: 
the first use of `WORKTREE` and the skill is on the real `agent/0.1.0/rc`.

## Requirements
Accepted: `050_requirements/0_2_0-AUTO.md` (PR #18). Nineteen requirements, each verified by an 
automated test written in this step under `src/council_monorepo/tests/auto/` and marked 
`xfail(strict=True)` until Implementation: the Verification and Validation templates and their 
underscored `name` (R1-R3); `step-documents-active` passing `WIP` or `ACTIVE` (R4-R5); archiving 
step documents to `council/releases/released/<release-tag>/`, with a new `archive-absent` check 
and a restore that removes the archive's directories (R6-R9); `on-rc-branch` accepting the UAT 
form, where the completion prints `would run: git tag ...` instead of tagging (R10-R13); 
`WORKTREE` passed as `--worktree <path>`, making the worktree the completion's root, with a new 
`worktree-of-this-repository` check and no worktree created or removed (R14-R17); and the 
`completing-a-release` skill and its entry in Enoch's `PROFILE.md`, verified by their text 
(R18-R19). The procedure itself is shown by 0.2.0's Validation. The three METHOD tests that read 
step documents now read them from the archive path when it exists.

## Implementation
Accepted: `060_implementation/0_2_0-AUTO.md` (PR #19, approved at `baf7e3e`). All six tickets are 
complete and every requirement (R1-R19) passes with no `xfail`: the Verification and Validation 
templates (R1-R3); `step-documents-active` passing `WIP` or `ACTIVE` (R4-R5); archiving step 
documents to `council/releases/released/<release-tag>/` in the completion's one commit, with an 
`archive-absent` check and a restore that removes the archive's directories (R6-R9); 
`on-rc-branch` accepting the UAT form, where the completion and `make-release` log the `git tag` 
command instead of tagging (R10-R13); `make complete-release ... WORKTREE=<path>` making the 
worktree the completion's root, with a `worktree-of-this-repository` check and no worktree 
created or removed (R14-R17); and Enoch's `completing-a-release` skill and `PROFILE.md` entry 
(R18-R19). Q1 settled who edited the files outside the Implementation grant: the Operator made 
the templates and the `Makefile` line, and Jefferson the skill texts and Enoch's profile. Two 
final reviews ran: the first (`6ae99f9..0594c11`) led to a fix keeping a completion whose tag is 
already written when interrupted; the second, a one-time exception for the commits after it 
(`0594c11..862ffe6`), led to the frontmatter check skipping `.worktrees/` and to Jefferson's 
fixes to `completing-a-release` (Q2), including that the Operator runs git commands that change 
the worktree. `make test` gives 164 passed.

## Verification
Verification of AUTO is complete and Accepted (`council/artifacts/090_verification/0_2_0-AUTO.md`, 
PR #20, 2026-12-16). Rosalind and Hamilton each assessed the Implementation against every Design 
Choice and the Release against its Completion Criteria. One nonconformance, D3 (the Operator runs 
the squash merges and commits in the worktree, not Enoch), was accepted by @dylrei (Verification 
Q1).

## Release Candidate
`make-release` was run on the approved Implementation at `c9ac173` (2026-12-16) and did not tag: 
four features waited on Implementation Q1. After Q1 and Q2 were resolved, it ran again on the 
approved Implementation, the head of `agent/0.2.0/implementation` (`baf7e3e`), and tagged it 
`0.2.0-rc.1` (2026-12-16). Every feature is implemented, and no feature is left not decided. 
`make test` gives 164 passed, with no `xfail` markers.

### Feature Coverage
| Feature | Origin | Decided by | Traces to | Implemented | Evidence |
|---|---|---|---|---|---|
| AUTO: "Verification and Validation Templates" | listed | Release document | AUTO D6; AUTO T1; AUTO R1-R3 | yes | `tests/auto/test_t1_templates.py` pass, no `xfail`; ledger T1 complete |
| AUTO: "Archive a Release's Step Documents" | listed | Release document | AUTO T3; AUTO R6-R9 | yes | `tests/auto/test_t3_archive.py` pass, no `xfail`; ledger T3 complete |
| AUTO: the tag logging in "UAT Isolation" | listed | Release document | AUTO D17 (1.0.0); AUTO T4; AUTO R10-R13 | yes | `tests/auto/test_t4_uat.py` pass, no `xfail`; ledger T4 complete (R10-R12, R13) |
| AUTO: "Completing a Release", with `WORKTREE` | listed | Release document | AUTO D2-D5, D18 and D24 (1.0.0); AUTO T5, T6; AUTO R14-R19 | yes | `tests/auto/test_t5_worktree.py` and `test_t6_skill.py` pass, no `xfail`; ledger T5 (R15-R17, R14) and T6 complete |
| AUTO: the completion accepts pre-P8 `ACTIVE` | added | Accepted Design Choices (`030_design_choices/0_2_0-AUTO.md` D1, PR #16) and Plans (`T2`, PR #17) | AUTO D1; AUTO T2; AUTO R4-R5 | yes | `tests/auto/test_t2_active.py` pass, no `xfail`; ledger T2 complete |
| Completion Criterion: 0.1.0 completed with `completing-a-release` from a worktree, step documents archived | listed | Release document | AUTO D2-D5; AUTO T3, T5, T6; AUTO R6-R9, R14-R19 | yes (tooling) | the features above; the completion itself is 0.2.0's Validation |

## Validation
Mode: User Acceptance Testing (`user-acceptance-testing`), not under UAT Isolation. As a one-time 
Dogbowl exception, the Validation completes and tags a real Release Branch rather than a throwaway 
one: Enoch completes `agent/0.1.0/rc` with the tooling at `0.2.0-rc.<n>` (from a worktree, AUTO 
"Completing a Release"), creating and pushing the real `0.1.0` tag, and @dylrei confirms the 
result. No test repository is used. `T3`'s tag logging on a UAT-form branch is checked in 0.3.0, 
whose UAT procedures (`T10`) first use UAT-form branches.

Release Candidate `0.2.0-rc.1` passed on 2026-12-16 (`council/artifacts/100_validation/0_2_0.md`;
PR #21), with @dylrei observing every step.
 - S1, completing 0.1.0: Enoch completed Release 0.1.0 with `completing-a-release` from a
   worktree of `agent/0.1.0/rc`, after @dylrei's approval and `confirm 0.1.0` in Slack. The step
   documents are archived under `council/releases/released/0.1.0/` as `COMPLETED`. The working
   copy and the plan are `RELEASED`. `8cb59a5` and the annotated tag `0.1.0` are on `origin`, and
   PR #22 merged `agent/0.1.0/rc` into `main` (`aa5b406`). S1.9 failed as scripted: PR #8 could
   not be approved by @dylrei, who had pushed its latest commits, and was squash-merged without
   approval and reverted. @dylrei accepted the PR #22 route as meeting S1's pass condition, with
   the failure recorded as a gap.
 - S2, the canary's gaps: @dylrei agreed that the thirteen gaps listed are real and recorded where
   they can be acted on. Four were found in S1, including the PR #8 approval and the merge deny
   that blocked Enoch (PARK P7).

## Release Approval

### Approval (recorded 2026-12-16T22:13:31Z)
- **Outcome:** Approval
- **Summary:** @dylrei approved completing Release 0.2.0 in Slack and sent the exact Confirmation; Enoch completes it with completing-a-release and merges agent/0.2.0/rc into agent/1.0.0/plans (PR #14), as a minor Release of 1.0.0.
- **Request thread:** https://harneycorp.slack.com/archives/C0CS0R73ATU/p1797459172085519?thread_ts=1797459172.085519&cid=C0CS0R73ATU
- **Approval** from Slack user `U0CKLG30DRR` at 2026-12-16T22:13:02Z (`ts` 1797459182.007649), verbatim:
  > approved
- **Confirmation** from Slack user `U0CKLG30DRR` at 2026-12-16T22:13:21Z (`ts` 1797459201.652009), verbatim:
  > confirm 0.2.0

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: every Release, minor ones included, has Intent, Design 
  Choices, and Plans documents, even if they only refer to the major release's. A narrower scope 
  might lead to different decisions, and even when it does not, the documents record the evidence 
  that this was evaluated. Wording for all minor Releases is P56 in 
  `council/projects/council-automation.md`. (Q1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 
  2026-12-16 00:38)
- Resolved by the Operator in session: 0.2.0's Validation does not need UAT Isolation, since its 
  outcome is the real completion of a Release Branch (0.1.0) with the tooling available. Wording, 
  including where the tag-logging criterion is checked, is P1. (Q2, @dylrei :: Enoch 0.1.0 / 
  Claude Opus 5.5 2026-12-16 00:42)
- Resolved by the Operator in session: `T3`'s tag logging on a UAT-form branch is checked in 
  0.3.0, whose UAT procedures (`T10`) first use UAT-form branches, not in 0.2.0. Written into 
  "Validation" with P1. (Q3, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 00:48)
- Adopted, as revised at the Operator's direction. "Validation" now sets the mode to User 
  Acceptance Testing, not under UAT Isolation, and records a one-time Dogbowl exception: the 
  Validation completes and tags the real `agent/0.1.0/rc`, with no test repository. The Completion 
  Criterion on tag logging is removed (Q3). (P1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 
  2026-12-16 00:48)

## Future
