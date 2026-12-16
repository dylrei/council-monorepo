---
name: release-0_3_0
tag: 0.3.0
status: DRAFT
description: >-
  The plan file for Release 0.3.0, a minor Release of 1.0.0
---

# Release 0.3.0

## Goals
1. Run agent sessions in isolated devcontainers, check plan usage before starting Enoch, and 
   write the UAT procedures, so later minor Releases validate under UAT Isolation
2. Serve as a canary under AUTO's canary rules ("Development 'Canary' Context"), as a minor 
   Release of 1.0.0, using 1.0.0's Intent and Design Choices as they are

## Included Work
### AUTO
 - "Devcontainer" (`T5`, `T6`, `T7`)
 - "Usage Check", terminal path (`T8`, `T9`)
 - The procedures in "UAT Isolation" (`T10`)

From Tranche B of `council/artifacts/040_plans/1_0_0-AUTO.md`. 
Its `agent/0.3.0/rc` stacks on `agent/0.2.0/rc`.

## Completion Criteria (Definition of "Done")
 - An agent session runs in devcontainer 0 without permission prompts, behind the allowlist, with 
   its own clone and credentials
 - `make enoch` asks before starting above 95% of plan usage
 - The UAT procedures are written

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
