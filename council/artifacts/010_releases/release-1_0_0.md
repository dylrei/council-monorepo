---
name: release-1_0_0
tag: 1.0.0
status: WIP
description: >-
  The working copy for Release 1.0.0
---

# Release 1.0.0

## Goals
1. To automate work and streamline agent-operator interactions (AUTO)
2. To serve as a "canary" project to discover gaps and opportunities for improvement in the 
   Council Methodology / Framework. AUTO's canary rules ("Development 'Canary' Context") govern 
   work on 1.0.0 and its minor Releases: a gap found in any step becomes a Proposal in AUTO, not 
   an Open Question

## Included Work
### AUTO
 - Devcontainer
 - GitHub Interaction Support
 - Agent Tasking
 - Enoch
 - Usage Check
 - Listener and Dispatch
 - Build Workflow
 - Use Case: Incorporating Upstream Changes
 - Major Release Decomposition
 - Release and Testing "Dogbowl" Sequencing
 - Archive a Release's Step Documents
 - Verification and Validation Templates
 - Completing a Release
 - Approving a Step
 - UAT Isolation

All of these features are built in 1.0.0; none is deferred. 1.0.0 is decomposed into minor 
Releases tagged 0.Y.0, starting at 0.2.0. A completed minor Release's Release Branch merges into 
`main`, bringing 1.0.0's WIP Intent, Design Choices, and Plans documents with it. After 0.1.0 is 
completed, Enoch retargets PR #10 (`agent/1.0.0/rc`) to `main`; it stays open until 1.0.0 is 
completed.

Until the Agent Tasking test case (AUTO "Agent Tasking") updates `METHODOLOGY.md`, it names minor 
Releases X.Y.0, while AUTO "Major Release Decomposition" names them (X-1).Y.0. This discrepancy is 
tolerated during 1.0.0, and where the two disagree, AUTO applies.

