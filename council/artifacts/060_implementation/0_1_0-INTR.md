---
name: 0_1_0-INTR
status: REVIEW
project: INTR
release: 0.1.0
description: >-
  Implementation for INTR in Release 0.1.0
---
# Implementation for INTR in 0.1.0

## Context
Implements the Accepted Plans `040_plans/0_1_0-INTR.md` and Requirements
`050_requirements/0_1_0-INTR.md` (the binding authority): the `post`, `await`, and `record`
commands under `python -m council_monorepo.interaction`, and the approval procedure as an agent
skill.

BASE: `b16b484` (the Implementation step branch `agent/0.1.0/implementation` started from
`agent/0.1.0/requirements` at this commit).

## Pre-flight
| Consumer | Producer | Produces / consumes | Found |
|---|---|---|---|
| `T2` | `INFRA T2` | `await_first_event(subscription, timeout, *, client_factory)` as an attribute of `council_monorepo.events.slack`, returning the Event or `None` | Matches the spies in `test_t2_await.py`; no conflict. |
| `T2` | `T1` | `load_config(path)` with `user_id(handle)` and `is_approver(user_id)` | `await` maps `--from` to a Slack user ID and checks approvers through the same lookup; no conflict. |
| `T3` | `METHOD T1` | an H2 "Release Approval" section, followed by `## Open Questions` | `record` writes between the two headings; no conflict. |
| `T4` | `T1`-`T3`, `METHOD T3` | the three commands' arguments and exit statuses; `make complete-release TAG=<release-tag>` | The skill uses the interfaces in the two Requirements documents; no conflict. |

## Ledger

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_config_is_read_and_never_written`, `test_r1_incomplete_config_fails_before_contacting_slack` | no | — |
| R2 | `test_r2_one_approver_lookup` | no | — |
| R3 | `test_r3_bot_token_comes_from_the_environment`, `test_r3_missing_bot_token_fails_before_contacting_slack` | no | — |
| R4 | `test_r4_post_starts_a_request` | no | LC1: — |
| R5 | `test_r5_post_replies_in_the_thread` | no | LC1: — |
| R6 | `test_r6_every_message_names_the_agent` | no | LC1: — |
| R7 | `test_r7_returns_the_operators_next_thread_message` | no | LC2: — |
| R8 | `test_r8_ignores_messages_older_than_the_agents_latest` | no | LC3: — |
| R9 | `test_r9_timeout_is_reported_with_status_3`, `test_r9_default_wait_is_60_minutes` | no | — |
| R10 | `test_r10_expect_*`, `test_r10_await_without_expect_may_wait_for_a_non_approver` | no | LC2: — |
| R11 | `test_r11_await_is_built_on_an_infra_subscription` | no | — |
| R12 | `test_r12_approval_record_has_verbatim_messages_ids_times_and_link` | no | — |
| R13 | `test_r13_each_outcome_is_recorded`, `test_r13_approval_without_confirmation_fails_and_writes_nothing` | no | — |
| R14 | `test_r14_only_the_section_changes_and_entries_are_added` | no | — |
| R15 | — | — | LC4: — |
| R16 | — | — | LC4: — |

## Final Review

### Rulings I made

### Deferred minors

## Open Questions

## Proposals

## Discussion

## Future
