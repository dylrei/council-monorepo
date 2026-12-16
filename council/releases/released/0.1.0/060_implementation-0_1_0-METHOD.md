---
name: 0_1_0-METHOD
status: COMPLETED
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
- T1: complete (commits de129c1..this commit, tests: make test → exit 0 — 95 passed, 13 xfailed). The Operator made the R1 and template edits (Q1); their tests were xfail before the edits and pass after.
- T2: R3 complete (commits de129c1..this commit, tests: make test → exit 0 — 95 passed, 13 xfailed). The Operator added the `complete-release` target (Q1).

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_methodology_lists_release_approval_after_validation` | yes | — |
| R2 | `test_r2_release_approval_section_follows_validation` | yes | — |
| R3 | `test_r3_make_target_runs_the_completion_through_uv`, `test_r3_make_target_without_tag_fails_and_changes_nothing` | yes | — |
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
Fresh reviewer (Claude Opus 5.5, general-purpose subagent, read-only) on the whole branch, `b16b484..1d72586`, against the three Requirements documents and the ledgers' Ruling lines; verdict "With fixes": 0 Critical, 3 Important, 10 Minor, and 7 behaviours declined to judge. One finding (posting to an unknown thread) was re-graded from Minor to Important because it breaks a MUST (INTR R5). Fixes were made in one pass, each with a test seen to fail first. This review does not replace the Review Role.
- Final: fixed: an interrupt (Ctrl-C) or unexpected exception after the files were written skipped the restore, leaving the Release half-completed (Important) — `complete()` now restores on any exception and re-raises — `test_interrupt_after_checks_restores_everything[commit]`, `[tag]`, and `test_unexpected_error_after_checks_restores_and_is_reported` RED→GREEN, suite 120/120.
- Final: fixed: `restore()` ignored its own git failures, so a failed restore was reported as the original error alone (Important) — it now returns what it could not restore, and the error says to repair by hand — `test_failed_restore_is_reported` RED→GREEN, suite 120/120.

### Rulings I made
- T2: Ruling: committing T2 alone would fail `make test`. With the checks built and the actions not, a passing run refuses after the checks and changes nothing, so the strict-xfail R12 test passes vacuously. T2 and T3 are committed together, and R12 was shown to fail with the restore step disabled before it counted. Cost if wrong: one commit covers two tickets.
- T1: Ruling: R2's test covers the template and the 0.1.0 working copy under one xfail marker, and only the working copy is within this step's grant. The marker now applies to the template case alone, so the working-copy case runs. Cost if wrong: none to behaviour; the test's assertions are unchanged.
- Final: Ruling: the release tag argument is not validated (reviewer: declined to judge) — the Operator supplies it, and the `on-rc-branch` check already requires `agent/<tag>/rc` to be checked out — cost if wrong: an odd tag fails a check rather than being refused up front.
- Final: Ruling: a repository pre-commit hook that changes files other than the completion's is not undone by the restore (reviewer: declined to judge) — those changes are the hook's own, outside what the completion wrote — cost if wrong: a hook's side effects remain after a failed completion.

### Deferred minors
- Final: minor (deferred): `complete_release.py` reads and writes documents with newline translation, so a CRLF in a document body would become LF (R9's byte-for-byte rule).
- Final: minor (deferred): malformed YAML frontmatter in a step folder raises a traceback instead of a named check failure; nothing is changed.
- Final: minor (deferred): `Makefile` passes `$(TAG)` unquoted (Operator file).

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the Operator made the edits for R1 (`METHODOLOGY.md`), R2 (`council/releases/.template.md`), and R3 (`Makefile`). (Q1, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 15:20)

## Future
