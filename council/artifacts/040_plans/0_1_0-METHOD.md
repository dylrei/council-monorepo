---
name: 0_1_0-METHOD
status: REVIEW
project: METHOD
release: 0.1.0
description: >-
  Plans for METHOD in Release 0.1.0
---
# Plans for METHOD in 0.1.0

## Context
Responds to the Accepted Design Choices `030_design_choices/0_1_0-METHOD.md`: the Release Approval 
section and a deterministic, all-or-nothing `make complete-release` script. The process for 
approving a step (`METHOD D8`) is written, not built, and needs no ticket.

## Tickets
### T1: Release Approval section
- **Delivers:** a "Release Approval" section after Validation in the Release document format and 
  in the 0.1.0 working copy, holding the record described in `INTR D6`.
- **Decisions:** `METHOD D4`
- **Blocked by:** None
- **Estimate:** less than 1 session

### T2: `complete-release` checks
- **Delivers:** `make complete-release TAG=<release-tag>` checks that the working tree is clean, 
  the branch is `agent/<release-tag>/rc`, the Release working copy is `TESTING`, every step 
  document of the Release is `ACTIVE`, and the tag does not exist. It reports each failed check and 
  changes nothing. Verifiable on any branch without risk.
- **Decisions:** `METHOD D7`
- **Blocked by:** None
- **Estimate:** 1 session

### T3: `complete-release` actions
- **Delivers:** when every check passes, the script sets the Release working copy to `RELEASED`, 
  sets the Release's step documents to `COMPLETED`, copies the working copy into the plan in 
  `council/releases/` with `status: RELEASED`, makes one commit, and tags it exactly 
  `<release-tag>`. The Operator pushes.
- **Decisions:** `METHOD D1`, `METHOD D3`, `METHOD D5`, `METHOD D6`
- **Blocked by:** `T2`
- **Estimate:** 1 session

## Tranches and Sequence
### Tranche A: Record format
- **Tickets:** `T1`
- **Done when:** the Release format and the 0.1.0 working copy have a Release Approval section.
- **Why this order:** `INTR T3` is blocked by it.

### Tranche B: Completion script
- **Tickets:** `T2`, `T3`
- **Done when:** on a test repository, the script refuses when any check fails and otherwise 
  completes a Release in one commit and one tag.
- **Why this order:** checks first, so the irreversible actions are only built on top of a 
  working refusal path. `INTR T4` is blocked by `T3`.

## Dependencies
- `T1` edits `METHODOLOGY.md` (Release sections) and the Release plan template, where Hamilton has 
  no role; an Operator or Jefferson makes those edits. The 0.1.0 working copy is in Hamilton's 
  grant.
- Running the completion for real needs an agent with Author Role on `agent/0.1.0/rc`, the Release 
  working copy, the plan in `council/releases/`, and every step document, and someone to set 
  `TESTING` after Verification (`METHOD D2`; Q1 in the Design Choices document, tabled). Building 
  and testing `T2` and `T3` does not need these grants.
- The stack MUST be merged up to `agent/0.1.0/rc` before completion (`METHOD D6`).

## Risks
- Until the completion grants are decided, the last Completion Criterion ("Agent acts on 
  approval") cannot be met.
- A completion bug is hard to undo once the tag is pushed; testing on a throwaway repository 
  reduces this.

## Open Questions

## Proposals

## Discussion

## Future
