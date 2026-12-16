---
name: 0_1_0-INTR
status: COMPLETED
project: INTR
release: 0.1.0
description: >-
  Requirements for INTR in Release 0.1.0
---
# Requirements for INTR in 0.1.0

## Context
Responds to the Accepted Plans `040_plans/0_1_0-INTR.md` and Design Choices 
`030_design_choices/0_1_0-INTR.md`: the `post`, `await`, and `record` commands, and the agent 
skill an agent follows to obtain @dylrei's approval to complete Release 0.1.0 through Slack.

Each requirement is verified by an automated test that MUST pass under `make test` with no network 
access and no Slack tokens, using a fake Slack client and a configuration file written by the test 
(never `council/slack.yaml`). A requirement about behaviour a fake cannot show is also verified by 
a live check, written out under its ticket and performed by the Operator in the dedicated channel. 
Tests are written in this step in `src/council_monorepo/tests/intr/`, each named after the 
requirement it verifies (e.g. `test_r3_...`), and each MUST be marked `xfail(strict=True)` until 
Implementation makes it pass and removes the marker. `await` builds on the INFRA interface in 
`050_requirements/0_1_0-INFRA.md` (`council_monorepo.events`).

The tests fix this interface; Implementation MAY change anything behind it:
- `python -m council_monorepo.interaction <command>`, run from the repository root, with the 
  commands `post --agent <agent-identifier> --text <text> [--thread <ts>]`; `await --thread <ts> 
  --from <operator-handle> [--expect <text>] [--timeout <seconds>]`; and `record --release 
  <release-tag> --thread <ts> --outcome approval|refusal|changes|no-reply --summary <text> 
  [--reply <ts>] [--confirmation <ts>]`.
- Each command prints one JSON object on standard output and exits 0 on success (for `await`, a 
  message), 1 on an error, 3 when `await` times out, and 4 when `await --expect` receives a 
  different reply.
- `council_monorepo.interaction.main(argv, *, web_client_factory=..., client_factory=...)` runs a 
  command and returns its exit status. `web_client_factory(bot_token)` returns a Slack Web API 
  client and `client_factory` is INFRA's; tests pass fakes for both.
- `council_monorepo.interaction.load_config(path)` returns the configuration, with `channel_id`, 
  `user_id(operator_handle)`, and `is_approver(slack_user_id)`.
- `await` calls INFRA's `await_first_event` as an attribute of `council_monorepo.events.slack`, so 
  tests can replace it to observe the Subscription and the wait.
- Each record entry names its outcome as "Approval", "Refusal", "Request for changes", or "No 
  reply", and writes timestamps in UTC as `YYYY-MM-DDTHH:MM:SSZ`.

## Requirements
### T1: Slack config and `post`
- **R1** The commands MUST read `council/slack.yaml` for the dedicated channel's ID, the map from 
  Operator Handle to Slack user ID (`operators`), and the Operator Handles whose approval counts 
  (`approvers`). They MUST NOT write to it. If `approvers` or the channel ID is missing, or an 
  approver has no entry in `operators`, every command MUST fail before contacting Slack, naming the 
  missing key or Operator Handle.
  - **Decisions:** `INTR D2`
  - **Verified by:** automated test
- **R2** Whether a Slack user ID belongs to an approver MUST be decided by one lookup, which reads 
  `approvers` and `operators` from the configuration; no other code MAY name an approver.
  - **Decisions:** `INTR D2`
  - **Verified by:** automated test
- **R3** Slack tokens MUST come from the `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` environment 
  variables, never from `council/slack.yaml` or another file in the repository.
  - **Decisions:** `INTR D2`, `INFRA D5`
  - **Verified by:** automated test
- **R4** `post` without a thread MUST post one top-level request message in the dedicated channel 
  and report the message's `ts`, which identifies the request thread.
  - **Decisions:** `INTR D3`, `INTR D8`
  - **Verified by:** automated test; live check LC1
- **R5** `post` with a thread MUST post a reply in that request thread, and MUST NOT post outside 
  it.
  - **Decisions:** `INTR D3`, `INTR D8`
  - **Verified by:** automated test; live check LC1
- **R6** Every message `post` sends MUST name the speaking agent by its Agent Identifier.
  - **Decisions:** `INTR D3`
  - **Verified by:** automated test; live check LC1

#### Live checks
- **LC1** The agent runs `post` to start a request and then `post` to reply in its thread. Both 
  messages MUST appear in the dedicated channel, the reply in the request thread, each naming the 
  agent by its Agent Identifier.

### T2: `await`
- **R7** `await` MUST return the next message in the request thread whose author's Slack user ID 
  maps to the given Operator Handle. Messages from anyone else, and messages outside the thread, 
  MUST be ignored. Display names MUST NOT be used.
  - **Decisions:** `INTR D2`, `INTR D3`, `INTR D8`
  - **Verified by:** automated test; live check LC2
- **R8** `await` MUST ignore messages older than the agent's latest message in the request 
  thread, which it MUST look up itself from the thread's history in Slack (the latest message by 
  the Council app).
  - **Decisions:** `INTR D8`, `INFRA D4`
  - **Verified by:** automated test; live check LC3
