---
name: 0_1_0-METHOD
status: REVIEW
project: METHOD
release: 0.1.0
description: >-
  Implementation for METHOD in Release 0.1.0
---
# Implementation for METHOD in 0.1.0

## Context
Implements the Accepted Plans `040_plans/0_1_0-METHOD.md` and Requirements
`050_requirements/0_1_0-METHOD.md` (the binding authority): a "Release Approval" section in the
Release document format, and `make complete-release TAG=<release-tag>`, run as
`python -m council_monorepo.complete_release <release-tag>`.

BASE: `b16b484` (the Implementation step branch `agent/0.1.0/implementation` started from
`agent/0.1.0/requirements` at this commit).

## Pre-flight
| Consumer | Producer | Produces / consumes | Found |
|---|---|---|---|
| `T3` | `T2` | the seven named checks, run before any change | `T3` runs only after every `T2` check passes; both live in `council_monorepo.complete_release`. No conflict. |
| `INTR T3` | `T1` | an H2 "Release Approval" section after Validation and before the Annotation Sections | INTR's `record` tests write into a working copy with the same layout; no conflict. |
| `INTR T4` | `T3` | `make complete-release TAG=<release-tag>` | The skill runs the make target that R3 names; no conflict. |

## Ledger

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_methodology_lists_release_approval_after_validation` | no | — |
| R2 | `test_r2_release_approval_section_follows_validation` | no | — |
| R3 | `test_r3_make_target_runs_the_completion_through_uv`, `test_r3_make_target_without_tag_fails_and_changes_nothing` | no | — |
| R4 | `test_r4_*` (one per check) | no | — |
| R5 | `test_r5_every_failed_check_is_reported` | no | — |
| R6 | `test_r6_working_copy_is_released` | no | — |
| R7 | `test_r7_step_documents_are_completed_and_nothing_else_changes` | no | — |
| R8 | `test_r8_plan_receives_the_working_copy` | no | — |
| R9 | `test_r9_only_the_status_value_changes` | no | — |
| R10 | `test_r10_one_commit_then_an_annotated_tag` | no | — |
| R11 | `test_r11_nothing_is_pushed` | no | — |
| R12 | `test_r12_failure_after_checks_restores_everything` | no | — |

## Final Review

### Rulings I made

### Deferred minors

## Open Questions

## Proposals

## Discussion

## Future
