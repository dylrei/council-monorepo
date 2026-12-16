---
name: council-methodology
code: METHOD
status: REVIEW
description: >-
  This is the project for building out features and functionality for the Council Methodology
---
# Council Methodology

## Overview

## Features Needed

## Features In Progress

## Features Built

## Open Questions

## Proposals

## Discussion
- Adopted. "Features Needed" now has "Archive a Release's Step Documents", added to
  `make complete-release`, planned for Release 0.1.1 (the Operator first chose 0.1.0, then
  moved it to 0.1.1 in the same session). The step-document statuses for `council/releases/released/**`
  are in `FRAMEWORK.md` "Status" and the frontmatter validation. (P4, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 09:19)
- Moved by the Operator in session: the feature "Archive a Release's Step Documents" now belongs to
  the AUTO project (`council/projects/council-automation.md`), and is no longer planned for Release
  0.1.1. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:52)
- Obsolete. `METHODOLOGY.md` now defines the events for every status agents set: a step document
  becomes WIP when its PR is Accepted (seen by the Author's watch, `commit-and-push`), a Release
  becomes WIP when an Operator finalizes it (Enoch), TESTING when Verification is Accepted
  (`verify-design-choices`), and RELEASED and COMPLETED when the Release is tagged (`make
  complete-release`). (P2, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:54)
- Obsolete. Release 0.1.0 defined and built the Process for Completing a Release (METHOD Design
  Choices D1-D7, `make complete-release`, and the `release-approval` skill); the agent that obtains
  the Confirmation does the write-back. (P3, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 15:54)
- Moved by the Operator in session: P1 (templates for the Verification and Validation documents) is
  now P31 in the AUTO project (`council/projects/council-automation.md`). (P1, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 16:03)
- Resolved by the Operator in session: the two remaining features, "Process for Completing a
  Release" and "Process for Approving a Step", become objectives of the AUTO project; proposing
  them there is P32 in `council/projects/council-automation.md`. (Q1, @dylrei :: Jefferson 0.1.0 /
  Claude Opus 5.5 2026-12-15 16:03)
- Moved by the Operator in session (P32 in `council/projects/council-automation.md`): "Process for
  Completing a Release" and "Process for Approving a Step" are now the AUTO features "Completing a
  Release" and "Approving a Step". (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:04)

## Future
