---
name: 0_1_0-INTR
status: COMPLETED
project: INTR
release: 0.1.0
description: >-
  Design Choices for INTR in Release 0.1.0
---
# Design Choices for INTR in 0.1.0

## Context
Responds to the Accepted Intent `020_intent/0_1_0-INTR.md`: establish the Slack Interaction 
Mechanic and use it to obtain @dylrei's approval to complete Release 0.1.0, in one dedicated 
channel, with confirmation before acting and a record in the Release document.

## Decisions
### D1: Python in this repository
- **Decision:** The Slack Interaction Mechanic MUST be built in Python in `src/council_monorepo/`, 
  run through uv and `make`.
- **Options considered:** Python in this repo; a separate service or language.
- **Rationale:** Matches existing tooling and INFRA D1.
- **Consequences:** Easy to reverse while the code is small.

### D2: Approvers are identified by Slack user ID
- **Decision:** An approval MUST be checked against the Slack user ID of the message author. 
  `council/slack.yaml`, maintained by an Operator, MUST map each Operator Handle to a Slack user ID 
  and give the dedicated channel's ID. It MUST list, under `approvers`, the Operator Handles whose 
  approval counts, and the code MUST check approvals against that list rather than a hard-coded 
  handle. It MUST NOT contain secrets; tokens stay in environment variables. Agents only read it. 
  Display names MUST be ignored.
- **Options considered:** Slack user ID via a handle map; display name or username.
- **Rationale:** Display names can be changed or copied; user IDs cannot. Addresses "an approval 
  from anyone other than @dylrei does not count".
- **Consequences:** The map must be kept current as Operators join. An Operator can join the 
  conversation without being able to approve. A future update is expected to move approvers into 
  `council/ROLES.md` (the Approver column); the code SHOULD look up approvers in one place so only 
  that lookup changes. Easy to reverse.

### D3: One request message, one thread
- **Decision:** The agent MUST post one top-level request message in the dedicated channel, and the 
  whole interaction MUST take place in that message's thread. Messages outside the thread MUST be 
  ignored. Messages MUST name the speaking agent by its Agent Identifier, since all agents post 
  through one Slack app (INFRA D5).
- **Options considered:** A single thread; free conversation in the channel.
- **Rationale:** Gives each interaction a clear scope and a single link for the record.
- **Consequences:** Easy to reverse.

### D4: Two-stage approval, exact-phrase confirmation
- **Decision:** 
  1. The Operator replies in the thread; the agent classifies the reply as approval, refusal, or a 
     request for changes.
  2. On approval, the agent restates exactly what it will do (tag the Release, set it to RELEASED, 
     write back its record, set its step documents to COMPLETED) and MUST act only after a reply 
     from the approver of exactly `confirm <release-tag>` (e.g. `confirm 0.1.0`).
- **Options considered:** Exact phrase; agent judgment at both stages; Slack interactive buttons.
- **Rationale:** The irreversible step must not depend on interpretation. Buttons need 
  interactivity setup the canary does not need.
- **Consequences:** Easy to change later (e.g. to buttons).

### D5: Wait time, default 60 minutes
- **Decision:** The wait time for a reply MUST be set when the request starts, defaulting to 60 
  minutes. When it runs out, the agent MUST record "no reply" in the Release document and stop.
- **Options considered:** A configurable timeout with a default; waiting indefinitely.
- **Rationale:** Makes "no reply" a concrete outcome, as the Intent requires.
- **Consequences:** Easy to reverse.

### D6: What is recorded, and where
- **Decision:** The outcome MUST be recorded in a new "Release Approval" section of the Release 
  document, after Validation: a short summary, the verbatim approval (or refusal) and 
  confirmation messages with the author's Slack user ID and timestamps, and a link to the thread.
- **Options considered:** A new "Release Approval" section; the Validation section.
- **Rationale:** Keeps the record in the repository so Slack is not the only record, and keeps it 
  separate from Validation, which judges the Release Candidate.
- **Consequences:** Adds a section to the Release document format, which METHOD owns 
  (METHOD D4).

### D7: The agent classifies the first reply; code checks the Confirmation
- **Decision:** The agent in the session MUST judge the first reply (approval, refusal, or request 
  for changes). If the reply is unclear, the agent MUST ask in the thread, and the unclear reply 
  MUST NOT count as an approval. The Confirmation (D4 stage 2) MUST be checked by code as an exact 
  match.
