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
   Release of 1.0.0, using 1.0.0's Intent and Design Choices as they are

## Included Work
### AUTO
 - "Listener and Dispatch" (`T18`-`T22`, `T24`)
 - "Usage Check", Slack path (`T23`)

From Tranche D of `council/artifacts/040_plans/1_0_0-AUTO.md`. 
Its `agent/0.5.0/rc` stacks on `agent/1.0.0/plans`.

## Completion Criteria (Definition of "Done")
 - With the stack running, a tick starts Enoch only when there is possibly work
 - Every session is recorded
 - `await` receives replies through the Listener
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

## Proposals

## Discussion

## Future
