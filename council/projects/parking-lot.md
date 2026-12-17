---
name: parking-lot
code: PARK
owner: enoch
reviewers:
  - hamilton
  - rosalind
status: REVIEW
description: >-
  Define and park scope that is not yet ready to be incorporated into other Projects
---
# Parking Lot

## Overview
Defines and parks scope that the Council is not ready to incorporate yet. Scope parked here is 
defined well enough to be picked up later, but is not planned into a Release while it stays 
here.

## How Work Leaves PARK
 - PARK is a scratchpad that stays outside the build process. No Release plans or queues work 
   from PARK, and Release documents do not refer to it.
 - Scope stays in PARK until it is well described: its Open Questions resolved and its Proposals 
   settled.
 - A Process Fix MAY be applied directly once adopted, without moving to an active Project or 
   being queued for a Release. A Process Fix changes only how Council Agents and Operators work: 
   agent profiles, Council skills, `COUNCIL.md`, `AGENTS.md`, `council/ROLES.md`, 
   `METHODOLOGY.md`, `FRAMEWORK.md`, templates, agent settings files, and the `Makefile` targets 
   that start agents. It does not change a Project's features, code under `src/` or its tests, 
   or the decisions in a Release's `WIP` step documents. The Operator names the branch it is 
   applied on (e.g. the open major release's `plans` branch, which the next Release stacks on). 
   Whoever holds the Author Role on each file applies it, and the Operator applies changes to 
   grants. When it is applied, PARK records in Discussion the commit and branch, and the 
   proposal leaves Proposals. Scope that is not a Process Fix leaves PARK as the bullets below 
   say.
 - Well-described scope is moved, not copied, to an active Project, where it replaces or revises 
   that Project's features as needed. PARK keeps a Discussion entry saying where it went, and the 
   moved text leaves PARK.
 - Queuing the moved scope for a Release is a separate, later step, taken from the active Project 
   and proposed there (or in the Release document) rather than made directly.
 - When the scope changes decisions in a major release's Accepted documents that are already 
   `WIP`, the minor Release that picks it up records the change in its own Intent, Design Choices, 
   and Plans, which refer to the major release's documents (AUTO P57); the major release's 
   documents are not reopened.
 - The target Release is the one that builds what the scope depends on or changes, so that nothing 
   is built in the old form only to be reworked.

## Features Needed
### Cost/Effort/Model Optimization
#### Key Assumption
Certain steps may benefit from more powerful models or higher levels of effort, but others may 
produce just-as-good results with cheaper models or lower levels of effort. We should have an 
ongoing process for assessing best-fit of models and levels of effort with step work. Historic 
results represent a point of reference that Operator(s) considered acceptable, therefore we 
should leverage that in our assessment work.

#### Project Scope:
 - Devise a way of configuring model and level of effort per-step
 - As a starting default, configure each step to use Claude Opus 5.5
 - Configure what models are acceptable alternatives
 - Devise a feature that replay historic work using different models and compares outcomes
 - Develop a skill to periodically review model configurations and recommend changes, where 
   supported by testing data

## Features In Progress

## Features Built

## Open Questions

## Proposals
- **P10** Have Enoch create a Release's `rc` and `intent` branches when an Operator starts the 
  Release. `METHODOLOGY.md` ("Release") says "The `rc` and `intent` branches are created by a 
  Council Operator", but Enoch already holds the grant to create them (`council/ROLES.md`, "Enoch 
  Roles"), already sets the Release to `WIP` when an Operator finalizes it, and created both for 
  0.3.0 at @dylrei's request (and `rc` for 0.2.0 and 1.0.0). AUTO ("Approving a Step", Changes 
  Required) plans this for a `start-release` skill not yet built; this brings the rule forward as 
  a Process Fix. Proposed change to `METHODOLOGY.md`, "Release", replacing that sentence:
  ```markdown
  The `rc` and `intent` branches are created by Enoch when a Council Operator finalizes the 
  Release and copies its plan to `010_releases/`: Enoch sets the Release to `WIP`, creates 
  `agent/<release-tag>/rc` from its base (`main`, or, for a minor Release, its major release's 
  `plans` branch), commits the plan and working copy there, opens the Release Branch's PR into 
  that base, and creates `agent/<release-tag>/intent` from the Release Branch.
  ```
  and to Enoch's `PROFILE.md`, "Role and Scope of Work": "starts Releases (creating the `rc` and 
  `intent` branches)". Not covered: whether Enoch also opens the Intent step's PR, which today 
  the Intent Author opens with `commit-and-push`. (Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 15:14)

