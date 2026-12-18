---
name: 998_1_0-UATX
status: COMPLETED
project: UATX
release: 998.1.0
description: >-
  Intent for UATX in Release 998.1.0, the only minor Release of 999.0.0 in Release 0.3.0's UAT
---
# Intent for UATX in 998.1.0

Release 998.1.0 delivers UATX "Greeting", and it is 999.0.0's only minor Release (Release 
998.1.0, "Goals"). 998.1.0's Intent is the Accepted Intent for UATX in 999.0.0 
(`council/artifacts/020_intent/999_0_0-UATX.md`, status `WIP`), and this document does not 
restate it.

## Goals
- Deliver UATX "Greeting": `council_monorepo.uatx.greet()` returns `Hello from UATX` (999.0.0 
  Intent, "Goals"; Release 998.1.0, "Completion Criteria").

## Scope and Priorities
- As in 999.0.0's Intent, "Scope and Priorities". 998.1.0 is the one minor Release named there, 
  so it covers "Greeting" in full and nothing else.

## Tradeoffs and Options Considered
- **Referring to 999.0.0's Intent.** METHODOLOGY "Intent" lets a minor Release's Intent refer to 
  its major release's Accepted Intent for whatever has not changed, and Release 998.1.0 says its 
  Intent MAY be little more than that reference. The reference was checked against Release 
  998.1.0 and `council/projects/uatx-trivial.md`, and it still holds:
  - 999.0.0's Intent is Accepted (`WIP`) and has no Open Questions.
  - 998.1.0 delivers the same single feature, "Greeting", with the same output, 
    `Hello from UATX`.
  - 999.0.0's Intent already names 998.1.0 as the minor Release that delivers "Greeting", and 
    names 998.1.0's Validation (the one-step UAT script in its Release document) as the 
    confirmation.
  - Nothing new has been added to scope since 999.0.0's Intent was Accepted.

## Hazards and Guardrails
- As in 999.0.0's Intent, "Hazards and Guardrails". 998.1.0's work also stays on 
  `agent/uat/998.1.0/...` branches, and its Release Branch merges back into 
  `agent/uat/999.0.0/plans` (Release 998.1.0, "Included Work").

## Open Questions

## Proposals

## Discussion
- Written without `grilling`: the external skills submodule 
  (`council/repos/external/mattpocock-skills/`) is not initialized in this clone, and the 
  Operator decided in session that the UAT continues without it. The step branch already 
  existed, created by Enoch as METHODOLOGY says, so `start-step` was not run. (@dylrei :: 
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 01:01)

## Future
