---
name: 0_1_0-METHOD
status: REVIEW
project: METHOD
release: 0.1.0
description: >-
  Verification for METHOD in Release 0.1.0
---

# Verification for METHOD in 0.1.0

## Context
Verifies the Accepted Implementation `060_implementation/0_1_0-METHOD.md` against the Design
Choices `030_design_choices/0_1_0-METHOD.md` (the binding authority), and the Release's Completion
Criteria, on `agent/0.1.0/verification` at `64a91c4` (tagged `0.1.0-rc.1`). `make check` passes;
`make test`: 124 passed, no `xfail` markers. Each reviewer assesses on its own
(`verify-design-choices`).

## Conformance
| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `make complete-release TAG=<release-tag>` runs `python -m council_monorepo.complete_release` (`Makefile`, `test_r3_*`); `complete()` sets the statuses, writes back, commits, and tags locally, never pushing (`test_r6`-`test_r11`); the `release-approval` skill runs it only after a Confirmation (LC4) |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | not reached | Tabled by the Operator in session 2026-12-11 15:51 (Design Choices METHOD Future Q1); recorded as a dropped feature in the Release working copy |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The plan receives the working copy's full content with `status: RELEASED`; the working copy stays and is set to RELEASED (`test_r6_working_copy_is_released`, `test_r8_plan_receives_the_working_copy`) |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | "Release Approval" after Validation in `METHODOLOGY.md`, `council/releases/.template.md`, and the 0.1.0 working copy (`test_r1`, `test_r2`) |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The annotated tag is exactly `<release-tag>` (`complete()`, `test_r10_one_commit_then_an_annotated_tag`) |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Check `on-rc-branch`; one commit `Complete Release <release-tag>`, then the tag (`test_r4_*`, `test_r10`). The approval record is a separate earlier commit made by the skill, not by the script (Implementation INTR T4 ruling). Merging the stack and pushing are Operator steps, not reached yet |
| D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `CHECKS` runs D7's five checks plus two the Operator added (Requirements METHOD Q2), reports every failure, and changes nothing (`test_r4_*`, `test_r5`); a later failure or interrupt restores files and index (`test_r12`, `tests/method/test_final_review.py`) |
| D8 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Written in D8 and not built, as decided; step acceptance is still PR approval |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | METHOD supplies the Release Approval section the interaction is recorded in (D4); shown for 0.1.0 only when its approval is requested |
| @dylrei approves Release via Slack | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | No METHOD part beyond the record; shown for 0.1.0 only by its real approval |
| Agent acts on approval and uses established process to complete a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | `make complete-release` completed test Release 9.9.9 in INTR LC4; for 0.1.0 it runs on `agent/0.1.0/rc` after Validation and approval |

## Open Questions

## Proposals

## Discussion

## Future
