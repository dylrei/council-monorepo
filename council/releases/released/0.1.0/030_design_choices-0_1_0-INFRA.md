---
name: 0_1_0-INFRA
status: COMPLETED
project: INFRA
release: 0.1.0
description: >-
  Design Choices for INFRA in Release 0.1.0
---
# Design Choices for INFRA in 0.1.0

## Context
Responds to the Accepted Intent `020_intent/0_1_0-INFRA.md`: establish a capability for receiving 
and routing events, starting with an Operator's Slack approval to complete a Release, built so 
that other events and sources can be added without rework.

## Decisions
### D1: Python in this repository
- **Decision:** The capability MUST be built in Python in `src/council_monorepo/`, run through uv 
  and `make`.
- **Options considered:** Python in this repo; a separate service or language.
- **Rationale:** Matches the existing tooling (ruff, pytest, uv) and keeps the canary in one place.
- **Consequences:** Easy to reverse while the code is small.

### D2: Slack events arrive through Socket Mode
- **Decision:** Slack events MUST be received over Slack Socket Mode.
- **Options considered:** Socket Mode (outbound websocket); Events API (HTTP webhook, needs a 
  public endpoint); polling channel history.
- **Rationale:** Runs from the Operator's machine with no hosting or public URL, and still 
  receives pushed events, so the design is not shaped around polling.
- **Consequences:** Requires a Slack app with Socket Mode enabled and an app-level token. Moving 
  to the Events API later changes only the Slack adapter (see D3).

### D3: Source-neutral Event and a Router
- **Decision:** Every incoming event MUST be converted by a source adapter into one source-neutral 
  Event (source, type, actor, payload, received-at time, raw data). A Router MUST deliver each Event 
  to the subscribers registered for its (source, type). Slack is one adapter; Release approval 
  replies are one event type.
- **Options considered:** A generic Event and Router; handling Slack messages directly where they 
  are needed.
- **Rationale:** Addresses the guardrail that event handling is not shaped around the single Slack 
  approval event. A new source is a new adapter; a new event type is a new subscription.
- **Consequences:** A little more structure than one event needs. The Event fields become an 
  interface other Projects depend on, so changing them later is moderately costly.

### D4: No standing service in 0.1.0; the agent awaits the routed event
- **Decision:** In 0.1.0, the agent, in a session an Operator started, MUST run a command that 
  connects, routes Events, and returns the first Event matching its subscription, or reports a 
  timeout. The listener and Router exist only while that command runs.
- **Options considered:** (a) a blocking await command; (b) a long-running listener writing to a 
  local inbox the agent reads; (c) a listener that starts an agent (Agent Dispatch, out of scope).
- **Rationale:** Simplest path that fits the Operator trigger and keeps Agent Dispatch out of 
  scope. Because Event and Router are generic (D3), option (b) can be added later without 
  reworking them.
- **Consequences:** Slack holds events it could not deliver and sends them when the next command 
  connects, so a command MAY receive Events sent before it started, and not in the order they 
  happened (prototype, Q1). This keeps a reply sent between `post` and `await` from being lost. 
  `await` MUST ignore messages older than the agent's latest message in the thread (INTR D8). 
  How long Slack holds events is not known, so Events sent long before a command starts MAY be 
  lost.

### D5: One Slack app for the Council
- **Decision:** There MUST be a single Slack app ("Council"). The Operator creates it; its tokens 
  are supplied through environment variables, not stored in the repository.
- **Options considered:** One app for the Council; one app per agent.
- **Rationale:** One set of credentials and one install. Which agent is speaking is shown in the 
  message itself (see INTR).
- **Consequences:** Easy to reverse.

### D6: Boundary refinement: INFRA / INTR
- **Decision:** This refines the `INFRA / INTR` boundary in `council/projects/BOUNDARIES.md`:
  - INFRA owns the Socket Mode connection, the Slack adapter, the Event, and the Router.
  - INTR owns posting to Slack, the Operator Handle to Slack user ID map, and the approval rules.
  - INTR's `await` command is built on an INFRA Subscription.