## Completion Criteria (Definition of "Done")
 - Verification of all preceding minor releases succeeds; features the UAT doesn't exercise 
   directly (e.g. Tasks, Listener and Dispatch, Usage Check, `make <agent> TASK=`) are checked in 
   Verification
 - Release 0.1.0 is completed with the "Completing a Release" feature built in 1.0.0, as its 
   first use
 - A UAT session in an isolated staging environment: a devcontainer started with the Devcontainer 
   build targets (`make setup`, `make start INDEX=<n>`), with its own git clone of this repo and 
   its own credentials, using the Slack account and channel configured for 0.1.0, with @dylrei as 
   Operator. Running the UAT there also verifies those build targets. The UAT follows AUTO "UAT 
   Isolation": the branch `agent/uat/1.0.0/main` stands in for `main`, and no tags are created; 
   the UAT records note each point where a release would be tagged and log the `git tag` command 
   that would have run. In that environment:
   - A trivial (3-feature) "major" release is described, in a Project document the Validation 
     Author prepares as part of the Test Plan and @dylrei approves before the UAT starts. The 
     Project uses the reserved code `UATX`, which no real Project will use (e.g. 
     `998_1_0-UATX.md`). Each trivial Release document names a minimal Validation: a one-step 
     UAT script in which @dylrei confirms the trivial feature is present
   - The major release is broken down into three minor Releases, one per feature
   - The first minor Release reaches and completes the Implementation step, using GitHub to raise 
     and answer at least one question and one proposal, with each step approved by PR approval in 
     GitHub
   - The second feature is added to the first minor Release's document, leaving two minor 
     Releases (features 1 and 2, then feature 3), as in AUTO "Use Case: Incorporating Upstream 
     Changes"
   - Work on the first feature stops while the second feature catches up
   - Once both features have reached and completed Implementation, the first minor Release passes 
     Validation and is completed (`make complete-release`, approval of its `rc` PR, logged tag 
     command, merge to `agent/uat/1.0.0/main`)
   - The minor Release for the third feature runs through Validation and is completed the same 
     way
   - We create an RC for the major release and proceed through Verification and Validation
   - Validation passes
   - `make complete-release` archives the step documents and logs the command that would tag 
     the major release
   - Operator final approval is obtained by approving the major release's `rc` PR
   - Cleanup work is performed (tearing down the staging environment, deleting the trivial 
     release's branches and `agent/uat/1.0.0/main`) and the release is finalized
   - Every UAT PR title starts with `UAT:`. The PRs stay in GitHub history after cleanup, which 
     can delete branches but not PRs
 - 1.0.0's Release Candidate is ready to tag: the UAT above, which is 1.0.0's Validation, has 
   passed

Tagging depends on the UAT, not the other way round. Once the Completion Criteria are met, the UAT 
results are recorded in 1.0.0's Validation document, and Enoch completes 1.0.0 with "Completing a 
Release" (`make complete-release`, then, once a codeowner approves PR #10, the `1.0.0` tag and PR 
#10 merged into `main`).

## "Dogbowl" Sequencing Assumptions
Where possible, sequence work so that the features that accelerate development are built first, 
giving us the opportunity to speed up subsequent development as quickly as possible. Actual 
sequencing will happen during the Plans step, but my assumptions are that high-level sequencing 
might be:
 - Release and Testing "Dogbowl" Sequencing
 - Archive a Release's Step Documents
 - Completing a Release
 - Devcontainer
 - UAT Isolation
 - Enoch
 - Major Release Decomposition
 - Agent Tasking
 - Listener and Dispatch
 - GitHub Interaction Support
 - Approving a Step
 - Build Workflow
 - Usage Check
 - Verification and Validation Templates
 - Use Case: Incorporating Upstream Changes

"Archive a Release's Step Documents" and "Completing a Release" are built in the first minor 
Release (0.2.0), so that 0.1.0 is completed early rather than staying open, with every 1.0.0 
branch stacked on it, through all of 1.0.0. The way `make complete-release` and `make-release` 
log a `git tag` command instead of tagging ("UAT Isolation") is built in 0.2.0 as well. Once "UAT Isolation" is built, every later minor 
Release runs its own Validation under it, so it and Devcontainer come early.


## Intent
Accepted: `020_intent/1_0_0-AUTO.md` (PR #11). An Operator takes a Release from an approved plan to 
completion while agents do each step's work, driven by Tasks and orchestrated by Enoch; the 
Operator answers questions, decides proposals, and approves steps in GitHub and Slack. All 15 AUTO 
features are in scope. Out of scope: PR comments not on a question or proposal, notification 
channels other than Slack, and devcontainer uses beyond `INDEX=0`. The minor Releases share this 
one Intent. Guardrails: only mapped Operators' PR comments are acted on; Enoch merges only 
approved PRs and never pushes to `main`; a UAT never tags or touches `main`; no agent starts above 
95% of plan usage without permission; a Task grants no role; agents stop and report gaps.

## Design Choices
Accepted: `030_design_choices/1_0_0-AUTO.md` (D1-D33, PR #12), one document for all of 1.0.0, 
used as is by each minor Release. Key choices: Python in this repository; the Listener in its own 
container and Dispatch in a devcontainer, sharing a durable file queue of Events; the GitHub 
adapter polls the API and filters to mapped Operators; Dispatch routes Events by one fixed table 
that also picks each session's branch, runs each session in its own worktree, and records it; a 
periodic tick starts one Enoch session, only when there is possibly work; approvals reach agents 
as Listener Events, replacing the in-session PR watch (D9); every Dispatch session goes through 
the Usage Check (D10); devcontainers have their own clone, credentials, and an in-container 
firewall, and headless sessions skip permission prompts; UAT mode comes from the branch name. 
These led to AUTO P48-P51.

## Plans
Accepted: `040_plans/1_0_0-AUTO.md` (T1-T29, PR #13). 1.0.0 is built as five minor Releases, in 
order: 0.2.0 (templates, archiving, logged tags, and `completing-a-release`, then completing 0.1.0 
from a worktree of `agent/0.1.0/rc`, AUTO P52); 0.3.0 (Devcontainer, Usage Check, UAT 
procedures); 0.4.0 (Tasks and Enoch's skills); 0.5.0 (Listener and Dispatch); 0.6.0 (GitHub 
interaction and Approving a Step). 0.2.0's `rc` stacks on `agent/1.0.0/plans`. Main risks: 
whether headless sessions refresh the usage cache, the firewall under Docker on macOS, the first 
real use of `WORKTREE`, and the size of Tranche D.

## Requirements

## Implementation

## Verification

## Release Candidate

## Validation
Mode: User Acceptance Testing (`user-acceptance-testing`). The UAT in the Completion Criteria is 
1.0.0's Validation; its scenario is the Test Plan and Script in 1.0.0's Validation document. 
Each minor Release built after "UAT Isolation" runs its Validation under it, using a trivial 
release (tags 999.0.0 and 998.Y.0) only when its features need one to test, and otherwise testing 
its features directly.

## Release Approval

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: "Completing a Release" is built in 1.0.0 and used to 
  complete 0.1.0. Wording is P2. (Q1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:21)
- Resolved by the Operator in session: 1.0.0's minor Releases are tagged 0.Y.0, starting at 
  0.2.0. Wording is P3. (Q2, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:21)
- Partly resolved by the Operator in session: the staging environment is an isolated test 
  environment run in a devcontainer, which also verifies a Devcontainer build target. Wording is 
  P1. The Slack, GitHub, and Operator details remain in Q3. (Q3, @dylrei :: Enoch 0.1.0 / Claude 
  Opus 5.5 2026-12-15 17:21)
- Resolved by the Operator in session: adding the second feature edits the first minor 
  Release's document, leaving two minor Releases, and exercises "Use Case: Incorporating Upstream 
  Changes". Wording is P4. (Q4, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:21)
- Resolved by the Operator in session: "proceeds to implement" and "on Implement" mean the minor 
  Release reaches and completes the Implementation step. Wording is P4. (Q5, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-15 17:21)
- Resolved by the Operator in session: each minor Release is completed after Validation (Slack 
  approval, `make complete-release`, tag, merge to `main`). Wording is P4. (Q6, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-15 17:21)
- Resolved by the Operator in session: cleanup includes archiving step documents, tearing down 
  the staging environment, and deleting the trivial release's branches. Wording is P5. (Q7, 
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:21)
- Resolved by the Operator in session: features the UAT doesn't exercise directly are tested as 
  a byproduct of using the finished system and checked in Verification. Wording is P6. (Q8, 
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:21)

- Adopted. The UAT criterion now describes its isolated staging environment: a devcontainer started 
  with the Devcontainer build targets, with its own clone, credentials, and Council Repository, 
  which also verifies those targets. (P1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:24)
- Adopted. A Completion Criterion now says 0.1.0 is completed with the "Completing a Release" 
  feature built in 1.0.0. (P2, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:24)
- Adopted. "Included Work" now says 1.0.0's minor Releases are tagged 0.Y.0, starting at 0.2.0. 
  (P3, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:24)
- Adopted. The UAT steps now say the first minor Release reaches and completes Implementation, 
  adding the second feature edits the first minor Release's document (leaving two minor 
  Releases), and each minor Release is completed after Validation. (P4, @dylrei :: Enoch 0.1.0 / 
  Claude Opus 5.5 2026-12-15 17:24)
- Adopted. The cleanup step now lists archiving step documents, tearing down the staging 
  environment, and deleting the trivial release's branches. (P5, @dylrei :: Enoch 0.1.0 / Claude 
  Opus 5.5 2026-12-15 17:24)
- Adopted. The first Completion Criterion now says features the UAT doesn't exercise directly are 
  checked in Verification. (P6, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:24)

- Resolved by the Operator in session: the UAT uses the Slack account and channel configured for 
  0.1.0, runs in this repo on a throwaway branch that holds its results, and @dylrei acts as 
  Operator. Wording is P7; tags and the merge target are Q9. (Q3, @dylrei :: Enoch 0.1.0 / Claude 
  Opus 5.5 2026-12-15 17:26)

- Resolved by the Operator in session, as a general rule: a UAT never tags the repo; its records 
  note where a release would be tagged and log the `git tag` command, without running it. 
  Everything that would merge to `main` merges into a branch `uat-<version>` instead, so merging 
  is tested and cleanup can throw it all away. Wording is P8 here and P36 in 
  `council/projects/council-automation.md`. (Q9, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:32)

- Superseded by P8, which the Operator adopted in its place. (P7, @dylrei :: Enoch 0.1.0 / 
  Claude Opus 5.5 2026-12-15 17:34)
- Adopted. The UAT criterion now uses its own clone of this repo, the Slack account and channel 
  configured for 0.1.0, and @dylrei as Operator, and follows AUTO "UAT Isolation": `uat-1.0.0` 
  stands in for `main`, and tag commands are logged, not run. Completion, cleanup, and the final 
  tagging step say the same. (P8, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:34)
- Resolved by the Operator in session: UAT releases are not actually tagged, so the trivial 
  release's tags can't collide with real ones. Whether its branch names can collide is Q11. 
  (Q10, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:34)

- Resolved by the Operator in session: the UAT's branch names get a "uat-" prefix, so they can't 
  collide with a real Release's branches. Since it applies to every UAT, the wording is P37 in 
  `council/projects/council-automation.md` ("UAT Isolation"). (Q11, @dylrei :: Enoch 0.1.0 / 
  Claude Opus 5.5 2026-12-15 17:38)
- Adopted. "Included Work" now lists "UAT Isolation" under AUTO. (P9, @dylrei :: Enoch 0.1.0 / 
  Claude Opus 5.5 2026-12-15 17:39)
- Adopted. The UAT criterion now names the merge target `agent/uat/1.0.0/main` in place of 
  `uat-1.0.0`, matching AUTO "UAT Isolation". (P10, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:45)
- Adopted P40 in `council/projects/council-automation.md`. "Included Work" now says that 
  `METHODOLOGY.md`'s X.Y.0 minor-Release numbering is tolerated during 1.0.0 until the Agent 
  Tasking test case updates it, and AUTO's (X-1).Y.0 applies where they disagree. (@dylrei :: 
  Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:57)
