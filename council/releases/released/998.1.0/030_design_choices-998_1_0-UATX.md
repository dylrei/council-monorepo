---
name: 998_1_0-UATX
status: COMPLETED
project: UATX
release: 998.1.0
description: >-
  Design Choices for UATX in Release 998.1.0, the only minor Release of 999.0.0 in Release 0.3.0's UAT
---
# Design Choices for UATX in 998.1.0

## Context
Responds to the Accepted Intent `020_intent/998_1_0-UATX.md`, which refers to 999.0.0's Intent: 
deliver UATX "Greeting". 998.1.0's Design Choices are the Accepted Design Choices for UATX in 
999.0.0 (`030_design_choices/999_0_0-UATX.md`, status `WIP`), and this document does not restate 
them.

## Decisions
### D1: 998.1.0 adopts 999.0.0's D1 by reference
- **Decision:** "Greeting" MUST be delivered as 999.0.0 Design Choices D1 says: 
  `council_monorepo.uatx.greet()`, taking no arguments and returning `Hello from UATX`, exactly, 
  with no other behavior. 998.1.0 adds no Design Choices of its own.
- **Options considered:** deciding "Greeting" afresh in 998.1.0, which 999.0.0's D2 decided 
  against.
- **Rationale:** METHODOLOGY "Intent" lets a document refer to an Accepted document of its 
  enclosing Release for whatever does not change, and 999.0.0's D2 says 998.1.0's Design Choices 
  SHOULD do so. The reference was checked against Release 998.1.0, 998.1.0's Intent, and 
  `council/projects/uatx-trivial.md`, and it still holds:
  - 999.0.0's Design Choices are Accepted (`WIP`) and have no Open Questions, and 999.0.0's Plans, 
    which build on them, are Accepted (`WIP`) too.
  - 998.1.0's Intent and Release document name the same single feature, "Greeting", with the same 
    output, `Hello from UATX`, and the same one-step UAT script, which calls 
    `council_monorepo.uatx.greet()` as D1 does.
  - 998.1.0's Completion Criterion, a passing test in `src/council_monorepo/tests/uatx/`, tests 
    the function D1 fixes and needs no further decision.
  - Nothing has been added to scope since 999.0.0's Design Choices were Accepted.
- **Consequences:** 998.1.0's Plans and Requirements build and test exactly 999.0.0's D1.
- **Boundaries:** as in 999.0.0's D1: UATX owns only `council_monorepo.uatx`.

## Hazards and Guardrails
- As in 999.0.0's Design Choices, "Hazards and Guardrails". 998.1.0's work also stays on 
  `agent/uat/998.1.0/...` branches, and its Release Branch merges back into 
  `agent/uat/999.0.0/plans` (Release 998.1.0, "Included Work").

## Terms
- As in 999.0.0's Design Choices, "Terms".

## Prototypes
None.

## Open Questions

## Proposals

## Discussion
- Written without `grilling`, `domain-modeling`, or `codebase-design`: the external skills 
  submodule (`council/repos/external/mattpocock-skills/`) is not initialized in this clone, and the 
  Operator decided in session that the UAT continues without it. D1 comes from a manual reading of 
  998.1.0's Intent, Release 998.1.0, 999.0.0's Design Choices and Plans, and 
  `council/projects/uatx-trivial.md`; no question blocks the step. The step branch was created 
  with `start-step`. (@dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 01:04)

## Future
