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
- **P4** Hold the Implementation step's final whole-branch review until every ticket is done. In 
  0.2.0 AUTO, Hamilton ran it while `T1` and `T6` were blocked on an Open Question, because the 
  overlay's "continue with tasks that do not depend on it" leads straight into the review once 
  the last unblocked ticket is done, so the review covered only part of the branch 
  (`6ae99f9..0594c11`) and the blocked tickets' edits would get none. Proposed change to 
  `council/repos/council/agents/hamilton/PROFILE.md`, "Implementation (Author)" → 
  `superpowers:executing-plans`, after the bullet "When the Requirements document settles a 
  conflict...":
  ```markdown
     - Run the final whole-branch review only when every ticket has a `complete` line in the 
       ledger. If a ticket is blocked on an Open Question, finish every ticket that does not depend 
       on it, commit and push, tell the Operator which tickets wait on which question, and stop 
       there. Do not run the final review yet.
     - A final review that has already run on part of the branch stands. When the remaining tickets 
       are done, a second final review covers only the commits after the first review's range. It 
       is recorded under its own heading in the Implementation document, with its own fix pass, 
       rulings, and deferred minors.
  ```
  Not covered: whether an Operator approval of the acceptance PR while tickets are still blocked 
  (as PR #19 was) changes this. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 12:04)
- **P5** Validation documents have a `name` in the form `<release-tag-with-underscores>-validation` 
  (e.g. `0_1_0-validation`). Today the Validation template uses `name: 
  "<release-tag-with-underscores>"` (0.2.0 AUTO D6), and the quotes are required: unquoted, a 
  filled-in `name: 9_8_7` reads in YAML as the integer 987, and 
  `test_r3_filled_in_copies_pass_the_frontmatter_validation` fails (0.2.0 AUTO Implementation, T1 
  ruling). With the `-validation` suffix, every `name` is a 
  string without quotes, and it reads the same way as the other step documents' 
  `<release-tag-with-underscores>-<project-code>`. Proposed changes:
  - `council/artifacts/100_validation/.template.md`: `name: <release-tag-with-underscores>-validation`
  - Validation document file names: `<release-tag-with-underscores>-validation.md`, so that each 
    `name` still matches its file name (the rationale of 0.2.0 AUTO D6)
  - the tests that fill in the template (`src/council_monorepo/tests/auto/test_t1_templates.py`, 
    R2 and R3) and any rule or text that names a Validation file `<release-tag-with-underscores>.md`

  Not covered: whether existing Validation documents (`100_validation/0_1_0.md`, archived by 
  0.1.0's completion) are renamed or keep their names; and which Release picks this up, recording 
  the change to 0.2.0 AUTO D6 in its own Design Choices ("How Work Leaves PARK"). (Rosalind 0.1.0 / 
  Claude Opus 5.5 2026-12-16 13:05)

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

## Future
