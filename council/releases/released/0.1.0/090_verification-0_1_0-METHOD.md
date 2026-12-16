---
name: 0_1_0-METHOD
status: COMPLETED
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
(`verify-design-choices`). Hamilton assessed at `2a372f7`; `src/`, `Makefile`, and `pyproject.toml`
are unchanged since `64a91c4`.

## Conformance
| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `make complete-release TAG=<release-tag>` runs `python -m council_monorepo.complete_release` (`Makefile`, `test_r3_*`); `complete()` sets the statuses, writes back, commits, and tags locally, never pushing (`test_r6`-`test_r11`); the `release-approval` skill runs it only after a Confirmation (LC4) |
| D1 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `Makefile` `complete-release` runs `complete_release`; `complete()` never pushes or contacts a remote; the skill's first Rule runs it only after `--expect` accepts a Confirmation |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | not reached | Tabled by the Operator in session 2026-12-11 15:51 (Design Choices METHOD Future Q1); recorded as a dropped feature in the Release working copy |
| D2 | Hamilton 0.1.0 / Claude Opus 5.5 | not reached | Dropped: Design Choices METHOD Future Q1; Release working copy, Included Work |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The plan receives the working copy's full content with `status: RELEASED`; the working copy stays and is set to RELEASED (`test_r6_working_copy_is_released`, `test_r8_plan_receives_the_working_copy`) |
| D3 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `complete()` writes the same RELEASED text to the working copy and the plan; `plan-exists` requires the plan first (`test_r6`, `test_r8`) |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | "Release Approval" after Validation in `METHODOLOGY.md`, `council/releases/.template.md`, and the 0.1.0 working copy (`test_r1`, `test_r2`) |
| D4 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `## Release Approval` follows `## Validation` in the working copy, `council/releases/.template.md`, and `METHODOLOGY.md`'s format list |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The annotated tag is exactly `<release-tag>` (`complete()`, `test_r10_one_commit_then_an_annotated_tag`) |
| D5 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `git tag -a <tag>` with the tag as given, no prefix (`test_r10`) |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Check `on-rc-branch`; one commit `Complete Release <release-tag>`, then the tag (`test_r4_*`, `test_r10`). The approval record is a separate earlier commit made by the skill, not by the script (Implementation INTR T4 ruling). Merging the stack and pushing are Operator steps, not reached yet |
| D6 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `check_on_rc_branch`; one `git commit`, then the tag. The script does not check that the stack is merged up to `rc`; D7 does not list that check, so it rests on the Operator |
| D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `CHECKS` runs D7's five checks plus two the Operator added (Requirements METHOD Q2), reports every failure, and changes nothing (`test_r4_*`, `test_r5`); a later failure or interrupt restores files and index (`test_r12`, `tests/method/test_final_review.py`) |
| D7 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `CHECKS` holds D7's five checks plus `working-copy-exists` and `plan-exists`; `failed_checks` runs them all before `complete()`; `restore()` on any later failure (`test_r4`, `test_r5`, `test_r12`) |
| D8 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Written in D8 and not built, as decided; step acceptance is still PR approval |
| D8 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | Written in D8; no code, as decided |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | METHOD supplies the Release Approval section the interaction is recorded in (D4); shown for 0.1.0 only when its approval is requested |
| Agent begins a Council Interaction via Slack to obtain approval for a Release | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: `make complete-release` and the Release Approval section are in place (LC4 completed 9.9.9); for 0.1.0 it runs on `agent/0.1.0/rc` after Validation and approval |
| @dylrei approves Release via Slack | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | No METHOD part beyond the record; shown for 0.1.0 only by its real approval |
| @dylrei approves Release via Slack | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: `make complete-release` and the Release Approval section are in place (LC4 completed 9.9.9); for 0.1.0 it runs on `agent/0.1.0/rc` after Validation and approval |
| Agent acts on approval and uses established process to complete a Release | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | `make complete-release` completed test Release 9.9.9 in INTR LC4; for 0.1.0 it runs on `agent/0.1.0/rc` after Validation and approval |
| Agent acts on approval and uses established process to complete a Release | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree: `make complete-release` and the Release Approval section are in place (LC4 completed 9.9.9); for 0.1.0 it runs on `agent/0.1.0/rc` after Validation and approval |

## Open Questions

## Proposals

## Discussion

## Future
