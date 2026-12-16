---
name: release-0_2_0
tag: 0.2.0
status: REVIEW
description: >-
  The plan file for Release 0.2.0, a minor Release of 1.0.0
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

From Tranche A of `council/artifacts/040_plans/1_0_0-AUTO.md`. 
Its `agent/0.2.0/rc` stacks on `agent/1.0.0/plans`.

## Completion Criteria (Definition of "Done")
 - Release 0.1.0 is completed with `completing-a-release`, from a worktree of `agent/0.1.0/rc`, 
   with its step documents archived, as the skill's first use and as 0.2.0's Validation

## Intent

## Design Choices

## Plans

## Requirements

## Implementation

## Verification

## Release Candidate

## Validation
Mode: User Acceptance Testing (`user-acceptance-testing`), not under UAT Isolation. As a one-time 
Dogbowl exception, the Validation completes and tags a real Release Branch rather than a throwaway 
one: Enoch completes `agent/0.1.0/rc` with the tooling at `0.2.0-rc.<n>` (from a worktree, AUTO 
"Completing a Release"), creating and pushing the real `0.1.0` tag, and @dylrei confirms the 
result. No test repository is used. `T3`'s tag logging on a UAT-form branch is checked in 0.3.0, 
whose UAT procedures (`T10`) first use UAT-form branches.

## Release Approval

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
