---
name: 0_1_0-INTR
status: COMPLETED
project: INTR
release: 0.1.0
description: >-
  Verification for INTR in Release 0.1.0
---

# Verification for INTR in 0.1.0

## Context
Verifies the Accepted Implementation `060_implementation/0_1_0-INTR.md` against the Design
Choices `030_design_choices/0_1_0-INTR.md` (the binding authority), and the Release's Completion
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
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `src/council_monorepo/interaction.py`, run as `python -m council_monorepo.interaction` through uv |
| D1 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `interaction.py`, run with `python -m council_monorepo.interaction` in the uv environment. The three commands have no `make` target; I read D1 as the toolchain (`make check`, `make test`), not a target per command |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | no (accepted) | `load_config` reads `council/slack.yaml`, which has no secrets, and never writes it; `Config.is_approver` is the one lookup (`test_r1`, `test_r2`); display names are unused. Only the Confirmation is checked against `approvers` in code (`cmd_await`, `--expect`), not the approval itself; the Operator accepted this (Q1) |
| D2 | Hamilton 0.1.0 / Claude Opus 5.5 | no (accepted) | Agree with Rosalind's row and Q1: `is_approver` is called only for `--expect` (`cmd_await`); the approval in stage 1 rests on the skill's `--from <approver-handle>` and its Rules; `record` does not check authors (Implementation deferred minor) |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `cmd_post` posts one top-level message or a reply, and first checks that the thread exists (`test_post_to_an_unknown_thread_posts_nothing`); each message reads `<agent-identifier>: <text>` (`test_r6`); `await` keeps only the request thread (`in_request_thread`); INTR LC1 |
| D3 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `cmd_post` writes `<agent>: <text>` and refuses a `--thread` that is not a thread's first message; `in_request_thread` checks channel, `thread_ts`, actor, and `ts` |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `release-approval` skill steps 5-6 restate the completion and `await --expect "confirm <release-tag>"`; the exact match is in code (`test_r10_expect_*`); LC4 runs 1-2 refused `confirm 9.9.8` and acted only on `confirm 9.9.9` |
| D4 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `--expect` compares the reply's text, stripped of leading and trailing whitespace, exactly with the phrase (Requirements INTR R10); skill steps 5-6 and its first Rule |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `await --timeout` defaults to 3600 s (`test_r9_default_wait_is_60_minutes`); the skill sets one deadline when the request is posted and records "no reply" on timeout (LC4 run 5) |
| D5 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `DEFAULT_TIMEOUT = 60 * 60`; skill step 1 sets one deadline and passes the time left to every `await`; exit 3 leads to step 9 with `no-reply` |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `cmd_record` appends to "Release Approval": summary, verbatim messages fetched from Slack by `ts` with Slack user ID and UTC time, and the thread permalink (`test_r12`-`test_r14`). The verbatim text keeps Slack's escaping; that is the Implementation's ruling, and the Operator decides it |
| D6 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `cmd_record` appends under `## Release Approval`: summary, thread permalink, and each message fetched by `ts` with its Slack user ID and UTC time; the section follows Validation in the working copy |
| D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Skill step 4 classifies the first reply and asks again when it is unclear; the Confirmation is exact-matched in code; LC4 run 1 asked again after an unclear reply |
| D7 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | Skill step 4 classifies by meaning; an unclear reply is asked about again and never counts; the Confirmation is checked in code by `--expect` |
| D8 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `post`, `await`, `record` subcommands; `await` ignores messages not later than the app's latest message in the thread (`agent_latest_ts`, `test_r8`, LC3). At rc.2, `await` also reads the thread after connecting, so a reply already posted is returned, a wrong Confirmation included (exit 4). It is still built on an INFRA Subscription (D9) and reads history through the Web API client it already used for `agent_latest_ts` (`test_r8_returns_a_reply_posted_before_await_connected`, `test_r10_expect_returns_an_earlier_wrong_reply_with_status_4`; LC5, 2026-12-15, pass, @dylrei) |
| D8 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | At `0.1.0-rc.2`: `post`, `await`, `record` unchanged as commands. `await` passes `earlier_replies` (the thread read through `thread_messages`) as the INFRA `backlog`; backlog messages go through `SlackAdapter.convert` and the same `in_request_thread` condition, so messages not later than `agent_latest_ts` are still ignored (`test_r9_an_old_reply_in_the_thread_does_not_end_the_wait`). An earlier wrong Confirmation now returns exit 4 at once (`test_r10_expect_returns_an_earlier_wrong_reply_with_status_4`); a redelivered approval still precedes the restatement, so it is not reported (`test_r8_*`; LC5, 2026-12-15, pass, @dylrei) |
| D9 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Same as INFRA D6: the refinement is recorded in `council/projects/BOUNDARIES.md` (INFRA Verification Q1) |
| D9 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | Same as INFRA D6 |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | `post` and the `release-approval` skill (INTR LC1; LC4 rehearsal on test Release 9.9.9); shown for 0.1.0 only when its approval is requested |
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: `post`, `await`, `record`, and the skill are in place (LC1-LC4 on test Release 9.9.9); only the real 0.1.0 approval shows it |
| @dylrei approves Release via Slack | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | `await` and `await --expect` (INTR LC2; LC4); shown for 0.1.0 only by its real approval |
| @dylrei approves Release via Slack | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: `post`, `await`, `record`, and the skill are in place (LC1-LC4 on test Release 9.9.9); only the real 0.1.0 approval shows it |
| Agent acts on approval and uses established process to complete a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | Skill step 7 records and commits the approval, then runs `make complete-release` (LC4 runs 1-2); shown for 0.1.0 only after its approval |
| Agent acts on approval and uses established process to complete a Release | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: `post`, `await`, `record`, and the skill are in place (LC1-LC4 on test Release 9.9.9); only the real 0.1.0 approval shows it |

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the nonconformance is accepted. The code checks only the
  Confirmation against `approvers`; the `release-approval` skill limits the approval to an
  approver. The Operator accepted it once the boundary refinement was added to `BOUNDARIES.md`
  (INFRA Verification Q1). (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-14 21:14)

## Future
