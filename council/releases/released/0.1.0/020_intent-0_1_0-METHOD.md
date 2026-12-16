---
name: 0_1_0-METHOD
status: COMPLETED
project: METHOD
release: 0.1.0
description: >-
  Intent for METHOD in Release 0.1.0
---
# Intent for METHOD in Release 0.1.0

## Goals
- Establish a process for completing a Release, started by an Operator's approval.
- Establish, in writing, a process for approving the completion of a Release step.

## Scope and Priorities
1. **Completing a Release.** In this Release, "approval for a Release" means an Operator 
   authorizing the Release to be completed: tagged, set to RELEASED, and its record written back. 
   It does not mean accepting the Release plan, which is still done by a codeowner approving its 
   pull request. This process must work end to end, with the approval obtained through Slack 
   (see INTR). Completing a Release means all of the following:
   - tagging the Release
   - setting its status to RELEASED
   - writing the finalized information back to the plan in `council/releases/`
   - setting the Release's step documents to COMPLETED

   Who writes the information back is still open (Q14 in `METHODOLOGY.md`).

   Release 0.1.0 goes through every step, including Verification, Release Candidate, and 
   Validation, before approval is requested. The documents for those steps can be short.
2. **Approving a step.** The process is written down, but does not need to work end to end 
   through Slack in this Release. A step is still accepted by a codeowner approving the step's 
   pull request.

Only @dylrei's approval counts in this Release.

## Tradeoffs and Options Considered
- **Step approval written, not built.** The Completion Criteria test only Release approval, so 
  only that path is built. This keeps the canary small; step approval can be built once the 
  Release path has shown what works.
- **One named approver, not a general rule.** A general rule for who may approve (possibly tied 
  to the empty Approver column in `council/ROLES.md`) is left to a later Release.
- **Every step, not a shortcut.** Skipping Verification, Release Candidate, and Validation would 
  make the canary faster, but finding gaps in the methodology is a goal of this Release, and those 
  steps are closest to "completing a Release".

## Hazards and Guardrails
- Tagging a Release and marking it RELEASED are visible to others and hard to undo. The agent 
  acts only on an unmistakable approval, restates exactly what it will do, and gets a 
  confirmation before acting.
- An approval from anyone other than @dylrei does not count.
- If approval does not come (a no, a request for changes, or no reply), the agent records the 
  outcome in the Release document and stops: nothing is tagged and no status changes. What 
  happens next is the Operator's decision.
- The approval and the conversation that led to it are recorded in the repository, in the 
  Release document, as part of the design history.

## Open Questions

## Proposals

## Discussion

## Future
