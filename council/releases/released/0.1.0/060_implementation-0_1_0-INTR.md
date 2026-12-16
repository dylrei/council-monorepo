---
name: 0_1_0-INTR
status: COMPLETED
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
- T1: Ruling: committing T1 alone would fail `make test`. With `record` stubbed to refuse, the strict-xfail test `test_r13_approval_without_confirmation_fails_and_writes_nothing` passes vacuously. T1 and T3 are committed together. `record` was written before its markers came off, so its tests were run against the stub first and seen to fail (6 of 7; the seventh is the vacuous one) before the real code went back in. Cost if wrong: one commit covers two tickets.
- T1: Ruling: a message `post` sends reads `<agent-identifier>: <text>`, the form the test fakes use for the agent's messages. Cost if wrong: a cosmetic change to the message format.
- T1: Ruling: on an error, a command prints `{"ok": false, "error": ...}` on standard output (the one JSON object every command prints) and the same message on standard error, and exits 1. Argument errors exit 1 too, not argparse's 2, since the interface reserves 2 for nothing. Cost if wrong: callers parsing exit 2 for usage errors.
- T1: complete (commits 173048c..this commit, tests: make test → exit 0 — 70 passed, 38 xfailed)
- T3: Ruling: `record` requires `--reply` and `--confirmation` for approval, `--reply` and no `--confirmation` for refusal and request for changes, and neither for no reply; a `ts` that is not in the request thread is an error. Each run appends an H3 entry naming the outcome, the summary, the thread permalink, and each message as a block quote with its author's Slack user ID and UTC time. Cost if wrong: an agent recording a refusal that was later confirmed has to omit the confirmation.
- T3: complete (commits 173048c..this commit, tests: make test → exit 0 — 70 passed, 38 xfailed)
- T2: Ruling: the agent's latest message is the latest message in the thread whose author is the app's own user ID (`auth.test`); if there is none, the thread's own `ts` is the floor. A message counts only if its `ts` is later than that, its channel is the dedicated channel, and its author maps to `--from`. Cost if wrong: a reply posted in the same second as the agent's message, but earlier, is missed.
- T2: Ruling: `--expect` is checked against approvers before anything is sent to Slack, and an unknown `--from` handle is an error; `--timeout` MUST be positive. A mismatch prints the reply with `"ok": false` and the expected text. Cost if wrong: none to the interface.
- T2: complete (commits 1f310c4..this commit, tests: make test → exit 0 — 108 passed).
- T4: Ruling: the procedure records an approval too, not only the other outcomes, because INTR D6 requires the verbatim approval and Confirmation in the Release Approval section, while R15's wording ("run the completion, or record the outcome") leaves it out. `record` changes the working copy and `complete-release` requires a clean tree, so on Confirmation the agent records the approval, commits that one file locally without pushing, and then runs `make complete-release`. The approval record is then part of the RELEASED working copy and the plan. Cost if wrong: one extra local commit before the completion commit.
- T4: Ruling: one deadline is set when the request is posted (60 minutes by default, INTR D5), and every later `await` gets the time left as `--timeout`, so asking again after an unclear reply does not extend the wait. Cost if wrong: an Operator who needs several rounds may run out of time and has to start a new request.
- T4: the Operator created `council/repos/council/agent-skills/release-approval/SKILL.md` from the draft (Q1), in commits 1f1f8aa..this commit. R15 and R16 are verified only by live check LC4, not yet performed.

- Live checks INFRA LC1-LC2 and INTR LC1-LC3: performed by @dylrei in the dedicated channel on 2026-12-14; all passed. In INTR LC2, the messages `await` should ignore (an off-thread post) were sent before the Operator's thread reply, so that `await` was still listening when they arrived; LC2 also refused `Confirm 0.1.0` with exit status 4 before accepting `confirm 0.1.0`.