- Resolved by the Operator in session (grilling): all 15 AUTO features are built in 1.0.0, none
  deferred; "Included Work" now says so. (Q12, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15
  18:19)
- Resolved by the Operator in session (grilling): "Archive a Release's Step Documents" and
  "Completing a Release" are built in the first minor Release (0.2.0), so 0.1.0 is completed early;
  the sequencing list now puts them first, with a note. (Q13, @dylrei :: Enoch 0.1.0 / Claude Opus
  5.5 2026-12-15 18:19)
- Resolved by the Operator in session (grilling): the UAT in the Completion Criteria is 1.0.0's
  Validation, in UAT mode; the "Validation" section now says so. (Q14, @dylrei :: Enoch 0.1.0 /
  Claude Opus 5.5 2026-12-15 18:19)
- Resolved by the Operator in session (grilling): once "UAT Isolation" is built, every later minor
  Release runs its own Validation under it; the sequencing list now puts Devcontainer and UAT
  Isolation early, and the "Validation" section says so. (Q15, @dylrei :: Enoch 0.1.0 / Claude Opus
  5.5 2026-12-15 18:19)
- Resolved by the Operator in session (grilling): the Validation Author prepares the UAT's trivial
  Project document as part of the Test Plan, and @dylrei approves it before the UAT starts; the
  UAT's first step now says so. (Q16, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:19)
