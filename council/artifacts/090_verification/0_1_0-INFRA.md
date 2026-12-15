---
name: 0_1_0-INFRA
status: REVIEW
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
(`verify-design-choices`).

## Conformance
| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `src/council_monorepo/events/`; run through uv (`pyproject.toml`, `uv.lock`) and `make test` |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `events/slack.py` `default_client_factory` builds `slack_sdk`'s `SocketModeClient`; INFRA LC1, LC2 pass (2026-12-14) |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `events/__init__.py` `Event(source, type, actor, payload, received_at, raw)`, `Router` delivers by (source, type); `SlackAdapter` is the one adapter; `test_r1`-`test_r5` (`tests/infra/test_t1_event_router.py`) |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `await_first_event` connects, routes, returns the first match or `None`, and closes in `finally` (`events/slack.py`); no listener outlives the call; redelivery routed (`test_r14_redelivered_events_are_routed_in_delivery_order`, LC2) |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | One app; tokens only from `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN` (`events/slack.py` `token`); `test_r6_*`; `council/slack.yaml` holds no secrets |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `council_monorepo.events` holds Socket Mode, the adapter, Event, and Router; `interaction.py` holds posting and the handle map, and `await` is built on a `Subscription`; the refinement is recorded in `council/projects/BOUNDARIES.md` under `INFRA / INTR` (Q1) |
| D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `SlackAdapter.handle` drops the app's own user ID (from `auth.test`), every subtype except `thread_broadcast` (`KEPT_SUBTYPES`; widened from edits by the Operator, Requirements INFRA Q4), and repeated event IDs; nothing persisted (`test_r9`-`test_r11`, `test_r15_nothing_is_written_to_disk`). It also drops messages with no `user`, which D7 does not name (Implementation ruling, T2) |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | Shown for Release 0.1.0 only when its approval is requested; INFRA has no part in posting (D6) |
| @dylrei approves Release via Slack | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | The reply reaches the agent as an Event carrying @dylrei's Slack user ID (INFRA LC1, LC2; INTR LC4 rehearsal); shown for 0.1.0 only by its real approval |
| Agent acts on approval and uses established process to complete a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | No INFRA part beyond delivering the Confirmation; INTR LC4 completed a test Release |

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the Operator added the refinement to
  `council/projects/BOUNDARIES.md` under `INFRA / INTR`, so D6 now conforms. This also resolves
  INTR D9. (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-14 21:14)

## Future
