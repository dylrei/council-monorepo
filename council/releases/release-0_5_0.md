---
name: release-0_5_0
tag: 0.5.0
status: REVIEW
description: >-
  The plan file for Release 0.5.0, a minor Release of 1.0.0
---

# Release 0.5.0

## Goals
1. Run the Listener and Dispatch as long-running services that start agent sessions from Events 
   and ticks
2. Serve as a canary under AUTO's canary rules ("Development 'Canary' Context"), as a minor 
   Release of 1.0.0, using 1.0.0's Intent and Design Choices, except where AUTO P74 changes them 
   (D11 and D16) and P77 changes D15 (Dispatch looks for Tasks in the database)

## Included Work
### AUTO
 - "Listener and Dispatch" (`T18`, `T19`, `T21`, `T22`, `T24`), without `await` reading from the 
   Listener (`T20`), which is dropped. `T21` extends the minimal Dispatch built in 0.4.0
 - "Usage Check" with no terminal (the rest of `T23`, changed): 0.4.0 has Dispatch hold its work; 
   0.5.0 does the same for the Event queue and notifies the Operator, instead of asking in Slack

From Tranche D of `council/artifacts/040_plans/1_0_0-AUTO.md`. 
Its `agent/0.5.0/rc` stacks on `agent/1.0.0/plans`.

## Completion Criteria (Definition of "Done")
 - With the stack running, a tick starts Enoch only when there is possibly work
 - Every session is recorded
 - Above 95% usage with no terminal, the queue is held until the window resets and the Operator is 
   notified once
 - Killing either service restarts it without losing Events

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
- **Q1** [UPSTREAM] With `T20` dropped, nothing in AUTO reads the Slack Events the Listener would 
  receive (`T19`'s Slack log). Should the Listener still connect to Slack in 0.5.0, or only run 
  what GitHub needs, which also changes its health check (`T24`)? (Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)

## Proposals

## Discussion
- Decided by the Operator in session, to match AUTO P74: `T23` holds the queue and notifies instead of
  asking in Slack, and `T20` and its Completion Criterion are dropped. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Decided by the Operator in session: the part of `T21` that watches Tasks and starts agents moves to
  Release 0.4.0. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)

## Future
