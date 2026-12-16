---
name: 1_0_0-AUTO
status: REVIEW
project: AUTO
release: 1.0.0
description: >-
  Intent for AUTO in Release 1.0.0
---
# Intent for AUTO in Release 1.0.0

## Goals
- An Operator can take a Release from an approved plan to completion while agents do the work of 
  each step. Agents are driven by Tasks and orchestrated by Enoch, and the Operator mainly answers 
  questions, adopts or rejects proposals, and approves steps, in GitHub and Slack, instead of 
  starting and steering every session by hand.
- As a canary, the work finds the gaps in the Council Methodology and Framework. Each gap found in 
  any step of 1.0.0 or its minor Releases becomes a Proposal in AUTO, not a work-around.
- Success means a thrown-away UAT in which a trivial three-feature release goes from plan to 
  completion through GitHub and Slack, and Release 0.1.0 completed with the new tooling. The 
  Release's Completion Criteria give the details.

## Scope and Priorities
- **In scope:** all 15 features listed for AUTO in the Release. None is deferred.
- **Out of scope (AUTO leaves these for later):**
  - Acting on PR comments that are not on a question or proposal. They get a reply saying they 
    are not supported.
  - Operator notification channels other than Slack.
  - Starting agents other than Enoch through the usage launcher.
  - Use cases for devcontainers beyond the default (`INDEX=0`).
- **Priorities:** build first the features that speed up later development. The Plans step sets 
  the order of the minor Releases and records why. The Release already commits to two points: the 
  first minor Release (0.2.0) builds "Archive a Release's Step Documents", "Completing a Release", 
  and the way release tooling logs a tag command instead of tagging, so that 0.1.0 is completed 
  early; and Devcontainer and UAT Isolation come early, so later minor Releases can validate under 
  them.
- **One Intent for the major release:** each 0.Y.0 minor Release is expected to use this Intent 
  as it is, rather than write its own.
- **Project boundaries:** "Listener and Dispatch" and "GitHub Interaction Support" change and 
  extend pieces that INFRA (receiving and routing events) and INTR (posting to Slack) own today. 
  AUTO builds these changes in 1.0.0, on top of the existing INFRA and INTR pieces, as AUTO work: 
  where AUTO overlaps INFRA or INTR, AUTO owns the overlap and may change their pieces without 
  bringing INFRA or INTR into the Release ("AUTO / INFRA" and "AUTO / INTR" in 
  `council/projects/BOUNDARIES.md`).

## Tradeoffs and Options Considered
- **One agent session at a time.** Enoch runs one session at a time and Dispatch queues the rest. 
  This is simpler and avoids agents colliding (e.g. two pushing Tasks at once), at the cost of 
  throughput.
- **Permissive containers, fenced in.** Devcontainers grant agents far more freedom than a 
  personal computer would, in exchange for isolation: each has its own clone, its own credentials, 
  and network access limited to an allowlist.
- **Polling GitHub.** Devcontainers accept no inbound connections, so new PR comments and 
  approvals are found by polling (or through a relay), accepting some delay.
- **Usage from a cache.** Nothing reports plan usage before a session starts, so the launcher 
  reads what the last session recorded. It can be out of date, and a session that hits the limit 
  simply stops.
- **UAT in this repo, thrown away.** A UAT runs here on its own branches and is cleaned up 
  afterwards, rather than in a separate repository, so it tests the real setup without touching 
  `main` or real tags.

## Hazards and Guardrails
- The repository is public and a PR comment becomes a prompt. Only comments from GitHub accounts 
  mapped to Operators are acted on; all others are ignored.
- Merging is hard to undo. Enoch merges only PRs a codeowner has approved, and never pushes to 
  `main`.
- A UAT never tags the repo and never touches `main`; it logs the tag commands it would have run.
- Above 95% of plan usage, an agent does not start without the Operator's permission.
- A Task assigns work but grants no role or permission. An agent that lacks the role for a Task's 
  work reports that rather than doing it.
- Agents stop and report a gap rather than work around it.

## Open Questions

## Proposals

## Discussion

## Future