- Live check INTR LC4: rehearsed by @dylrei on 2026-12-14 in a throwaway repository (test Release 9.9.9, rebuilt for each run), with an agent session following the `release-approval` skill. Five runs, all passed: (1) unclear reply → the agent asked again; approval → restatement; exact Confirmation → approval recorded and committed, Release completed and tagged. (2) Approval, then `confirm 9.9.8` refused with the exact phrase asked for again, then `confirm 9.9.9` → completed and tagged; the record holds only the exact Confirmation. (3) Refusal, (4) request for changes, and (5) no reply (2-minute wait) each recorded the outcome with no commit, no tag, and no status changed.
- T4: Ruling: LC4 found that the skill writes thread replies as `post --thread <ts>` without `--agent`, but `post` requires `--agent` on every call. R6 requires every posted message to name the agent, so the command stands and the skill is corrected: every `post` passes `--agent`, and an `await` starts only after the `post` before it succeeded. Runs 3-5 were started with that instruction. The skill file is outside this step's grant, so the Operator makes the edit. Cost if wrong: none to behaviour; the skill text grows by two sentences.
- Validation: fixed: `await` missed an approver's reply posted between the agent's latest message and the moment `await` connected (UAT of 0.1.0-rc.1, S1.3: `confirm 9.9.8` was never returned and `confirm 9.9.9` was accepted; sent back to Implementation by the Operator, Validation Q1). `await` now passes the thread, read after connecting, to `await_first_event` as its `backlog`, so the earliest qualifying reply is returned, including a wrong Confirmation with exit status 4. `test_r8_returns_a_reply_posted_before_await_connected`, `test_r10_expect_returns_an_earlier_wrong_reply_with_status_4`, and `test_r8_the_earliest_reply_wins_across_thread_and_live[already-posted-is-earlier]` went RED→GREEN. `[live-is-earlier]` and `test_r9_an_old_reply_in_the_thread_does_not_end_the_wait` are guards that passed before and after. The fix was drafted by the S1 agent session (`await-backlog.patch`), then reviewed and applied by Rosalind.
- Validation: live check LC5 (new, for the fix). The agent posts in the request thread. The Operator then replies `confirm 0.0.0`. Only after that does the agent run `await --expect "confirm 0.1.0"`. It MUST return the Operator's earlier reply at once, with exit status 4. Pending.
- Validation: complete (commits 64a91c4..this commit, tests: make test → exit 0 — 131 passed). LC5 passed.

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_config_is_read_and_never_written`, `test_r1_incomplete_config_fails_before_contacting_slack` | yes | — |
| R2 | `test_r2_one_approver_lookup` | yes | — |
| R3 | `test_r3_bot_token_comes_from_the_environment`, `test_r3_missing_bot_token_fails_before_contacting_slack` | yes | — |
| R4 | `test_r4_post_starts_a_request` | yes | LC1: 2026-12-14, pass, @dylrei |
| R5 | `test_r5_post_replies_in_the_thread` | yes | LC1: 2026-12-14, pass, @dylrei |
| R6 | `test_r6_every_message_names_the_agent` | yes | LC1: 2026-12-14, pass, @dylrei |
| R7 | `test_r7_returns_the_operators_next_thread_message` | yes | LC2: 2026-12-14, pass, @dylrei |
| R8 | `test_r8_ignores_messages_older_than_the_agents_latest`, `test_r8_returns_a_reply_posted_before_await_connected`, `test_r8_the_earliest_reply_wins_across_thread_and_live` | yes | LC3: 2026-12-14, pass, @dylrei; LC5: 2026-12-15, pass, @dylrei |
| R9 | `test_r9_timeout_is_reported_with_status_3`, `test_r9_default_wait_is_60_minutes`, `test_r9_an_old_reply_in_the_thread_does_not_end_the_wait` | yes | — |
| R10 | `test_r10_expect_*`, `test_r10_await_without_expect_may_wait_for_a_non_approver`, `test_r10_expect_returns_an_earlier_wrong_reply_with_status_4` | yes | LC2: 2026-12-14, pass, @dylrei; LC5: 2026-12-15, pass, @dylrei |
| R11 | `test_r11_await_is_built_on_an_infra_subscription` | yes | — |
| R12 | `test_r12_approval_record_has_verbatim_messages_ids_times_and_link` | yes | — |
| R13 | `test_r13_each_outcome_is_recorded`, `test_r13_approval_without_confirmation_fails_and_writes_nothing` | yes | — |
| R14 | `test_r14_only_the_section_changes_and_entries_are_added` | yes | — |
| R15 | — | — | LC4: 2026-12-14, pass (one finding, T4 Ruling), @dylrei |
| R16 | — | — | LC4: 2026-12-14, pass (one finding, T4 Ruling), @dylrei |

## Final Review
Fresh reviewer (Claude Opus 5.5, general-purpose subagent, read-only) on the whole branch, `b16b484..1d72586`, against the three Requirements documents and the ledgers' Ruling lines; verdict "With fixes": 0 Critical, 3 Important, 10 Minor, and 7 behaviours declined to judge. One finding (posting to an unknown thread) was re-graded from Minor to Important because it breaks a MUST (INTR R5). Fixes were made in one pass, each with a test seen to fail first. This review does not replace the Review Role.
- Final: fixed: a Slack API, network, or connection error escaped `main` as a traceback with no JSON on standard output (Important) — `main` now reports any failure as `{"ok": false, "error": ...}` with exit 1 — `test_slack_and_network_errors_are_reported_as_json` (6 cases) and `test_await_connection_error_is_reported_as_json` RED→GREEN, suite 120/120.
- Final: fixed: `post --thread` with a `ts` that names no request thread would let Slack post at the channel's top level (re-graded Minor → Important; R5) — `post` now looks the thread up first and refuses if it is not a thread's first message — `test_post_to_an_unknown_thread_posts_nothing` RED→GREEN, suite 120/120.

### Rulings I made
- T1: Ruling: committing T1 alone would fail `make test`. With `record` stubbed to refuse, the strict-xfail test `test_r13_approval_without_confirmation_fails_and_writes_nothing` passes vacuously. T1 and T3 are committed together. `record` was written before its markers came off, so its tests were run against the stub first and seen to fail (6 of 7; the seventh is the vacuous one) before the real code went back in. Cost if wrong: one commit covers two tickets.
- T1: Ruling: a message `post` sends reads `<agent-identifier>: <text>`, the form the test fakes use for the agent's messages. Cost if wrong: a cosmetic change to the message format.
- T1: Ruling: on an error, a command prints `{"ok": false, "error": ...}` on standard output (the one JSON object every command prints) and the same message on standard error, and exits 1. Argument errors exit 1 too, not argparse's 2, since the interface reserves 2 for nothing. Cost if wrong: callers parsing exit 2 for usage errors.
- T3: Ruling: `record` requires `--reply` and `--confirmation` for approval, `--reply` and no `--confirmation` for refusal and request for changes, and neither for no reply; a `ts` that is not in the request thread is an error. Each run appends an H3 entry naming the outcome, the summary, the thread permalink, and each message as a block quote with its author's Slack user ID and UTC time. Cost if wrong: an agent recording a refusal that was later confirmed has to omit the confirmation.
- T2: Ruling: the agent's latest message is the latest message in the thread whose author is the app's own user ID (`auth.test`); if there is none, the thread's own `ts` is the floor. A message counts only if its `ts` is later than that, its channel is the dedicated channel, and its author maps to `--from`. Cost if wrong: a reply posted in the same second as the agent's message, but earlier, is missed.
- T2: Ruling: `--expect` is checked against approvers before anything is sent to Slack, and an unknown `--from` handle is an error; `--timeout` MUST be positive. A mismatch prints the reply with `"ok": false` and the expected text. Cost if wrong: none to the interface.
- T4: Ruling: the procedure records an approval too, not only the other outcomes, because INTR D6 requires the verbatim approval and Confirmation in the Release Approval section, while R15's wording ("run the completion, or record the outcome") leaves it out. `record` changes the working copy and `complete-release` requires a clean tree, so on Confirmation the agent records the approval, commits that one file locally without pushing, and then runs `make complete-release`. The approval record is then part of the RELEASED working copy and the plan. Cost if wrong: one extra local commit before the completion commit.
- T4: Ruling: one deadline is set when the request is posted (60 minutes by default, INTR D5), and every later `await` gets the time left as `--timeout`, so asking again after an unclear reply does not extend the wait. Cost if wrong: an Operator who needs several rounds may run out of time and has to start a new request.
- T4: Ruling: LC4 found that the skill writes thread replies as `post --thread <ts>` without `--agent`, but `post` requires `--agent` on every call. R6 requires every posted message to name the agent, so the command stands and the skill is corrected: every `post` passes `--agent`, and an `await` starts only after the `post` before it succeeded. Runs 3-5 were started with that instruction. The skill file is outside this step's grant, so the Operator makes the edit. Cost if wrong: none to behaviour; the skill text grows by two sentences.
- Final: Ruling: recorded "verbatim" text keeps Slack's own escaping (`&lt;`, `<@U…>`) (reviewer: declined to judge) — it is the text exactly as Slack reports it, which is what R12 asks `record` to fetch — cost if wrong: a reader sees Slack markup in the record.
- Final: Ruling: `await` compares `ts` values as floats (reviewer: declined to judge; judged correct) — float precision near current timestamps is finer than Slack's microsecond `ts` — cost if wrong: none found.

### Deferred minors
- Final: minor (deferred): `record` writes the working copy with newline translation (CRLF would become LF outside the section; R14).
- Final: minor (deferred): a `--summary` containing a newline followed by `## ` would end the Release Approval section early for a later `record`.
- Final: minor (deferred): `record` does not check that the `--reply` and `--confirmation` authors are approvers; the author's Slack user ID is shown in the entry.
- Final: minor (deferred): `await` checks `SLACK_APP_TOKEN` only after it has contacted Slack for the thread history.
- Final: minor (deferred): the `release-approval` skill's procedure steps still write `post --thread <ts>` without `--agent`; the Commands section's rule covers it (Operator file).
- Final: minor (deferred): `await --expect` strips the reply but not the expected text, so an `--expect` with surrounding spaces can never match.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the skill is named `release-approval`; Rosalind drafts it in chat and the Operator creates the file. (Q1, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 15:35)

## Future
