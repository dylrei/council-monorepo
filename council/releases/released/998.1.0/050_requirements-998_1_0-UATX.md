---
name: 998_1_0-UATX
status: COMPLETED
project: UATX
release: 998.1.0
description: >-
  Requirements for UATX in Release 998.1.0, the only minor Release of 999.0.0 in Release 0.3.0's UAT
---
# Requirements for UATX in 998.1.0

## Context
Responds to the Accepted Plans `040_plans/998_1_0-UATX.md` (`T1`, which is 999.0.0 Plans `T1` by 
reference) and Design Choices `030_design_choices/998_1_0-UATX.md` (D1, which adopts 999.0.0's 
`UATX D1` by reference). "`UATX D1`" below names 999.0.0's D1.

No earlier or enclosing Release has a Requirements document to refer to: 999.0.0 is a major 
release, and its steps stop at Plans, which decomposes it into minor Releases that each run every 
step (`METHODOLOGY.md` "Plans and Schedules"). This document therefore states its one requirement 
itself rather than referring to 999.0.0's.

The test is written in this step in `src/council_monorepo/tests/uatx/test_998_1_0_t1_greeting.py`, 
named after the requirement it verifies, and marked `xfail(strict=True)` until Implementation makes 
it pass and removes the marker. It imports `council_monorepo.uatx` inside the test, so the module's 
absence before Implementation is an expected failure rather than a collection error.

## Requirements
### T1: Greeting
- **R1** `council_monorepo.uatx.greet()`, called with no arguments, MUST return the string 
  `Hello from UATX`, exactly.
  - **Decisions:** `UATX D1`
  - **Verified by:** automated test (`test_r1_greet_returns_hello_from_uatx`); the one-step UAT 
    script in Release 998.1.0's "Validation" exercises the same call in Validation, not here

## Terms
- As in 999.0.0's Design Choices, "Terms".

## Open Questions

## Proposals

## Discussion
- Written without `grilling`: the external skills submodules 
  (`council/repos/external/mattpocock-skills/`, `council/repos/external/superpowers/`) are not 
  initialized in this clone, and the Operator decided in session that the UAT continues without 
  them. R1 comes from a manual reading of 998.1.0's Plans and Design Choices, 999.0.0's D1, and 
  Release 998.1.0's Completion Criteria; no question blocks the step. The step branch was created 
  with `start-step`. (@dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 01:11)

## Future
