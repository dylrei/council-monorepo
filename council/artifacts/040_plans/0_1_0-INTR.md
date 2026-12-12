---
name: 0_1_0-INTR
status: REVIEW
project: INTR
release: 0.1.0
description: >-
  Plans for INTR in Release 0.1.0
---
# Plans for INTR in 0.1.0

## Context
Responds to the Accepted Design Choices `030_design_choices/0_1_0-INTR.md`: the `post`, `await`, 
and `record` commands, and the procedure an agent follows to obtain @dylrei's approval to 
complete Release 0.1.0 through Slack.

## Tickets
### T1: Slack config and `post`
- **Delivers:** reading `council/slack.yaml` (channel ID, Operator Handle to Slack user ID map, and 
  `approvers`, with approvers looked up in one place); and `post`, which starts a request message 
  in the dedicated channel or replies in its thread, naming the speaking agent by its Agent 
  Identifier. Verifiable by posting in the dedicated channel.
- **Decisions:** `INTR D1`, `INTR D2`, `INTR D3`, `INTR D8`
- **Blocked by:** None
- **Estimate:** 1 session

### T2: `await`
- **Delivers:** `await`, which waits for the next message in the request thread from a given 
  Operator Handle, matched by Slack user ID; ignores messages older than the agent's latest 
  message in the thread; times out after 60 minutes by default; and with `--expect` accepts only 
  an exact match. Verifiable live in the dedicated channel.
- **Decisions:** `INTR D2`, `INTR D3`, `INTR D5`, `INTR D7`, `INTR D8`
- **Blocked by:** `T1`, `INFRA T2`
- **Estimate:** 1 session; Operator replies in Slack
- **Boundaries:** `INFRA / INTR`: built on an INFRA Subscription.

### T3: `record`
- **Delivers:** `record`, which writes the Release Approval section of the Release working copy: a 
  short summary, the verbatim approval (or refusal) and Confirmation messages with the author's 
  Slack user ID and timestamps, and a link to the thread. It covers approval, refusal, a request 
  for changes, and no reply.
- **Decisions:** `INTR D5`, `INTR D6`
- **Blocked by:** `METHOD T1`
- **Estimate:** 1 session

### T4: Approval procedure (agent skill)
- **Delivers:** an agent skill that an agent follows to obtain approval: post the request, 
  `await` the reply, classify it (approval, refusal, request for changes, or unclear, asking again 
  when unclear), restate what completion will do, `await --expect "confirm <release-tag>"`, then 
  run the completion or `record` the outcome and stop.
- **Decisions:** `INTR D4`, `INTR D7`, `INTR D8`
- **Blocked by:** `T1`, `T2`, `T3`, `METHOD T3`
- **Estimate:** 1 session; Operator runs an end-to-end rehearsal

## Tranches and Sequence
### Tranche A: Commands
- **Tickets:** `T1`, `T2`, `T3`
- **Done when:** an agent can post a request, receive @dylrei's thread reply, require an exact 
  Confirmation, and write the Release Approval section.
- **Why this order:** `T1` has no blockers and can run in parallel with `INFRA T1`; `T2` waits for 
  `INFRA T2`; `T3` waits for `METHOD T1`.

### Tranche B: Procedure
- **Tickets:** `T4`
- **Done when:** a rehearsal run takes an approval from Slack through to a completed Release (or a 
  recorded refusal or no reply).
- **Why this order:** the skill drives every command and the completion script, so it comes last.

## Dependencies
- `T2` is blocked by `INFRA T2`; `T3` by `METHOD T1`; `T4` by `METHOD T3`.
- `T4` creates a skill under `council/repos/council/agent-skills/`, where Hamilton has no role; an 
  Operator or Jefferson creates or authors it.
- Running the completion at the end of `T4` needs the grants in `METHOD` Plans Dependencies.

## Risks
- Classifying the first reply depends on agent judgment (`INTR D7`); unclear replies cost extra 
  rounds in the thread.
- The 60-minute default wait MAY be too short for a real approval; it can be overridden per request.

## Open Questions

## Proposals

## Discussion

## Future
