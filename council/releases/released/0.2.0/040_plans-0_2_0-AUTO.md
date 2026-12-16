---
name: 0_2_0-AUTO
status: COMPLETED
project: AUTO
release: 0.2.0
description: >-
  Plans for AUTO in Release 0.2.0, the first minor Release of 1.0.0
---
# Plans for AUTO in 0.2.0

## Context
Responds to the Accepted Design Choices `030_design_choices/0_2_0-AUTO.md` (D1-D6), which refer 
to the Accepted Design Choices for AUTO in 1.0.0 (`030_design_choices/1_0_0-AUTO.md`) for 
whatever does not change. This plan delivers the tooling to complete a Release: the four AUTO 
features in Release 0.2.0's "Included Work". Using it to complete Release 0.1.0 is 0.2.0's 
Validation, and is not a ticket here.

Release 0.2.0 is the first minor Release of 1.0.0. This document refers to the Accepted Plans for 
AUTO in 1.0.0 (`040_plans/1_0_0-AUTO.md`) for whatever does not change (`METHODOLOGY.md` 
"Intent"), and records below how 0.2.0's Design Choices change Tranche A of those Plans.

### Evaluation of the 1.0.0 Plans
0.2.0's scope is Tranche A of the 1.0.0 Plans (1.0.0 `T1`-`T4`). Tickets in this document are 
numbered on their own; "1.0.0 `T<n>`" names a ticket of the 1.0.0 Plans.
 - **Used as they are:** 1.0.0 `T1` (now `T1`, with D6's `name`), 1.0.0 `T2` (now `T3`), and 
   1.0.0 `T3` (now `T4`). Tranche A's reason for its place in the sequence (complete 0.1.0 
   early, so 1.0.0's branches do not stack on an open Release) holds unchanged, as does the 1.0.0 
   Plans' risk about completing a real Release Branch from a worktree.
 - **Split:** 1.0.0 `T4` combined the `WORKTREE` option with Enoch's skill. 0.2.0's Design 
   Choices settle each part separately (D5 for the option; D2-D4 for the procedure), and each is 
   verifiable on its own: the option on a test repository, the skill only with Operator actions. 
   They are now `T5` and `T6`.
 - **Added:** D1 (the completion accepts `ACTIVE`, 0.1.0's pre-P8 name for `WIP`) is new in 0.2.0 
   and becomes `T2`. It is temporary (Design Choices Future), so it stays its own ticket.
 - **Not in play:** Tranches B-E of the 1.0.0 Plans (Releases 0.3.0-0.6.0), including checking 
   `T4`'s tag logging on a UAT-form branch, which moves to 0.3.0 (Release 0.2.0, "Validation").

## Tickets
### T1: Verification and Validation templates
- **Delivers:** `090_verification/.template.md` and `100_validation/.template.md`, following the 
  Intent-through-Implementation templates: `name`, `project` (Verification only), and `release` 
  in the frontmatter, with `name` as `<release-tag-with-underscores>-<project-code>` for 
  Verification and `<release-tag-with-underscores>` for Validation, matching the file names; the 
  project and release in the title; the sections `verify-design-choices` and 
  `user-acceptance-testing` write; then the Annotation Sections. `make check` passes on copies 
  filled in for a sample Release.
- **Decisions:** AUTO "Verification and Validation Templates", `AUTO D6`
- **Blocked by:** None
- **Estimate:** less than 1 session

### T2: The completion accepts pre-P8 `ACTIVE`
- **Delivers:** `make complete-release`'s `step-documents-active` check passes a step document 
  whose status is `WIP` or `ACTIVE`, and fails any other status; the completion sets either to 
  `COMPLETED`. Verifiable on a test repository.
- **Decisions:** `AUTO D1`
- **Blocked by:** None
- **Estimate:** less than 1 session

### T3: Archive a Release's step documents
- **Delivers:** `make complete-release` moves each step document of the Release with `git mv` to 
  `council/releases/released/<release-tag>/<step-folder>-<file>` after setting it `COMPLETED` and 
  before committing, without changing its content. The move is part of the one commit and is 
  undone with everything else if a later action fails. The working copy stays in 
  `010_releases/`. Verifiable on a test repository.
- **Decisions:** AUTO "Archive a Release's Step Documents"
- **Blocked by:** None
- **Estimate:** 1 session

### T4: Tag logging on UAT-form branches
- **Delivers:** when the branch at the completion's root is in the UAT form 
  (`agent/uat/<release-tag>/<name>`), `make complete-release` logs the `git tag` command it would 
  have run instead of tagging, and the `make-release` skill does the same for release-candidate 
  tags. Off the UAT form, both tag as usual. There is no flag or environment variable for it. 
  Verifiable on a test repository; the check on a real UAT-form branch is in 0.3.0.
- **Decisions:** AUTO "UAT Isolation", `AUTO D17` (1.0.0)
- **Blocked by:** None
- **Estimate:** 1 session

### T5: `WORKTREE` makes the worktree the completion's root
- **Delivers:** `make complete-release TAG=<release-tag> WORKTREE=<path>` uses `<path>` as the 
  repository root for every check (including `working-tree-clean` and `on-rc-branch`) and every 
  action (archive, statuses, write-back, commit, tag), leaving the commit and tag on the 
  worktree's Release Branch. A further check fails, changing nothing, unless `<path>` is a 
  worktree of the same repository as the current checkout. Only the code comes from the current 
  checkout. It does not create or remove worktrees. Without `WORKTREE`, the root is the current 
  checkout, as today. Verifiable on a test repository and a worktree of it.
- **Decisions:** `AUTO D5`, `AUTO D2`
- **Blocked by:** None
- **Estimate:** 1 session

### T6: Enoch's `completing-a-release` skill
- **Delivers:** a skill under `council/repos/council/agent-skills/` with which Enoch completes a 
  Release end to end, working out where the Release stands from branches, PRs, and statuses: 
  asks the Operator to create a worktree of the Release Branch at `.worktrees/`; once Validation 
  is Accepted, squash-merges each step branch into its parent from `validation` up to the 
  Release Branch, pushing each parent, without new PRs; obtains approval with 
  `release-approval`; runs `make complete-release TAG=<release-tag> WORKTREE=<path>`; pushes the 
  Release Branch and tag; merges the Release Branch into `main` once a codeowner approves; 
  retargets each open PR whose base was that Release Branch to `main` and merges `main` into its 
  head, resolving conflicts on the archived step documents in `main`'s favor; and asks the 
  Operator to remove the worktree. Enoch's `PROFILE.md` maps the skill to its request.
- **Decisions:** AUTO "Completing a Release", `AUTO D2`, `AUTO D3`, `AUTO D4`, `AUTO D18` and 
  `AUTO D24` (1.0.0)
- **Blocked by:** `T2`, `T3`, `T4`, `T5`
- **Estimate:** 1 session; Operator creates and removes the worktree, approves in Slack, and 
  approves the merge PR

## Tranches and Sequence
### Tranche A: The completion tooling
- **Tickets:** `T1`, `T2`, `T3`, `T4`, `T5`
- **Done when:** the templates pass `make check` when filled in, and on a test repository, 
  `make complete-release` completes a Release whose step documents are `ACTIVE` or `WIP`, archives 
  them, logs instead of tagging on a UAT-form branch, and with `WORKTREE` runs entirely in a 
  worktree of the same repository and refuses any other path.
- **Why this order:** `T1` comes first: it is the smallest and 0.2.0's own Verification and 
  Validation need it. `T2`-`T5` do not gate each other, but all four change the completion, so 
  they are done one after another to keep each change small.

### Tranche B: Enoch's skill
- **Tickets:** `T6`
- **Done when:** the skill describes every step of completing a Release, and Enoch's 
  `PROFILE.md` maps it to its request. Its first use, completing 0.1.0, is 0.2.0's Validation.
- **Why this order:** the skill runs `make complete-release` with everything Tranche A adds.

## Dependencies
- Operator actions: creating the worktree of `agent/0.1.0/rc` at `.worktrees/` before the 
  completion and removing it after the push (`T6`, `AUTO D2`); the Slack approval and the 
  codeowner approval of the merge into `main` (`T6`).
- After 0.1.0 is completed, Enoch retargets PR #10 to `main` and merges `main` into 
  `agent/1.0.0/rc` (`T6`, `AUTO D4`).
- `council/ROLES.md` "Enoch Roles" already lets Enoch push the squash merges and the merge of 
  `main` into a retargeted PR's head (AUTO P59, applied).
- External services: the Council GitHub App and the Slack app and channel configured for 0.1.0.

## Risks
- Completing 0.1.0 from a worktree is the first use of `WORKTREE` and of the skill, on a real 
  Release Branch with no test-repository run of the skill first (Release 0.2.0, "Validation"). A 
  bad commit or tag would land on `agent/0.1.0/rc`, and tags are not moved or deleted; 
  `make complete-release` checks its preconditions and changes nothing if any fail.
- 0.1.0's own state is checked only when the skill runs: its Validation must be Accepted and its 
  working copy `TESTING` before the completion can pass.
- As a canary, each step may find gaps that become AUTO Proposals and change `T6`.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the ticket breakdown, blocking edges, and tranches were 
  approved as proposed, with 1.0.0 `T4` split into `T5` and `T6` and D1 as its own ticket 
  (`T2`). (@dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 08:30)

## Future