## Discussion
- Resolved by the Operator in session: until Enoch signals acceptance (0.4.0 or later), the signal
  is an Operator's statement in a CLI session. Any Operator may signal acceptance; only the PR
  approval requires the step's Approver. (Q1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16
  10:43)
- Resolved by the Operator in session: before acceptance is signaled, the step documents have no
  Open Questions or open Proposals, `make check` and `make test` pass, and the PR description is
  final. (Q2, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 10:43)
- Resolved by content update. Lines 26-27 say `WIP` signals that the step is "completed"; the
  step's documents are still Accepted only when a codeowner approves the PR (line 33). (Q3,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 10:43)
- Resolved by the Operator in session: "Project document" on line 28 means the Release working
  copy, whose summary of the step the Author writes. (Q4, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 10:43)
- Resolved by the Operator in session: until Tasks exist, the Operator tells Enoch the PR's status
  (approved, or changes requested) by hand. (Q5, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 10:43)
- Resolved by the Operator in session: Enoch is to be the primary agent handling PR events and
  orchestrating follow-on work, so Enoch, not the Author, sets the conditions that confine work to
  the step it intends to happen next, including setting `WIP` back to `REVIEW`; agents do not add
  or change branches on their own. (Q6, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 10:43)
- Resolved by the Operator in session: this work replaces or decomposes `start-step`, so the
  choices `start-step` makes now (who creates the branch, its preconditions) do not bind it. (Q7,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 10:43)
- Resolved by the Operator in session: in a step with no Author (e.g. Verification), Enoch acts as
  its Author in this sequence. (Q8, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 10:43)
- Resolved by content update. Line 23 completes and reviews the work for all Projects in the step
  before acceptance is signaled, so there is one signal for the step. (Q9, @dylrei :: Enoch 0.1.0
  / Claude Opus 5.5 2026-12-16 10:43)
- Resolved by the Operator in session: this sequence is meant to supersede P1 once P1 no longer
  captures changes still wanted; P1 stays in Proposals until then. (Q10, @dylrei :: Enoch 0.1.0 /
  Claude Opus 5.5 2026-12-16 10:43)
- Resolved by the Operator in session: strategy A. The minor Release that picks this up records 
  in its own Design Choices and Plans that 1.0.0 AUTO D9 is replaced and `T28` changed, leaving 
  1.0.0's documents as they are; the target is Release 0.4.0, which builds `T17` and Tasks. 
  Queuing it is P2. (Q11, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 10:56)
- Adopted. The new "How Work Leaves PARK" section says PARK stays outside the build process; scope
  stays until well described, then is moved, not copied, to an active Project; queuing it for a
  Release is a later step proposed from that Project; a minor Release records changes to a major
  release's `WIP` decisions in its own documents; and the target Release is the one that builds
  what the scope depends on or changes. (P3, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16
  11:00)
- Adopted. The new "Destination" subsection under "Workflow Streamlining" says that once it is
  well described, the feature moves to AUTO, replacing or revising "Approving a Step", and is
  queued from there for Release 0.4.0, with the changes to 0.4.0's "Included Work", Goal 2, and
  "Completion Criteria" to be proposed from AUTO; `T28`'s automation stays in 0.6.0. (P2, @dylrei
  :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 11:03)
- Closed as superseded by the Operator in session. The "Workflow Streamlining" sequence pushes
  `WIP` and the working-copy summary before the approval, so nothing is carried locally after it:
  items 1-3, 5, and 6 no longer apply, and item 4 (no push to an approved step's branch) is
  replaced by Enoch confirming that the approval covers the PR's current head commit before
  creating the next step's branch ("Changes Required"). (P1, @dylrei :: Enoch 0.1.0 / Claude
  Opus 5.5 2026-12-16 11:22)
- Moved at the Operator's request in session: "Workflow Streamlining" is now in AUTO
  (`council/projects/council-automation.md`), after "Approving a Step", with its principles,
  sequence, and changes required. Its "Destination" became AUTO P64, which proposes queuing it for
  Release 0.4.0. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 11:23)
- Adopted by the Operator in session, with its two open points settled: existing Validation
  documents keep their names (`100_validation/0_1_0.md`, and 0.2.0's `0_2_0.md`, created from the
  current template), and the change is queued for Release 0.3.0. Moved to AUTO as "Validation
  Document Names"; queuing it is AUTO P65. (P5, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 13:20)
