---
name: 0_1_0-INFRA
status: COMPLETED
project: INFRA
release: 0.1.0
description: >-
  Plans for INFRA in Release 0.1.0
---
# Plans for INFRA in 0.1.0

## Context
Responds to the Accepted Design Choices `030_design_choices/0_1_0-INFRA.md`: a source-neutral 
Event and Router, and a Slack adapter over Socket Mode that returns the first matching Event to a 
command an agent runs.

## Tickets
### T1: Event, Router, Subscription
- **Delivers:** a source-neutral Event (source, type, actor, payload, received-at time, raw data); 
  a Router that delivers each Event to the subscribers registered for its (source, type); and 
  Subscriptions that MAY be narrowed (e.g. to one Slack thread). Verifiable with an in-memory test 
  source, with no Slack connection.
- **Decisions:** `INFRA D1`, `INFRA D3`
- **Blocked by:** None
- **Estimate:** 1 session

### T2: Slack adapter and await-first-Event
- **Delivers:** a Slack adapter that connects over Socket Mode, converts Slack messages into 
  Events, and drops the app's own messages, message edits (`message_changed`), and duplicate 
  deliveries by Slack event ID; it supplies its own CA bundle. One call connects, routes Events, 
  and returns the first Event matching a Subscription, or reports a timeout. Verifiable live in the 
  dedicated channel.
- **Decisions:** `INFRA D2`, `INFRA D4`, `INFRA D5`, `INFRA D7`
- **Blocked by:** `T1`
- **Estimate:** 1 session; Operator posts test messages in Slack
- **Boundaries:** `INFRA / INTR`: posting and the handle map are INTR's; this ticket only receives.

## Tranches and Sequence
### Tranche A: Receive and route
- **Tickets:** `T1`, `T2`
- **Done when:** a command returns a reply posted in a Slack thread as an Event carrying the 
  author's Slack user ID, and ignores edits and the app's own messages.
- **Why this order:** `T2` builds on the Event and Router from `T1`. `INTR T2` is blocked by `T2`, 
  so this tranche SHOULD come first in the Release.

## Dependencies
- `INTR T2` (`await`) is blocked by `T2`.
- Slack app tokens in `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` (Operator; in place).
- `slack_sdk` added to the project's dependencies.

## Risks
- How long Slack holds undelivered events is unknown (`INFRA D4`); a reply sent long before a 
  command starts MAY be lost.
- Duplicate deliveries were not observed in the prototype, so the duplicate filter is tested only 
  with simulated input.

## Open Questions

## Proposals

## Discussion

## Future
