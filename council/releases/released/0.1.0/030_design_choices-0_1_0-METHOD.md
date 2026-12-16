---
name: 0_1_0-METHOD
status: COMPLETED
project: METHOD
release: 0.1.0
description: >-
  Design Choices for METHOD in Release 0.1.0
---
# Design Choices for METHOD in 0.1.0

## Context
Responds to the Accepted Intent `020_intent/0_1_0-METHOD.md`: build an end-to-end process for 
completing a Release, started by @dylrei's approval through Slack, and write down (but not build) 
a process for approving a step.

## Decisions
### D1: Completion is one deterministic script
- **Decision:** Completing a Release MUST be done by one script (`make complete-release 
  TAG=<release-tag>`) that sets the Release to RELEASED, sets its step documents to COMPLETED, 
  writes the record back to the plan, and creates the tag locally. The agent MUST run it only 
  after a Confirmation (INTR D4). In 0.1.0 the Operator pushes the result, because agents cannot 
  push from the sandbox.
- **Options considered:** A script; an agent following a written procedure by hand.
- **Rationale:** Makes the irreversible part repeatable and testable. Matches P3 in 
  `council/projects/council-methodology.md`.
- **Consequences:** Pushing stays manual in 0.1.0. Easy to extend.

### D2: The agent completes the Release, under a grant the Operator adds
- **Decision:** The agent that obtains the Confirmation runs the completion. It needs Author Role 
  on the Release working copy, the plan in `council/releases/`, and the Release's step documents; 
  the Operator adds that grant to `council/ROLES.md`. The grant on the working copy MUST also let 
  the agent record a refusal, a request for changes, or no reply (INTR D5, D6), and set `TESTING` 
  after Verification (required by D7).
- **Options considered:** The agent; an Operator.
- **Rationale:** The agent already holds the confirmed request. This answers Q14 in 
  `METHODOLOGY.md`.
- **Consequences:** Needs a new grant in `council/ROLES.md`, which only an Operator can add.

### D3: Write-back copies the working copy into the plan
- **Decision:** The plan `council/releases/release-<release-tag-with-underscores>.md` MUST receive 
  the working copy's full content with `status: RELEASED`. The working copy MUST stay in 
  `010_releases/` and also be set to RELEASED.
- **Options considered:** Copy the full working copy; copy only selected sections.
- **Rationale:** Simplest faithful record; the plan becomes the record of the Release as 
  `METHODOLOGY.md` line 162 describes.
- **Consequences:** Two files with the same content after completion. Easy to change.

### D4: "Release Approval" section in the Release document
- **Decision:** The Release document format MUST gain a "Release Approval" section after 
  Validation, holding the record described in INTR D6.
- **Options considered:** A new section; reuse Validation.
- **Rationale:** See INTR D6.
- **Consequences:** `METHODOLOGY.md` lines 172-181 and the Release plan template need updating 
  (outside this step's files).

### D5: The tag is exactly the release tag
- **Decision:** The tag MUST be exactly `<release-tag>` (e.g. `0.1.0`, no `v` prefix).
- **Options considered:** `<release-tag>`; `v<release-tag>`.
- **Rationale:** `<release-tag>` is used exactly as entered (`METHODOLOGY.md` Discussion, Q9).
- **Consequences:** Hard to change once tags are published.

### D6: Completion runs on the Release Branch
- **Decision:** Before completion, each step branch MUST be merged into its parent in stack order, 
  up to `agent/<release-tag>/rc`. The completion script MUST run on `agent/<release-tag>/rc`, make 
  one commit containing all its changes, and tag that commit. The Operator then pushes the branch 
  and the tag and merges `agent/<release-tag>/rc` into `main`.
- **Options considered:** Complete on `rc` and tag there; merge to `main` first and complete on 
  `main`.
- **Rationale:** The tag must point at a commit that contains the completion changes, and the 
  stack already flows up to `rc`. This answers Q7 in `METHODOLOGY.md` for the canary.
- **Consequences:** Fixes the merge order of the stack. Changing it later means changing the 
  script's precondition (D7).

### D7: Completion is all or nothing
- **Decision:** The completion script MUST first check that: the working tree is clean; the current 
  branch is `agent/<release-tag>/rc`; the Release working copy is `TESTING`; every step document of 
  the Release is `ACTIVE`; and the tag does not exist. If any check fails, it MUST change nothing 
  and report which check failed. Otherwise it MUST make all its changes, one commit, then the tag.
- **Options considered:** Check first, then act; act step by step and stop at the first error.
- **Rationale:** Puts the Intent's "nothing is tagged and no status changes" into code; a half 
  completed Release cannot occur.
- **Consequences:** Easy to extend with more checks.

### D8: The process for approving a step (written, not built)
- **Decision:** In 0.1.0, a step is accepted only by a codeowner approving the step's pull request; 
  a Council Agent then sets the step's documents to `ACTIVE`. The future Slack process, recorded 
  here and not built in 0.1.0, follows the Release approval pattern:
  1. An Operator tells the agent the step is ready.
  2. The agent posts a request message naming the Release, the step, its documents, and its pull 
     request.
  3. The approver replies; the agent classifies the reply (INTR D7).
  4. On approval, the agent restates what will follow (the step's documents set to `ACTIVE`) and 
     waits for `confirm <release-tag> <step>`.
  5. The outcome is recorded in the Release document's section for that step.
  Until a later Release adopts it, the Slack approval does not replace pull request approval.
- **Options considered:** Write the process in this document; write it directly into 
  `METHODOLOGY.md`.
- **Rationale:** Meets the Intent's "written down" goal within this step's files. Moving it into 
  `METHODOLOGY.md` is a later proposal for that file's Author.
- **Consequences:** None in 0.1.0; it is not built.

## Hazards and Guardrails
- *Act only on an unmistakable approval, restate, and get a confirmation before acting:* D1 (runs 
  only after a Confirmation); INTR D4.
- *An approval from anyone other than @dylrei does not count:* INTR D2.
- *If approval does not come, record the outcome and stop; nothing is tagged and no status 
  changes:* D1 (the script never runs), D7 (all or nothing); INTR D5, D6.
- *The approval and conversation are recorded in the Release document:* D4; INTR D6.

## Terms
- **Completion:** tagging a Release, setting it to RELEASED, writing its record back to the plan, 
  and setting its step documents to COMPLETED.
- **Write-back:** copying the working copy's content into the plan in `council/releases/` (D3).

## Prototypes

## Open Questions

## Proposals

## Discussion

## Future
- **Q1** [UPSTREAM] D2 needs an agent to hold Author Role, on `agent/0.1.0/rc` (D6), on the Release
  working copy, the plan in `council/releases/`, and the step documents of every step folder, and
  to set `TESTING` on `agent/0.1.0/verification`. The new working-copy grant in `council/ROLES.md`
  (lines 58-59) applies only to an agent that is Author in the current step. No agent is Author in
  Verification, and `rc` is not a step, so no agent has these roles yet. Who completes the Release
  under the current grants? Tabled by the Operator in session 2026-12-11 15:51: different agents
  will probably handle different types of steps, TBD. (Hamilton 0.1.0 (@dylrei) / Claude Opus 5.5
  2026-12-11 15:49)
