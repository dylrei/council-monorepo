---
name: 0_1_0-INFRA
status: COMPLETED
project: INFRA
release: 0.1.0
description: >-
  Requirements for INFRA in Release 0.1.0
---
# Requirements for INFRA in 0.1.0

## Context
Responds to the Accepted Plans `040_plans/0_1_0-INFRA.md` and Design Choices 
`030_design_choices/0_1_0-INFRA.md`: a source-neutral Event, Router, and Subscription, and a Slack 
adapter over Socket Mode with a call that returns the first matching Event.

Each requirement is verified by an automated test that MUST pass under `make test` with no network 
access and no Slack tokens, using an in-memory source or a fake Slack client. A requirement about 
behaviour a fake cannot show is also verified by a live check, written out under its ticket and 
performed by the Operator in the dedicated channel.

Tests are written in this step in `src/council_monorepo/tests/infra/`, each named after the 
requirement it verifies (e.g. `test_r3_...`). Each test MUST be marked `xfail(strict=True)` until 
Implementation makes it pass and removes the marker.

The tests fix this interface; Implementation MAY change anything behind it:
- `council_monorepo.events`: frozen dataclass `Event(source, type, actor, payload, received_at, 
  raw)`; `Subscription(source, type, where=None)`, where `where` takes an Event and returns a bool; 
  `Router` with `subscribe(subscription, handler)` and `route(event)`.
- `council_monorepo.events.slack`: `SlackAdapter(router, bot_user_id)` with `handle(client, 
  request)`, a Socket Mode request listener; `ssl_context()`; `MissingTokenError`; and 
  `await_first_event(subscription, timeout, *, client_factory=...)`, which returns the Event, or 
  `None` on timeout. `client_factory(app_token, bot_token)` returns a Socket Mode client; tests 
  pass a fake one.

## Requirements
### T1: Event, Router, Subscription
- **R1** An Event MUST carry a source, a type, an actor, a payload, a received-at time, and the 
  raw data it was converted from.
  - **Decisions:** `INFRA D3`
  - **Verified by:** automated test
- **R2** An Event MUST be constructible for a source other than Slack, with no Slack-specific 
  field required.
  - **Decisions:** `INFRA D3`
  - **Verified by:** automated test (an in-memory test source)
- **R3** The Router MUST deliver each Event to every subscriber registered for the Event's 
  (source, type), and MUST NOT deliver it to subscribers registered for any other (source, type). 
  An Event that matches no Subscription MUST be dropped without error.
  - **Decisions:** `INFRA D3`
  - **Verified by:** automated test