- Resolved by the Operator in session (grilling): the UAT's PRs stay in GitHub history, and every
  UAT PR title starts with `UAT:`; the UAT now ends with that step. (Q17, @dylrei :: Enoch 0.1.0 /
  Claude Opus 5.5 2026-12-15 18:19)
- Resolved by the Operator in session (grilling): AUTO's canary rules govern work on 1.0.0 and its
  minor Releases, so a gap becomes a Proposal in AUTO; Goal 2 now says so. (Q18, @dylrei :: Enoch
  0.1.0 / Claude Opus 5.5 2026-12-15 18:19)
- Resolved by the Operator in session (grilling): a completed minor Release's Release Branch merges
  into `main`, bringing 1.0.0's WIP Intent, Design Choices, and Plans documents with it; "Included
  Work" now says so. The general rule is P41 in `council/projects/council-automation.md`. (Q19,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:24)
- Resolved by the Operator in session (grilling): after 0.1.0 is completed, Enoch retargets PR #10
  to `main`, and it stays open until 1.0.0 is completed; "Included Work" now says so. (Q20, @dylrei
  :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:24)
- Resolved by the Operator in session (grilling): the `git tag`-logging way of `make
  complete-release` and `make-release` is built in 0.2.0, with "Completing a Release"; the
  sequencing note now says so. (Q21, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:24)