- **Options considered:** Agent judgment for stage 1 and exact match for stage 2; exact phrases at 
  both stages.
- **Rationale:** Free replies are natural for the Operator, and the irreversible gate does not rely 
  on judgment.
- **Consequences:** Easy to tighten later.

### D8: Three commands the agent drives
- **Decision:** The agent MUST conduct the interaction through three commands: `post` (start the 
  request, or reply in its thread); `await` (wait for the next thread message from a given 
  Operator Handle, with a timeout and an optional exact-match `--expect`); and `record` (write the 
  Release Approval section).
  `await` MUST ignore messages older than the agent's latest message in the request thread, 
  because Slack can deliver events sent before `await` started (INFRA D4). This also keeps a 
  redelivered approval from being reported while the agent waits for the Confirmation.
- **Options considered:** Three primitives the agent drives; one command that runs the whole flow.
- **Rationale:** Stage 1 needs the agent's judgment (D7), so one command cannot run the whole flow. 
  The exact-match gate stays in code through `await --expect`.
- **Consequences:** The command interface is what Plans and Requirements build against.

### D9: Boundary refinement: INFRA / INTR
- **Decision:** This refines the `INFRA / INTR` boundary in `council/projects/BOUNDARIES.md`:
  - INFRA owns the Socket Mode connection, the Slack adapter, the Event, and the Router.
  - INTR owns posting to Slack, the Operator Handle to Slack user ID map, and the approval rules.
  - `await` is an INTR command built on an INFRA Subscription.
- **Options considered:** Refine the boundary now; leave it at "receiving and routing" versus "the 
  conversation".
- **Rationale:** Posting and the identity map sit between "receiving events" and "the 
  conversation"; naming their owner prevents both Projects building them.
- **Consequences:** When this document is Accepted, the refinement MUST be recorded in 
  `BOUNDARIES.md`. Also recorded as INFRA D6.

## Hazards and Guardrails
- *Act only on an unmistakable approval; restate and confirm before acting:* D4, D7.
- *An approval from anyone other than @dylrei does not count:* D2.
- *If approval does not come, record the outcome and stop:* D4 (refusal, changes), D5 (no reply), 
  D6.
- *The approval and conversation are recorded in the Release document:* D6.

## Terms
- **Request message:** the top-level message the agent posts to start an interaction.
- **Request thread:** the Slack thread under the request message; the scope of the interaction.
- **Approval:** the approver's reply that the agent classifies as authorizing completion.
- **Confirmation:** the approver's exact `confirm <release-tag>` reply after the agent restates 
  what it will do. Only an approval followed by a confirmation authorizes completion.
- **Approver:** an Operator listed under `approvers` in `council/slack.yaml` (in 0.1.0, @dylrei 
  only), identified by Slack user ID.

## Prototypes
- `agent/0.1.0/prototype-slack-roundtrip` (`src/council_monorepo/prototype_slack_roundtrip.py`, 
  on that branch only), run 2026-12-12: does Socket Mode deliver thread replies with the author's Slack user ID, and can 
  the app post in the dedicated channel? Shared with INFRA.
  - **Settled:** yes to both. The app posted the request message in the dedicated channel. The 
    Operator's thread reply arrived with Slack user ID `U0CKLG30DRR`, matching the 
    `council/slack.yaml` entry for @dylrei (D2), and with the request message's `thread_ts` (D3). 
    The Operator's message outside the thread was told apart and ignored.
  - **Run 2 (2026-12-12):** with the listener connected, an off-thread message was ignored, two 
    thread replies from @dylrei counted, and an edit was ignored. A reply posted while no listener 
    was running was delivered when the next one connected.
  - Results on edits, duplicates, delivery order, and redelivery are recorded in INFRA.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: yes. D2 now says `council/slack.yaml` lists the Operator 
  Handles whose approval counts under `approvers`, and the code checks approvals against that list 
  rather than a hard-coded handle; Terms defines Approver the same way. 
  (Q2, @dylrei :: Hamilton 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-12 11:48)
- Resolved by the Operator in session: yes. D8 now says `await` MUST ignore messages older than 
  the agent's latest message in the request thread, rather than older than the request message, 
  so a redelivered approval is not reported during the wait for the Confirmation. 
  (Q1, @dylrei :: Hamilton 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-12 11:36)

## Future
