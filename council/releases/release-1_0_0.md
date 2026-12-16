---
name: release-1_0_0
tag: 1.0.0
status: REVIEW
description: >-
  The plan file for Release 1.0.0
---

# Release 1.0.0

## Goals
1. To automate work and streamline agent-operator interactions (AUTO)
2. To serve as a "canary" project to discover gaps and opportunities for improvement in the 
   Council Methodology / Framework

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

1.0.0 is decomposed into minor Releases tagged 0.Y.0, starting at 0.2.0.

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
   - A trivial (3-feature) "major" release is described
   - The major release is broken down into three minor Releases, one per feature
   - The first minor Release reaches and completes the Implementation step, using GitHub to raise 
     and answer at least one question and one proposal, with each step approved by PR approval in 
     GitHub
   - The second feature is added to the first minor Release's document, leaving two minor 
     Releases (features 1 and 2, then feature 3), as in AUTO "Use Case: Incorporating Upstream 
     Changes"
   - Work on the first feature stops while the second feature catches up
   - Once both features have reached and completed Implementation, the first minor Release passes 
     Validation and is completed (Slack approval, `make complete-release`, logged tag command, 
     merge to `agent/uat/1.0.0/main`)
   - The minor Release for the third feature runs through Validation and is completed the same 
     way
   - We create an RC for the major release and proceed through Verification and Validation
   - Validation passes
   - Operator final approval is obtained via Slack
   - Cleanup work is performed (archiving step documents, tearing down the staging environment, 
     deleting the trivial release's branches and `agent/uat/1.0.0/main`) and the release is 
     finalized
   - The command that would tag the major release is logged

## "Dogbowl" Sequencing Assumptions
Where possible, sequence work so that the features that accelerate development are built first, 
giving us the opportunity to speed up subsequent development as quickly as possible. Actual 
sequencing will happen during the Plans step, but my assumptions are that high-level sequencing 
might be:
 - Release and Testing "Dogbowl" Sequencing
 - Devcontainer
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
 - Archive a Release's Step Documents
 - Completing a Release


## Intent

## Design Choices

## Plans

## Requirements

## Implementation

## Verification

## Release Candidate

## Validation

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

## Future