- Resolved by the Operator in session (grilling): a minor Release validating under "UAT Isolation"
  uses a trivial release only when its features need one, and otherwise tests them directly; the
  "Validation" section now says so. (Q22, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15
  18:24)
- Resolved by the Operator in session (grilling): the UAT's trivial Project uses the reserved code
  `UATX`; the UAT's first step now says so. The general rule is P42 in
  `council/projects/council-automation.md`. (Q23, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-15 18:24)
- Resolved by the Operator in session (grilling): tagging depends on a successful UAT, not the
  reverse. The Completion Criteria now end with 1.0.0's Release Candidate ready to tag once its UAT
  Validation passes; a paragraph after them says the UAT results are then recorded and Enoch
  completes 1.0.0 with "Completing a Release". (Q24, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-15 18:31)
- Resolved by the Operator in session (grilling): each trivial Release document in the UAT names a
  minimal Validation, a one-step UAT script in which @dylrei confirms the trivial feature is
  present; the UAT's first step now says so. (Q25, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-15 18:31)
- Resolved by the Operator in session (grilling): inside the UAT, the logged tag step now comes
  right after the Operator's Slack approval and before cleanup, so the trivial release follows the
  order of "Completing a Release" (approve, tag, then archive and clean up). (Q26, @dylrei :: Enoch
  0.1.0 / Claude Opus 5.5 2026-12-15 18:34)
- Adopted. In the UAT, `make complete-release` now archives the step documents and logs the
  would-be tag command right after the Slack approval, and cleanup no longer lists archiving. This
  corrects Q26, which said archiving follows tagging; the logged tag still comes before branches
  are deleted. (P11, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:44)
- Adopted. Created `council/releases/release-0_2_0.md` (`DRAFT`) for Tranche A of 
  1.0.0's Plans, with its Goals, Included Work, and Completion Criteria. (P12, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-16 00:32)
- Adopted. Created `council/releases/release-0_3_0.md` (`DRAFT`) for Tranche B of 
  1.0.0's Plans, with its Goals, Included Work, and Completion Criteria. (P13, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-16 00:32)
- Adopted. Created `council/releases/release-0_4_0.md` (`DRAFT`) for Tranche C of 
  1.0.0's Plans, with its Goals, Included Work, and Completion Criteria. (P14, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-16 00:32)
- Adopted. Created `council/releases/release-0_5_0.md` (`DRAFT`) for Tranche D of 
  1.0.0's Plans, with its Goals, Included Work, and Completion Criteria. (P15, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-16 00:32)
- Adopted. Created `council/releases/release-0_6_0.md` (`DRAFT`) for Tranche E of 
  1.0.0's Plans, with its Goals, Included Work, and Completion Criteria. (P16, @dylrei :: Enoch 
  0.1.0 / Claude Opus 5.5 2026-12-16 00:32)
- Adopted. In Plans for AUTO in 1.0.0, "Risks" now says completing 0.1.0 from a worktree (`T4`)
  commits and tags a real Release Branch with no test-repository run first, as a one-time Dogbowl
  exception (Release 0.2.0, "Validation"), and that `make complete-release` changes nothing if a
  precondition fails; Tranche A's "Done when" no longer includes UAT-form tag logging, which
  Tranche B's now has the UAT procedures check. (P17, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5
  2026-12-16 00:49)
- Decided by the Operator in session, with AUTO P74: final approval is given by approving a
  Release's `rc` PR, not via Slack. "Completion Criteria" and the text after them now say so, for
  the UAT's trivial releases and for 1.0.0 itself (PR #10). (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:53)

## Future
