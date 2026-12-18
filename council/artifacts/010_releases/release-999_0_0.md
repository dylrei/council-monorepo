---
name: release-999_0_0
tag: 999.0.0
status: WIP
description: >-
  The working copy for Release 999.0.0, the trivial major release of Release 0.3.0's UAT
---

# Release 999.0.0

## Goals
1. To deliver UATX "Greeting" through one minor Release, 998.1.0, to exercise AUTO "UAT
   Isolation"

## Included Work
### UATX
 - Greeting

999.0.0 is decomposed into one minor Release, 998.1.0, which carries "Greeting". Its
`agent/uat/999.0.0/rc` stacks on `agent/uat/0.3.0/main`, which stands in for `main`.

## Completion Criteria (Definition of "Done")
 - Release 998.1.0 is completed, delivering "Greeting"

In Release 0.3.0's UAT, only 999.0.0's Intent, Design Choices, and Plans run; its own
Verification, Validation, and completion are out of scope, and `uat-cleanup` deletes what is left.

## Intent

## Design Choices

## Plans

## Requirements

## Implementation

## Verification

## Release Candidate

## Validation
Mode: User Acceptance Testing, a one-step UAT script: the Operator runs `uv run python -c "from
council_monorepo.uatx import greet; print(greet())"` and sees `Hello from UATX`.

## Release Approval

## Open Questions

## Proposals

## Discussion

## Future