- Adopted by the Operator in session and applied by the Operator on `agent/1.0.0/plans`, outside a
  Release step, as a one-time exception to "How Work Leaves PARK". `.claude/hamilton-settings.json`,
  `.claude/rosalind-settings.json`, and `.claude/jefferson-settings.json` each deny
  `scripts/agent-gh pr merge`, and the `Makefile` passes each with `--settings`, as `enoch` already
  passes `.claude/enoch-settings.json`, which allows merging. Agent settings files are tracked in
  git. A checkout that switches to a branch without them leaves them behind as untracked files,
  since agent sandboxes block writes to them, and the switch back then fails until they are
  deleted; they reach `rc` and `main` only when Release 1.0.0 is completed. (P7, @dylrei :: Enoch
  0.1.0 / Claude Opus 5.5 2026-12-16 14:24)
- Adopted by the Operator in session. `start-step` step 2 is to read `git switch --no-track -c
  agent/<release-tag>/<step> origin/agent/<release-tag>/<parent>`. Enoch holds only the Read Role
  on `council/repos/council/agent-skills/`, so Jefferson or the Operator applies it; P6 stays in
  Proposals until then. (P6, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 14:30)
- Adopted by the Operator in session. Applied by Enoch to AUTO ("Major Release Decomposition",
  "Completing a Release") and to the stacking lines of the 0.3.0 to 0.6.0 plans in
  `council/releases/`, each of whose `rc` now stacks on `agent/1.0.0/plans`. `METHODOLOGY.md`
  ("Release") and `completing-a-release` steps 7 and 8 are outside Enoch's roles, so Jefferson or
  the Operator applies them; P8 stays in Proposals until then. (P8, @dylrei :: Enoch 0.1.0 /
  Claude Opus 5.5 2026-12-16 14:36)
- Applied by Jefferson in `4eee58b` on `agent/1.0.0/plans`: `start-step` step 2 now reads
  `git switch --no-track -c ...`. Removed from Proposals. (P6, @dylrei :: Enoch 0.1.0 / Claude
  Opus 5.5 2026-12-16 14:53)
- Applied by Jefferson in `4eee58b` on `agent/1.0.0/plans`: `METHODOLOGY.md` "Release" stacks
  every minor Release's `rc` on its major release's `plans` and merges it back there, and
  `completing-a-release` steps 4, 7, and 8 and "UAT Form" merge a Release Branch into its parent.
  With Enoch's changes to AUTO and the 0.3.0 to 0.6.0 plans, P8 is fully applied. Removed from
  Proposals. (P8, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 14:53)
- Adopted by the Operator in session, with these answers: (1) Hamilton runs the final whole-branch
  review only when every ticket has a `complete` line in the ledger; with a ticket blocked on an
  Open Question, it finishes the tickets that do not depend on it, commits and pushes, tells the
  Operator which tickets wait on which question, and stops. (2) The second bullet is kept only for
  a final review that ran early at the Operator's request. (3) An approval of the acceptance PR
  while any ticket is blocked does not Accept the step: Hamilton keeps `REVIEW`, does not set
  `WIP` or run `make-release`, finishes the tickets and the final review, and tells the Operator
  the PR needs approval on its new head. Because GitHub keeps an approval after later pushes, the
  `commit-and-push` watch counts an approval only when it was given on the PR's current head (the
  review's `commit` in `latestReviews`), not from `reviewDecision` alone. (4) Applied directly on
  `agent/1.0.0/plans`, before 0.3.0's Implementation step, by Jefferson in Hamilton's
  `PROFILE.md` and `commit-and-push`; P4 stays in Proposals until then. AUTO "Approving a Step"
  now carries (3) forward. (P4, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 14:59)
- Applied by Jefferson in `5988840` on `agent/1.0.0/plans`, in Hamilton's `PROFILE.md` and
  `commit-and-push` "Watching for Approval". The Operator accepted in session one substitution:
  `gh pr view` leaves each review's `commit` in `latestReviews` empty, so the watch reads the
  approving review's `commit_id` from the reviews API (`scripts/agent-gh api
  repos/<owner>/<repo>/pulls/<number>/reviews`) and compares it to `headRefOid`; the rule is
  unchanged. Removed from Proposals. (P4, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16
  15:10)
- Adopted by the Operator in session. "How Work Leaves PARK" has a new bullet: an adopted Process
  Fix, which changes only how Council Agents and Operators work, MAY be applied directly, without
  moving to an active Project or a Release, on the branch the Operator names, by whoever holds the
  Author Role on each file (the Operator for grants); PARK records the commit and branch. P4, P6,
  and P7 were applied this way as exceptions before the rule existed. Removed from Proposals. (P9,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 15:10)
- Adopted by the Operator in session, as a Process Fix applied on `agent/0.3.0/rc`. Enoch holds
  only the Read Role on `METHODOLOGY.md` and its own `PROFILE.md`, so Jefferson applies it; P10
  stays in Proposals until then. (P10, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-17
  09:00)

## Future
