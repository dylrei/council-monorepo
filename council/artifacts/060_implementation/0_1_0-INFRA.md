---
name: 0_1_0-INFRA
status: REVIEW
project: INFRA
release: 0.1.0
description: >-
  Implementation for INFRA in Release 0.1.0
---
# Implementation for INFRA in 0.1.0

## Context
Implements the Accepted Plans `040_plans/0_1_0-INFRA.md` and Requirements
`050_requirements/0_1_0-INFRA.md` (the binding authority): a source-neutral Event, Router, and
Subscription in `council_monorepo.events`, and a Slack adapter with `await_first_event` in
`council_monorepo.events.slack`.

BASE: `b16b484` (the Implementation step branch `agent/0.1.0/implementation` started from
`agent/0.1.0/requirements` at this commit).

## Pre-flight
| Consumer | Producer | Produces / consumes | Found |
|---|---|---|---|
| `T2` | `T1` | `Event`, `Subscription(source, type, where)`, `Router.subscribe` / `route` | Same interface in the Requirements Context and in both tickets' tests; no conflict. |
| `INTR T2` | `T2` | `await_first_event(subscription, timeout, *, client_factory)`, called as an attribute of `council_monorepo.events.slack`; returns the Event or `None` | INTR's tests replace the attribute with a spy of the same signature; no conflict. |

## Ledger
- `T1: complete (commits b16b484..this commit, tests: make test → exit 0 — 35 passed, 73 xfailed)`
- T2: Ruling: the CA bundle is certifi's, set on the `WebClient` as its `ssl` context; `slack_sdk`'s built-in Socket Mode client opens its websocket with `web_client.ssl`, so one context covers both connections. Cost if wrong: the websocket falls back to system CAs on some `slack_sdk` versions; LC1 shows it.
- T2: Ruling: a `message` event with no `user` is dropped, like the app's own messages, since the actor would be unknown. Cost if wrong: a user message without `user` (not seen in the prototype) is missed.
- T2: Ruling: the first matching Event is handed over under a lock, because Socket Mode MAY call listeners from several threads. Cost if wrong: none; the fake delivers on one thread.
- T2: complete (commits de129c1..this commit, tests: make test → exit 0 — 95 passed, 13 xfailed).

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_event_carries_all_fields` | yes | — |
| R2 | `test_r2_event_for_a_non_slack_source` | yes | — |
| R3 | `test_r3_router_delivers_by_source_and_type`, `test_r3_unmatched_event_is_dropped_without_error` | yes | — |
| R4 | `test_r4_narrowed_subscription_gets_only_matching_events` | yes | — |
| R5 | `test_r5_new_source_and_type_need_only_a_subscription` | yes | — |
| R6 | `test_r6_tokens_are_read_from_the_environment`, `test_r6_missing_token_fails_before_connecting` | yes | LC1: 2026-12-14, pass, @dylrei |
| R7 | `test_r7_every_envelope_is_acknowledged` | yes | — |
| R8 | `test_r8_message_becomes_slack_event`, `test_r8_message_outside_a_thread_has_no_thread_ts` | yes | LC1: 2026-12-14, pass, @dylrei |
| R9 | `test_r9_own_messages_are_dropped`, `test_r9_await_uses_auth_test_for_own_user_id` | yes | LC1: 2026-12-14, pass, @dylrei |
| R10 | `test_r10_subtypes_are_dropped`, `test_r10_thread_broadcast_is_converted` | yes | LC1: 2026-12-14, pass, @dylrei |
| R11 | `test_r11_duplicate_event_id_is_dropped` | yes | — |
| R12 | `test_r12_ssl_context_has_its_own_ca_bundle` | yes | LC1: 2026-12-14, pass, @dylrei |
| R13 | `test_r13_returns_first_matching_event_and_closes`, `test_r13_timeout_returns_none_and_closes` | yes | LC1: 2026-12-14, pass, @dylrei |
| R14 | `test_r14_redelivered_events_are_routed_in_delivery_order` | yes | LC2: 2026-12-14, pass, @dylrei |
| R15 | `test_r15_nothing_is_written_to_disk` | yes | — |

## Final Review

### Rulings I made

### Deferred minors

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the Operator added `slack-sdk` and `certifi` to `pyproject.toml` and `uv.lock`. (Q1, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 15:20)

## Future
