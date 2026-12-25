---
name: release-0_4_0
tag: 0.4.0
status: WIP
description: >-
  The working copy for Release 0.4.0, a minor Release of 1.0.0
---

# Release 0.4.0

## Goals
1. Drive agents with Tasks, and give Enoch the skills to start a Release, advance its Tasks, and 
   act on a step's approval
2. Start agents on their Tasks without the Operator starting each session
3. Serve as a canary under AUTO's canary rules ("Development 'Canary' Context"), as a minor 
   Release of 1.0.0

## Included Work
### AUTO
 - "Agent Tasking", with its first test case (`T11`-`T14`, changed by P77): open Tasks in a SQLite 
   database on a shared volume, reached through `council-task`, and completed Tasks exported to the 
   repository at the end of each step and of the Release. A UAT has its own database, which 
   `uat-cleanup` removes
 - "Listener and Dispatch", a minimal Dispatch only (part of `T21`): it watches for Tasks that wait 
   for an agent and starts that agent through the launcher, one session at a time
 - "Usage Check" with no terminal (part of `T23`, changed): Dispatch starts nothing above 95%, or when 
   the usage cache is missing or more than 5 hours old, and shows why
 - "Enoch" and "Build Workflow" (`T15`, `T16`)
 - "Approving a Step", Enoch's part (`T17`), changed by "Workflow Streamlining": Enoch creates the 
   next step's branch after the PR carrying the `WIP` commit is approved, and sets `WIP` back to 
   `REVIEW` when changes are requested
 - "Workflow Streamlining"
 - "Completing a Release": `make complete-release` makes only the completion commit, and the release 
   tag is created after the `rc` PR is approved
 - Fixes from 0.3.0's Validation, built first: "Devcontainer" initializes the clone's submodules 
   (P69) and keeps allowlisted hosts reachable when their addresses change (P70), and "Usage Check" 
   takes a test cache for one command (P73). `make` targets say when `docker` is missing (P75), 
   the devcontainer image includes `vim` (P78), and text copied in a devcontainer session reaches the 
   host's clipboard, by an easy fix or a small `make` target (P79)

From Tranche C of `council/artifacts/040_plans/1_0_0-AUTO.md`, and parts of `T21` and `T23` from Tranche D. 
Its `agent/0.4.0/rc` stacks on `agent/1.0.0/plans`.

Baseline assumption: 0.4.0 uses 1.0.0's Intent and Design Choices, referring to them and recording 
where it departs from them, starting with replacing 1.0.0 AUTO D9 ("Workflow Streamlining") 
and changing D11 (P74, P67) and D15 and D19 (P77). 
`T28`'s automation stays in 0.6.0, built on the replaced D9.

## Completion Criteria (Definition of "Done")
 - The Agent Tasking first test case runs end to end, with Dispatch starting the Task's author
 - Dispatch starts nothing, and shows why, above 95% of plan usage and when the usage cache is missing 
   or more than 5 hours old
 - Open Tasks cause no commits, and each completed Task is in the repository once
 - Enoch, from a terminal, starts a Release, advances its Tasks, and creates the next step's branch 
   and Tasks after an approval
 - A step is closed with the Author setting `WIP`, writing the working-copy summary, and pushing 
   before the PR is approved; after the approval, Enoch creates the next step's branch
 - A session in a devcontainer has the external skills its `PROFILE.md` names
 - `vim` opens a file in a devcontainer shell
 - Text copied in a devcontainer session can be pasted on the host, twice in a row
 - An allowlisted host whose addresses change after the container starts stays reachable, and a host 
   not on the allowlist stays blocked
 - `COUNCIL_USAGE_CACHE=<path> make enoch` reads that cache in a devcontainer, whatever other 
   sessions are running
 - `make complete-release` creates no tag, and 0.4.0's own tag is created after its `rc` PR is 
   approved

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
- Decided by the Operator in session, with AUTO P74: "Included Work" adds the `make complete-release`
  change, and "Completion Criteria" a check of it. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:53)
- Decided by the Operator in session: "Included Work" and "Completion Criteria" add AUTO P69, P70, and
  P73, built first. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Decided by the Operator in session: "Goals", "Included Work", and "Completion Criteria" add AUTO P75
  and P77 and a minimal Dispatch, moved from Release 0.5.0. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Resolved by the Operator in session, as recommended, with an age limit of 5 hours: with no terminal,
  Dispatch starts nothing above 95% until the window resets, or with an older cache until an
  interactive session refreshes it. "Included Work" and "Completion Criteria" say so. A missing cache
  is treated as an old one. (Q1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:19)
- Decided by the Operator in session: "Included Work" and "Completion Criteria" add AUTO P78 (`vim`).
  "Included Work" also says that `uat-cleanup` removes a UAT's Task database, as P77 decided. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:21)
- Decided by the Operator in session: "Included Work" and "Completion Criteria" add AUTO P79 (copying
  out of a devcontainer), kept small. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:24)
- Finalized by the Operator in session, as one Release: the devcontainer fixes are built first in it
  rather than split into their own Release. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:28)

## Future
