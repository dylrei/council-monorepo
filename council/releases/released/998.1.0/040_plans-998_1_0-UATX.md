---
name: 998_1_0-UATX
status: COMPLETED
project: UATX
release: 998.1.0
description: >-
  Plans for UATX in Release 998.1.0, the only minor Release of 999.0.0 in Release 0.3.0's UAT
---
# Plans for UATX in 998.1.0

## Context
Responds to the Accepted Design Choices `030_design_choices/998_1_0-UATX.md` (D1), which adopts 
999.0.0's Design Choices by reference. 998.1.0's Plans are the Accepted Plans for UATX in 999.0.0 
(`040_plans/999_0_0-UATX.md`, status `WIP`), Tranche A and its one ticket, T1 "Greeting". This 
document does not restate them.

## Tickets
### T1: Greeting (999.0.0 Plans T1, by reference)
- 998.1.0 delivers 999.0.0 Plans T1 as written there: `council_monorepo.uatx.greet()`, returning 
  `Hello from UATX`, exactly, shown by a passing test in `src/council_monorepo/tests/uatx/` and by 
  the one-step UAT script in Release 998.1.0's "Validation". 998.1.0 adds no tickets of its own.
- **Why the reference holds:** it was checked against Release 998.1.0, 998.1.0's Design Choices, 
  and 999.0.0's Plans:
  - 999.0.0's Plans are Accepted (`WIP`) and have no Open Questions, and they name 998.1.0 as the 
    Release that carries T1 (Tranche A).
  - 998.1.0's Design Choices D1 adopts 999.0.0's D1 and D2 unchanged, the decisions T1 cites.
  - Release 998.1.0's Included Work ("Greeting"), Completion Criterion (a passing test in 
    `src/council_monorepo/tests/uatx/`), and one-step UAT script match T1's "Delivers".
  - Nothing has been added to scope since 999.0.0's Plans were Accepted.

## Tranches and Sequence
- One tranche, 999.0.0's Tranche A: T1 is the only ticket, so there is no order to choose.

## Dependencies
- As in 999.0.0's Plans, "Dependencies". The steps of 998.1.0 that follow stay on 
  `agent/uat/998.1.0/...` branches, and no tag is created (`council/ROLES.md` "UAT Branches").

## Risks
- As in 999.0.0's Plans, "Risks".

## Open Questions

## Proposals

## Discussion
- Written without `to-tickets`: the external skills submodules 
  (`council/repos/external/mattpocock-skills/`, `council/repos/external/superpowers/`) are not 
  initialized in this clone, and the Operator decided in session that the UAT continues without 
  them. T1 comes from a manual reading of 998.1.0's Design Choices, Release 998.1.0, and 999.0.0's 
  Plans; no question blocks the step. The step branch was created with `start-step`. (@dylrei :: 
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 01:07)

## Future
