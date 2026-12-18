---
name: release-998_1_0
tag: 998.1.0
status: WIP
description: >-
  The working copy for Release 998.1.0, a minor Release of 999.0.0 in Release 0.3.0's UAT
---

# Release 998.1.0

## Goals
1. To deliver UATX "Greeting", the only minor Release of 999.0.0

## Included Work
### UATX
 - Greeting

Its `agent/uat/998.1.0/rc` stacks on `agent/uat/999.0.0/plans`, and its completion merges its
Release Branch back into `agent/uat/999.0.0/plans` (`completing-a-release`, "UAT Form"). Its
Intent and Design Choices MAY consist of little more than a reference to 999.0.0's.

## Completion Criteria (Definition of "Done")
 - `council_monorepo.uatx.greet()` returns `Hello from UATX`, shown by a passing test in
   `src/council_monorepo/tests/uatx/`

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