- **R9** `await` MUST time out after a wait set when it starts, 60 minutes by default, and MUST 
  report the timeout distinctly from a message.
  - **Decisions:** `INTR D5`
  - **Verified by:** automated test
- **R10** `await --expect <text>` MUST accept only a message from the given Operator Handle whose 
  text, ignoring leading and trailing whitespace, is exactly `<text>`, with case and all other 
  characters compared exactly. Any other reply from that Operator Handle MUST be returned with exit 
  status 4 and MUST NOT be accepted. `await --expect` MUST fail with exit status 1, before 
  contacting Slack, unless the given Operator Handle is an approver.
  - **Decisions:** `INTR D4`, `INTR D7`
  - **Verified by:** automated test; live check LC2
- **R11** `await` MUST be built on an INFRA Subscription narrowed to the request thread, and MUST 
  NOT open its own Slack connection outside INFRA.
  - **Decisions:** `INTR D9`, `INFRA D6`
  - **Verified by:** automated test

#### Live checks
- **LC2** After a request, the Operator replies in the thread, then another Slack user (if 
  available) replies too, then the Operator posts outside the thread. `await` for @dylrei MUST 
  return only the Operator's thread reply, with @dylrei's Slack user ID. `await --expect "confirm 
  0.1.0"` MUST accept the Operator's later `confirm 0.1.0`.
- **LC3** The Operator replies in the thread, the agent then posts in the thread, and the agent 
  then runs `await`. The earlier reply MUST NOT be returned.

### T3: `record`
- **R12** `record` MUST write the outcome to the "Release Approval" section of the Release working 
  copy: a short summary; the verbatim approval or refusal message and the verbatim Confirmation, 
  each with its author's Slack user ID and timestamp; and a link to the request thread. 
  `record` MUST fetch the verbatim messages from the request thread in Slack, by the `ts` given for 
  each; the agent MUST NOT supply their text.
  - **Decisions:** `INTR D6`
  - **Verified by:** automated test
- **R13** `record` MUST cover four outcomes: approval (with Confirmation), refusal, request for 
  changes, and no reply.
  - **Decisions:** `INTR D5`, `INTR D6`
  - **Verified by:** automated test (one test per outcome)
- **R14** `record` MUST change only the "Release Approval" section of the working copy, and MUST 
  add a new entry each time it runs, without changing earlier entries.
  - **Decisions:** `INTR D6`
  - **Verified by:** automated test

### T4: Approval procedure (agent skill)
- **R15** An agent skill MUST describe the procedure: post the request; `await` the approver's 
  reply; classify it as approval, refusal, request for changes, or unclear, asking again in the 
  thread when unclear; on approval, restate what completion will do and `await --expect 
  "confirm <release-tag>"`; then run `make complete-release TAG=<release-tag>`, or `record` the 
  outcome and stop.
  - **Decisions:** `INTR D4`, `INTR D7`, `INTR D8`
  - **Verified by:** live check LC4
- **R16** The procedure MUST NOT run the completion unless an approval classified by the agent is 
  followed by an exact Confirmation from an approver. An unclear reply MUST NOT count as an 
  approval.
  - **Decisions:** `INTR D4`, `INTR D7`, `METHOD D1`
  - **Verified by:** live check LC4

#### Live checks
- **LC4** A rehearsal against a test Release in a throwaway repository: the Operator starts it, 
  sends an unclear reply, then an approval, then a wrong Confirmation, then the exact Confirmation. 
  The agent MUST ask again after the unclear reply, MUST NOT act on the wrong Confirmation, and MUST 
  complete the test Release only after the exact Confirmation. Separate rehearsals MUST end with a 
  recorded refusal, a recorded request for changes, and a recorded "no reply" (with a short wait), 
  each with nothing tagged and no status changed.

## Terms
Terms are as defined in `030_design_choices/0_1_0-INTR.md`: Request message, Request thread, 
Approval, Confirmation, Approver.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the commands are subcommands of `python -m 
  council_monorepo.interaction`, print one JSON object, and exit 0, 1, or 3 (timeout); tests call 
  `main` with fake Slack clients. Recorded in Context; the fake Web API client is passed as a 
  factory taking the bot token, so R3 can be tested. (Q1, @dylrei :: Rosalind 0.1.0 (@dylrei) / 
  Claude Opus 5.5 2026-12-14 13:39)
- Resolved by the Operator in session: `await` looks up the agent's latest message in the thread 
  itself (R8). (Q2, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 13:39)
- Resolved by the Operator in session: under `--expect`, any other reply is returned with exit 
  status 4; the match ignores leading and trailing whitespace only (R10). (Q3, @dylrei :: Rosalind 
  0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 13:39)
- Resolved by the Operator in session: `await --expect` refuses to run unless the Operator Handle 
  is an approver (R10). (Q4, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 13:39)
- Resolved by the Operator in session: `record` fetches the verbatim messages from Slack by `ts` 
  (R12). (Q5, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 13:39)
- Resolved by the Operator in session: each `record` run adds a new entry without changing earlier 
  ones (R14). (Q6, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 13:39)
- Resolved by the Operator in session: an incomplete `council/slack.yaml` fails every command 
  before contacting Slack, naming what is missing (R1). (Q7, @dylrei :: Rosalind 0.1.0 (@dylrei) / 
  Claude Opus 5.5 2026-12-14 13:39)

## Future