- **R4** A Subscription MAY be narrowed by a condition on the Event (e.g. one Slack thread, as a 
  condition on the payload's `thread_ts`). The Router MUST deliver to a narrowed Subscription only 
  the Events that meet its condition.
  - **Decisions:** `INFRA D3`
  - **Verified by:** automated test
- **R5** The Router MUST deliver Events of a new source or a new type, given only a new 
  subscription, without any change to the Event or Router code.
  - **Decisions:** `INFRA D3`
  - **Verified by:** automated test (an in-memory source with a type not used elsewhere)

### T2: Slack adapter and await-first-Event
- **R6** The Slack adapter MUST connect over Slack Socket Mode, reading the tokens from the 
  `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` environment variables. Tokens MUST NOT be read from 
  any file in the repository. If either variable is missing or empty, the call MUST fail before 
  connecting, with an error that names the missing variable.
  - **Decisions:** `INFRA D2`, `INFRA D5`
  - **Verified by:** automated test; live check LC1
- **R7** The Slack adapter MUST acknowledge every Socket Mode envelope it receives, including 
  those it drops.
  - **Decisions:** `INFRA D2`
  - **Verified by:** automated test
- **R8** The Slack adapter MUST convert a Slack `message` event into an Event whose source is 
  `slack` and type is `message`, whose actor is the author's Slack user ID as reported by Slack, and whose payload 
  carries the message text, channel ID, `ts`, and `thread_ts` (if any). The Slack event MUST be 
  kept as the raw data.
  - **Decisions:** `INFRA D3`
  - **Verified by:** automated test; live check LC1
- **R9** The Slack adapter MUST drop messages posted by the Council app itself, identified by the 
  app's own user ID from `auth.test`.
  - **Decisions:** `INFRA D7`
  - **Verified by:** automated test; live check LC1
- **R10** The Slack adapter MUST drop every `message` event that has a subtype, including edits 
  (`message_changed`), except `thread_broadcast`, which it MUST convert like a plain message.
  - **Decisions:** `INFRA D7`
  - **Verified by:** automated test; live check LC1
- **R11** The Slack adapter MUST drop a delivery whose Slack event ID it has already received 
  while the command runs.
  - **Decisions:** `INFRA D7`
  - **Verified by:** automated test (simulated duplicate delivery)
- **R12** The Slack adapter MUST verify Slack's TLS certificates with a CA bundle it supplies, so 
  that it connects on a Python build with no system CA certificates.
  - **Decisions:** `INFRA D2`
  - **Verified by:** automated test; live check LC1
- **R13** One call MUST connect, route Events, and return the first Event that matches a given 
  Subscription, or report a timeout after a given time. The timeout MUST be reported distinctly 
  from an Event. The connection MUST be closed when the call returns either way.
  - **Decisions:** `INFRA D4`
  - **Verified by:** automated test; live check LC1
- **R14** Events delivered when the call connects, including Events sent before it started, MUST 
  be routed like any other Event. The call MUST NOT assume that Events arrive in the order they 
  were sent.
  - **Decisions:** `INFRA D4`
  - **Verified by:** automated test; live check LC2
- **R15** Events MUST NOT be written to disk or otherwise persisted.
  - **Decisions:** `INFRA D7`
  - **Verified by:** automated test

#### Live checks
- **LC1** With a Subscription narrowed to a request message's thread, the Operator starts the 
  call, then in the dedicated channel posts one message outside the thread, edits an earlier 
  thread reply, and posts one thread reply. The call MUST return only the thread reply, as an 
  Event whose actor is the Operator's Slack user ID. A second run with no reply MUST report a 
  timeout.
- **LC2** With no call running, the Operator posts a thread reply, then starts the call. The call 
  MUST return that reply.

## Terms
Terms are as defined in `030_design_choices/0_1_0-INFRA.md`: Event, Event source, Router, 
Subscription.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: tests go in `src/council_monorepo/tests/infra/`, one test 
  per requirement, named after it. The Operator added the Requirements-step grant on 
  `src/council_monorepo/tests/**` to `council/ROLES.md`. Recorded in Context. (Q1, @dylrei :: 
  Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 11:41)
- Resolved by the Operator in session: each test is marked `xfail(strict=True)` until 
  Implementation makes it pass and removes the marker. Recorded in Context. (Q2, @dylrei :: 
  Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 11:41)
- Resolved by the Operator in session: a Slack message becomes an Event with source `slack` and 
  type `message` (R8); thread narrowing is a condition on the payload's `thread_ts` (R4). 
  (Q3, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 11:41)
- Resolved by the Operator in session: the adapter drops every message subtype except 
  `thread_broadcast` (R10). (Q4, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 
  11:41)
- Resolved by the Operator in session: a missing or empty token variable fails the call before 
  connecting, naming the variable (R6). (Q5, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 
  2026-12-14 11:41)
- Resolved by the Operator in session: an Event with no matching Subscription is dropped without 
  error (R3). (Q6, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 11:41)

- Resolved by the Operator in session: the Event, Subscription, and Router live in 
  `council_monorepo.events`, and the Slack adapter and await call in 
  `council_monorepo.events.slack`. Recorded in Context. (Q7, @dylrei :: Rosalind 0.1.0 (@dylrei) / 
  Claude Opus 5.5 2026-12-14 11:47)
- Resolved by the Operator in session: the tests fix the interface listed in Context, including a 
  `client_factory` that lets tests pass a fake Socket Mode client. (Q8, @dylrei :: Rosalind 0.1.0 
  (@dylrei) / Claude Opus 5.5 2026-12-14 11:47)
- Resolved by the Operator in session: `await_first_event` returns `None` on timeout (R13); a 
  missing token raises `MissingTokenError` (R6). (Q9, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude 
  Opus 5.5 2026-12-14 11:47)

## Future
