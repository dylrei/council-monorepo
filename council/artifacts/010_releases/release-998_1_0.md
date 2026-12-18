---
name: release-998_1_0
tag: 998.1.0
status: RELEASED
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
Completed. `090_verification/998_1_0-UATX.md` was Accepted on PR #41, approved by @dylrei on
2026-12-18 on its head commit `5052d6c`. UATX D1 (999.0.0's D1 by reference) conforms, and the
Completion Criterion is met (`test_r1_greet_returns_hello_from_uatx` passes). No Open Questions
were raised and no nonconformance was accepted.

## Release Candidate
Checked by `make-release` on the approved commit `4b8136d` (head of
`agent/uat/998.1.0/implementation`, PR #40, approved by @dylrei on 2026-12-18). No feature was
added or dropped in any step.

| Feature | Origin | Decided by | Traces to | Implemented | Evidence |
|---|---|---|---|---|---|
| UATX: Greeting (Included Work, and the Completion Criterion `greet()` returns `Hello from UATX`) | listed | Release 998.1.0 | D1, T1, R1 | yes | `test_r1_greet_returns_hello_from_uatx` passes with no `xfail` marker (`make test`: 273 passed); Ledger "T1: complete"; no live checks; no Open Questions |

All release-related work has been implemented. This is a UAT-form branch (`agent/uat/`), so no
tag was created or pushed (`council/ROLES.md`, "UAT Branches"). No `998.1.0-rc.<n>` tag exists,
so the serial is 1. The command that would have run:

```
git tag -a 998.1.0-rc.1 -m "Release candidate 998.1.0-rc.1" 4b8136da96147f9a5859060f98029374d3a3b35b
```

## Validation
Mode: User Acceptance Testing, a one-step UAT script: the Operator runs `uv run python -c "from
council_monorepo.uatx import greet; print(greet())"` and sees `Hello from UATX`.

Passed on 2026-12-18 01:44: @dylrei ran the script on `agent/uat/998.1.0/validation` and saw
`Hello from UATX` (`100_validation/998_1_0-validation.md`).

## Release Approval

### Approval (recorded 2026-12-18T18:12:31Z)
- **Outcome:** Approval
- **Summary:** @dylrei approved completing UAT minor Release 998.1.0 and confirmed with 'confirm 998.1.0'; UAT form, so no tag is made
- **Request thread:** https://harneycorp.slack.com/archives/C0CS0R73ATU/p1797616908538759?thread_ts=1797616908.538759&cid=C0CS0R73ATU
- **Approval** from Slack user `U0CKLG30DRR` at 2026-12-18T18:01:54Z (`ts` 1797616914.855499), verbatim:
  > yes
- **Confirmation** from Slack user `U0CKLG30DRR` at 2026-12-18T18:02:10Z (`ts` 1797616930.456709), verbatim:
  > confirm 998.1.0

## Open Questions

## Proposals

## Discussion

## Future
