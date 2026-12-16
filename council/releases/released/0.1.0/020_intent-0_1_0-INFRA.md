---
name: 0_1_0-INFRA
status: COMPLETED
project: INFRA
release: 0.1.0
description: >-
  Intent for INFRA in Release 0.1.0
---
# Intent for INFRA in Release 0.1.0

## Goals
- Establish a capability for receiving and routing events.
- Start with one event: an Operator's approval, given through Slack, to complete a Release (see 
  METHOD). Build the capability so that other events and other sources can be added later.

## Scope and Priorities
- **In scope:** receiving the Slack approval event and routing it so the agent can act on it.
- **Out of scope:** GitHub pull request monitoring and the Agent Dispatch Script described in the 
  INFRA Project file. These move to a later Release.
- **What starts the request:** an Operator tells the agent the Release is ready, and the agent 
  then starts the Slack conversation. The agent does not detect readiness on its own in this 
  Release.
- Per `council/projects/BOUNDARIES.md`, INFRA owns receiving and routing events; INTR owns the 
  conversation and its rules once an agent is engaged.

## Tradeoffs and Options Considered
- **One event source now, built to grow.** Handling only Slack approval keeps the canary small. 
  The tradeoff is accepted on the condition that the design does not lock in that single event.
- **Operator trigger, not automatic.** Detecting that a Release is ready would depend on steps 
  (Verification, Validation) that have no tooling yet. An Operator trigger avoids that dependency.

## Hazards and Guardrails
- Event handling is not shaped around the single Slack approval event. Adding another event type 
  or source should not require reworking what exists.
- Acting on an approval is hard to undo, so the event must carry enough to show it is an 
  unmistakable approval from @dylrei (see METHOD and INTR for the confirmation step).

## Open Questions

## Proposals

## Discussion

## Future
- GitHub pull request monitoring and the Agent Dispatch Script (INFRA Project file), deferred from 
  0.1.0 by the Operator in session. (@dylrei :: Hamilton 0.1.0 (@dylrei) / Claude Opus 5.5 
  2026-12-11 14:56)
- Starting the approval request automatically when a Release is ready, deferred from 0.1.0 by the 
  Operator in session. (@dylrei :: Hamilton 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 14:56)
