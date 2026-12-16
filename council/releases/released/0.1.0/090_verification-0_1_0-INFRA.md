---
name: 0_1_0-INFRA
status: COMPLETED
project: INFRA
release: 0.1.0
description: >-
  Verification for INFRA in Release 0.1.0
---

# Verification for INFRA in 0.1.0

## Context
Verifies the Accepted Implementation `060_implementation/0_1_0-INFRA.md` against the Design
Choices `030_design_choices/0_1_0-INFRA.md` (the binding authority), and the Release's Completion
Criteria, on `agent/0.1.0/verification` at `64a91c4` (tagged `0.1.0-rc.1`). `make check` passes;
`make test`: 124 passed, no `xfail` markers. Each reviewer assesses on its own
(`verify-design-choices`). Hamilton assessed at `2a372f7`; `src/`, `Makefile`, and `pyproject.toml`
are unchanged since `64a91c4`.

Re-verification at `0.1.0-rc.2` (`7b7b94f`, merged here in `fb88bfe`; `make test`: 131 passed):
Validation sent an `await` defect back to Implementation (Validation, Discussion Q1). The fix
touches `events/slack.py` and `interaction.py` only. Rosalind re-assessed the Design Choices it
reaches, INFRA D3, D4, D6 and INTR D3, D8, D9; they still conform, and their rows below are
updated. Hamilton's rows are from `0.1.0-rc.1`, except INFRA D4 and INTR D8, which Hamilton
re-assessed at `0.1.0-rc.2` (131 passed).

## Conformance
| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `src/council_monorepo/events/`; run through uv (`pyproject.toml`, `uv.lock`) and `make test` |
| D1 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `src/council_monorepo/events/`; `slack_sdk` and `certifi` in `pyproject.toml`; tests run by `make test` (124 passed at `2a372f7`) |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `events/slack.py` `default_client_factory` builds `slack_sdk`'s `SocketModeClient`; INFRA LC1, LC2 pass (2026-12-14) |
| D2 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `default_client_factory` builds a `SocketModeClient` on a `WebClient` with `ssl_context()`; `events/slack.py` has no HTTP endpoint and does not poll |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `events/__init__.py` `Event(source, type, actor, payload, received_at, raw)`, `Router` delivers by (source, type); `SlackAdapter` is the one adapter; `test_r1`-`test_r5` (`tests/infra/test_t1_event_router.py`) |
| D3 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `Event` has D3's six fields; `Subscription.matches` checks (source, type), then the optional `where`; `Router.route`. Approval replies are Slack `message` Events narrowed by a Subscription condition, as Requirements INFRA chose, not a separate type; `test_r5_new_source_and_type_need_only_a_subscription` |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `await_first_event` connects, routes, returns the first match or `None`, and closes in `finally` (`events/slack.py`); no listener outlives the call; redelivery routed (`test_r14_redelivered_events_are_routed_in_delivery_order`, LC2). At rc.2, a caller MAY pass a `backlog` that is read after connecting, and the earliest match by `ts` wins, so a reply sent between `post` and `await` is not lost, as D4's Consequences intend. The backlog goes through the same `SlackAdapter.convert` and `Router` (D3) (`tests/infra/test_validation_fixes.py`; INTR LC5, 2026-12-15) |
| D4 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | At `0.1.0-rc.2`: `await_first_event` still creates the client, Router, and adapter inside the call and closes the client in `finally`; `None` on timeout. The new optional `backlog` is read only after `connect()`; matches received while it is read are held, and the earliest by `ts` wins; later matches are first-delivered as before. A reply sent between `post` and `await` is no longer lost, which D4's Consequences intend; "first" now means earliest by `ts` within the backlog read, which I count as conforming. Backlog messages bypass the event-ID filter (D7), which is harmless because the first match ends the call. The Final rulings on the gap and on order in the Implementation INFRA ledger are superseded by this fix (`tests/infra/test_validation_fixes.py`; INTR LC5, 2026-12-15) |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | One app; tokens only from `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN` (`events/slack.py` `token`); `test_r6_*`; `council/slack.yaml` holds no secrets |
| D5 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | Tokens are read only by `token()` from the environment; `council/slack.yaml` holds the channel, operators, and approvers only |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `council_monorepo.events` holds Socket Mode, the adapter, Event, and Router; `interaction.py` holds posting and the handle map, and `await` is built on a `Subscription`; the refinement is recorded in `council/projects/BOUNDARIES.md` under `INFRA / INTR` (Q1) |
| D6 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `BOUNDARIES.md` `INFRA / INTR` holds the refinement; `council_monorepo.events` does not post; `interaction.py` posts (`cmd_post`) and holds the map (`Config.operators`); `cmd_await` builds a `Subscription` |
| D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `SlackAdapter.handle` drops the app's own user ID (from `auth.test`), every subtype except `thread_broadcast` (`KEPT_SUBTYPES`; widened from edits by the Operator, Requirements INFRA Q4), and repeated event IDs; nothing persisted (`test_r9`-`test_r11`, `test_r15_nothing_is_written_to_disk`). It also drops messages with no `user`, which D7 does not name (Implementation ruling, T2) |
| D7 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `SlackAdapter.convert` drops non-`message` events, every subtype but `thread_broadcast`, and messages whose `user` is missing or is the app's; `handle` drops a repeated `event_id` under a lock; seen IDs live in memory only. Dropping every subtype is wider than D7's "edits" (Requirements INFRA Q4), which conforms |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | Shown for Release 0.1.0 only when its approval is requested; INFRA has no part in posting (D6) |
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: only the real 0.1.0 approval shows it; INFRA delivers the reply as an Event with the author's Slack user ID (LC1, LC2) |
| @dylrei approves Release via Slack | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | The reply reaches the agent as an Event carrying @dylrei's Slack user ID (INFRA LC1, LC2; INTR LC4 rehearsal); shown for 0.1.0 only by its real approval |
| @dylrei approves Release via Slack | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: only the real 0.1.0 approval shows it; INFRA delivers the reply as an Event with the author's Slack user ID (LC1, LC2) |
| Agent acts on approval and uses established process to complete a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | No INFRA part beyond delivering the Confirmation; INTR LC4 completed a test Release |
| Agent acts on approval and uses established process to complete a Release | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: only the real 0.1.0 approval shows it; INFRA delivers the reply as an Event with the author's Slack user ID (LC1, LC2) |

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the Operator added the refinement to
  `council/projects/BOUNDARIES.md` under `INFRA / INTR`, so D6 now conforms. This also resolves
  INTR D9. (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-14 21:14)

## Future