- **Options considered:** Refine the boundary now; leave it at "receiving and routing" versus "the 
  conversation".
- **Rationale:** Names the owner of posting and the identity map so both Projects do not build them.
- **Consequences:** When this document is Accepted, the refinement MUST be recorded in 
  `BOUNDARIES.md`. Also recorded as INTR D9.

### D7: The Slack adapter filters its input
- **Decision:** The Slack adapter MUST drop messages posted by the Council app itself and message 
  edits, and MUST drop duplicate deliveries by Slack event ID. Events MUST NOT be persisted in 
  0.1.0.
- **Options considered:** Filter in the adapter; pass everything to subscribers.
- **Rationale:** Prevents the agent reacting to its own messages or to a redelivered reply. The 
  record that matters is written to the Release document by INTR.
- **Consequences:** Duplicate detection lasts only while the command runs (D4). Easy to extend.

## Hazards and Guardrails
- *Event handling is not shaped around the single Slack approval event:* D3, D4.
- *The event must carry enough to show it is an unmistakable approval from @dylrei:* D3 (the Event 
  carries the actor, as the Slack user ID reported by Slack); checking the actor is INTR (INTR D2).

## Terms
- **Event:** a source-neutral record of something that happened at an event source (source, type, 
  actor, payload, received-at time, raw data).
- **Event source:** a system events come from (Slack in 0.1.0).
- **Router:** delivers each Event to the subscribers for its (source, type).
- **Subscription:** a subscriber's request for Events of a (source, type), optionally narrowed 
  (e.g. one Slack thread).

## Prototypes
- `agent/0.1.0/prototype-slack-roundtrip` (`src/council_monorepo/prototype_slack_roundtrip.py`, 
  on that branch only), run 2026-12-12: does Socket Mode deliver thread replies with the author's Slack user ID, and can 
  the app post in the dedicated channel? Shared with INTR.
  - **Settled:** yes to both. The app posted in the dedicated channel. Over Socket Mode, a thread 
    reply arrived as a `message` event carrying the author's Slack user ID (`user`) and the request 
    message's `thread_ts`. A channel message outside the thread arrived with no `thread_ts`, so the 
    thread filter (INTR D3) can be done in the adapter or Subscription.
  - **Settled:** `auth.test` returns the app's own user ID, and the app's own message arrived with 
    that `user` and a `bot_id`, so D7's own-message filter works as designed.
  - **Settled:** an edit arrives as a `message` event with subtype `message_changed`; the author's 
    user ID, `ts`, and `thread_ts` are in its nested `message`, so D7's edit filter keys on the 
    subtype.
  - **Observed:** events sent while no listener was connected were delivered when the next one 
    connected: the app's own request message (posted just before the first run) and the 
    Operator's edit (made after the first run ended). Resolved as Q1 (D4).
  - **Run 2, Part A (listener connected, observing all events):** an off-thread message was 
    ignored; two thread replies counted; an edit between them was ignored as an edit. The request 
    message, posted just before the listener connected, arrived after the edit, so delivery order 
    is not guaranteed.
  - **Run 2, Part B (redelivery):** a thread reply posted while no listener was running was 
    delivered within seconds of the next connection and counted as a reply. This confirmed Q1.
  - **Observed:** the python.org build of Python 3.14 on the Operator's machine has no CA 
    certificates, so Slack calls failed certificate checks until `SSL_CERT_FILE` pointed at 
    certifi's bundle. The Slack adapter will need to supply its own CA bundle.
  - **Not yet tested:** duplicate deliveries of the same Slack event ID (D7), and how long Slack 
    holds undelivered events.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: yes to both. D4's Consequences now say a command MAY 
  receive Events sent before it started, not necessarily in order, and that `await` MUST ignore 
  messages older than the request message (recorded in INTR D8, since `await` is INTR's). 
  (Q1, @dylrei :: Hamilton 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-12 11:33)

## Future
