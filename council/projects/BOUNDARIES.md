---
name: boundaries
status: REVIEW
description: Establishes boundaries between interacting or overlapping Projects and how agents 
  apply them.
---

# Project Boundaries

## How to Use This File
A boundary says which Project owns a responsibility that more than one Project touches. 

This file is the canonical place where boundaries are recorded, though boundaries MAY be refined by 
Design Choices. When Design Choices that include boundary-refining decisions are Accepted, their 
decisions MUST be recorded in this document.

Each boundary appears once, as a heading under "Boundaries" that names the Projects it covers by 
their `code` (e.g. `INFRA / INTR`).

When working on a Project, a Council Agent:
  - MUST apply every boundary whose heading includes that Project's `code`.
  - MUST NOT plan, propose, or build work that a boundary assigns to another
    Project. If that work is needed, the agent SHOULD raise it with the Operator as a need of 
    the owning Project.
  - MUST NOT record a boundary anywhere else (except Design Choices, as noted above). If it finds 
    one in another file, it SHOULD raise it with the Operator so it can be moved here.
  - SHOULD raise with the Operator any responsibility that more than one Project touches and no
    boundary covers, as a possible new boundary, rather than deciding ownership itself.
  - MUST treat this file as authoritative if a Project file contradicts it.

## Boundaries
### INFRA / INTR 
  - INFRA owns receiving and routing events: the Socket Mode connection, the Slack adapter, the 
    Event, and the Router.
  - INTR owns the conversation and its rules once an agent is engaged, including posting to Slack, 
    the Operator Handle to Slack user ID map, and the approval rules.
  - INTR's `await` command is built on an INFRA Subscription.
  - Refined by Design Choices for 0.1.0: INFRA D6, INTR D9.

### AUTO / INFRA
  - INFRA owns the Event, the Router, Subscriptions, and the Slack adapter with its Socket Mode 
    connection.
  - AUTO owns running the Listener as one long-running service in its own container, with a 
    health check and restart policy, and Dispatch, which starts agent sessions for routed 
    Events ("Listener and Dispatch").
  - AUTO owns the GitHub adapter, which turns PR review comments and approvals into Events. AUTO 
    MAY extend the Event and Router to carry them, but MUST NOT change how existing Slack Events 
    are received or routed.
  - Any overlap or conflict between AUTO and INFRA is resolved in favor of AUTO: AUTO owns the 
    contested responsibility, and MAY change the INFRA pieces it covers as AUTO work, without 
    bringing INFRA into the Release.
  - Refined by Design Choices for 1.0.0: AUTO D3 (the Listener runs in its own container and hands 
    Events to Dispatch only through the queue), D16 (one Listener receives every Slack Event, and 
    `await` reads Slack Events from the Listener's log instead of its own connection), D4 (Events 
    are persisted in a durable file queue, superseding INFRA D7's "Events MUST NOT be 
    persisted"), and D5 and D33 (AUTO's GitHub adapter polls as the Council GitHub App and filters 
    its input).

### AUTO / INTR
  - INTR owns posting to Slack, the Operator Handle to Slack user ID map, the approval rules, 
    and `await`.
  - AUTO owns replies posted to GitHub PR threads, the Operator Handle to GitHub login map (e.g. 
    `council/github.yaml`), and the rule that only mapped Operators' comments are acted on.
  - AUTO uses INTR's `post` and `await` (e.g. for Operator notification).
  - Any overlap or conflict between AUTO and INTR is resolved in favor of AUTO: AUTO owns the 
    contested responsibility, and MAY change the INTR pieces it covers as AUTO work, without 
    bringing INTR into the Release.
  - Refined by Design Choices for 1.0.0: AUTO D16 (`await` keeps its interface and filters but 
    reads Slack Events from the Listener), D9 (step approvals from GitHub are AUTO's, not INTR's 
    approval rules), D11 (the launcher asks the Operator with INTR's `post` and `await`), D20 
    (headless sessions notify with INTR's `post`), and D27 (the Operator Handle to GitHub login 
    map is `council/github.yaml`).
  - Refined by Design Choices for 0.4.0: AUTO D2 (with no terminal, the launcher starts nothing 
    and says why; it no longer asks the Operator with INTR's `post` and `await`, replacing 1.0.0 
    AUTO D11).

## Open Questions

## Proposals

## Discussion
- Adopted, with the Operator's addition in session that any overlap or conflict between AUTO and 
  INFRA, or AUTO and INTR, is resolved in favor of AUTO. "Boundaries" now has "AUTO / INFRA" and 
  "AUTO / INTR"; AUTO MAY change the INFRA and INTR pieces a contested responsibility covers, as 
  AUTO work. Because of that rule, "AUTO / INTR" no longer says AUTO uses `post` and `await` 
  "without changing them". (P1, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:06)
- Resolved by adopting P1. The connection `await` uses overlaps AUTO's single Listener, so AUTO 
  owns the change that has `await` receive its Events from the Listener, under both "AUTO / 
  INFRA" and "AUTO / INTR". (Q1, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:06)
- Resolved by adopting P1. INTR keeps its existing approval rules; approvals AUTO adds (step 
  approvals from GitHub, "Approving a Step") overlap them and so are AUTO's, under "AUTO / INTR". 
  (Q2, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:06)
- Resolved by adopting P1. Changes to the Slack adapter that a long-running Listener needs (e.g. 
  a dropped connection, redelivered events) MAY be made by AUTO, under "AUTO / INFRA". (Q3, 
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:06)
- Resolved by the Operator in session: P2's D3 summary now says the Listener runs in its own 
  container and hands Events to Dispatch only through the queue; the single-Listener summary moved 
  to D16. (Q4, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 23:38)
- Resolved by the Operator in session: P2's "AUTO / INTR" line now also lists D9 (step approvals 
  from GitHub are AUTO's) and D11 (the launcher asks with INTR's `post` and `await`). (Q5, 
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 23:38)
- Adopted, with Q4 and Q5 written in. "AUTO / INFRA" and "AUTO / INTR" now each end with a 
  "Refined by Design Choices for 1.0.0" line recording the Accepted AUTO Design Choices that 
  refine them, as "How to Use This File" requires. (P2, @dylrei :: Jefferson 0.1.0 / Claude Opus 
  5.5 2026-12-15 23:40)
- Recorded AUTO D2 of the Accepted Design Choices for 0.4.0 (PR #45) under "AUTO / INTR", as "How to 
  Use This File" requires, and removed the Usage Check as an example of AUTO using INTR's `post` and 
  `await`. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 23:34)

## Future
