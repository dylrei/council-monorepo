---
name: release-0_1_0
tag: 0.1.0
status: REVIEW
description: >-
  The working copy for Release 0.1.0
---

# Release 0.1.0

## Goals
1. To create a feature needed by the Council Methodology / Framework
2. To serve as a "canary" project to discover gaps and opportunities for improvement in the 
   Council Methodology / Framework

## Included Work
### METHOD
 - Establish a process for completing a Release
 - Establish a process for approving the completion of a Release step

### INFRA
 - Establish a capability for receiving and routing events
 - Begin by enabling receiving and routing of approval events, but anticipate that there will be 
   others in the future and don't constrain capability to the single event we're starting with.

### INTR
#### Slack Interaction Mechanic
 - Establish a capability for conducting a Council Interaction via Slack.

## Completion Criteria (Definition of "Done")
 - Agent begins a Council Interaction via Slack to obtain approval for a Release
 - @dylrei approves Release via Slack
 - Agent acts on approval and uses established process to complete a Release

## Intent
Intent documents for METHOD, INFRA, and INTR are ACTIVE (`council/artifacts/020_intent/0_1_0-*.md`).
 - METHOD: build an end-to-end process for completing a Release (tag, RELEASED, write-back to
   `council/releases/`, step documents COMPLETED), started by @dylrei's approval via Slack; write
   down, but do not build, a process for approving a step. Release 0.1.0 runs every step before
   approval is requested.
 - INFRA: receive and route Slack approval events only, without locking the design to that one
   event; an Operator triggers the request. GitHub PR monitoring and Agent Dispatch are deferred.
 - INTR: Slack Interaction Mechanic only, in one dedicated channel; only @dylrei's approval
   counts; the agent confirms before acting, stops if approval does not come, and records the
   outcome in this document.

## Design Choices

## Plans

## Requirements

## Implementation

## Verification

## Release Candidate

## Validation

## Open Questions

## Proposals

## Discussion

## Future
