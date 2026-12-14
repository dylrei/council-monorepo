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
- T2: Ruling: committing T2 alone would fail `make test`. With the checks built and the actions not, a passing run refuses after the checks and changes nothing, so the strict-xfail R12 test passes vacuously. T2 and T3 are committed together, and R12 was shown to fail with the restore step disabled before it counted. Cost if wrong: one commit covers two tickets.
- T2: complete (commits 3b2d1a5..this commit, tests: make test → exit 0 — 52 passed, 56 xfailed). R3 is not done: it needs a `complete-release` target in `Makefile` (Q1).
- T3: complete (commits 3b2d1a5..this commit, tests: make test → exit 0 — 52 passed, 56 xfailed)
- T1: Ruling: R2's test covers the template and the 0.1.0 working copy under one xfail marker, and only the working copy is within this step's grant. The marker now applies to the template case alone, so the working-copy case runs. Cost if wrong: none to behaviour; the test's assertions are unchanged.
- T1: partial. The 0.1.0 working copy has a Release Approval section after Validation (R2, working copy). R1 and the template half of R2 wait on Q1.

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_methodology_lists_release_approval_after_validation` | no | — |
| R2 | `test_r2_release_approval_section_follows_validation` | working copy: yes; template: no | — |
| R3 | `test_r3_make_target_runs_the_completion_through_uv`, `test_r3_make_target_without_tag_fails_and_changes_nothing` | no | — |
| R4 | `test_r4_*` (one per check) | yes | — |
| R5 | `test_r5_every_failed_check_is_reported` | yes | — |
| R6 | `test_r6_working_copy_is_released` | yes | — |
| R7 | `test_r7_step_documents_are_completed_and_nothing_else_changes` | yes | — |
| R8 | `test_r8_plan_receives_the_working_copy` | yes | — |
| R9 | `test_r9_only_the_status_value_changes` | yes | — |
| R10 | `test_r10_one_commit_then_an_annotated_tag` | yes | — |
| R11 | `test_r11_nothing_is_pushed` | yes | — |
| R12 | `test_r12_failure_after_checks_restores_everything` | yes | — |

## Final Review

### Rulings I made

### Deferred minors

## Open Questions
- **Q1** [UPSTREAM] R1, R2, and R3 need changes to files on which the Implementation step grants
  no role (`council/ROLES.md` gives it `060_implementation/**`, `src/council_monorepo/**`, and the
  Release working copy): R1 adds "Release Approval" after "Validation" in the list of Release
  sections in `council/repos/council/METHODOLOGY.md`; R2 adds an H2 "Release Approval" section
  after Validation in `council/releases/.template.md`; R3 adds a `complete-release` target to
  `Makefile`. The working-copy half of R2 is done. Who makes these edits: the Operator, as in the
  canary, or a grant? (Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 14:50)

## Proposals

## Discussion

## Future
