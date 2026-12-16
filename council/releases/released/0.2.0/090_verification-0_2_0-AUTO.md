---
name: 0_2_0-AUTO
status: COMPLETED
project: AUTO
release: 0.2.0
description: >-
  Verification for AUTO in Release 0.2.0, the first minor Release of 1.0.0
---
# Verification for AUTO in 0.2.0

## Context
Verifies the Accepted Implementation `060_implementation/0_2_0-AUTO.md` (PR #19) against the 
Accepted Design Choices `030_design_choices/0_2_0-AUTO.md` (PR #16), and the Release against its 
Completion Criteria (`010_releases/release-0_2_0.md`).

The Design Choices verified are 0.2.0's D1-D6 and the 1.0.0 Design Choices that 0.2.0's document 
says apply as they are (`030_design_choices/1_0_0-AUTO.md` D2, D17, D18, D24), written below as 
"1.0.0 D<n>". 0.2.0's document records that the other 1.0.0 Design Choices (D3-D16, D19-D23, 
D25-D33) do not come into play in 0.2.0, and that D1 (1.0.0) is replaced by AUTO P57. They are not 
reached and have no rows.

Commit verified: `d2dc693`, the head of `agent/0.2.0/implementation`, from which 
`agent/0.2.0/verification` starts. It differs from the release candidate `0.2.0-rc.1` (`baf7e3e`) 
only in the Implementation document's status and the Release working copy. Implementation BASE: 
`6ae99f9`. At `d2dc693`, `make test` gives 164 passed with no `xfail` marker under 
`src/council_monorepo/tests/auto/`, and `make check` passes.

Hamilton verified at `5884f7e`, which differs from `d2dc693` only in this document and 
`council/projects/parking-lot.md`. There, `make test` gives 164 passed and `make check` passes.

## Conformance
| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `complete_release.py`: `ACTIVE_STATUSES = ("WIP", "ACTIVE")` in `check_step_documents_active`, and `complete()` sets every step document to `COMPLETED`; `test_r4_wip_and_active_pass_and_other_statuses_fail`, `test_r5_wip_and_active_are_both_completed` (`0b7619e`) |
| D1 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `complete_release.py`: `check_step_documents_active` passes only `ACTIVE_STATUSES` (`WIP`, `ACTIVE`), and `complete()` sets every step document from `step_documents()` to `COMPLETED`; `test_r4_*` covers both passing and a failing status, `test_r5_*` both completed (`0b7619e`) |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `.worktrees/` is in `.gitignore`; `completing-a-release` steps 1 and 9 have Enoch ask the Operator to create the worktree at `.worktrees/<release-tag>` and to remove it, and "Git Work in the Worktree" gives the Operator the worktree's git commands; `complete_release.py` runs no `git worktree` command; `test_r17_no_worktree_is_created_or_removed` (`0594c11`, `baf7e3e`) |
| D2 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `.gitignore` has `.worktrees/`; `completing-a-release` step 1 asks the Operator to create the worktree there before the completion, and step 9 asks for its removal after step 6 pushes the branch and tag; `complete_release.py` has no `worktree add` or `remove`; `test_r17_*` (`0594c11`, `baf7e3e`) |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `completing-a-release` step 2 checks that Validation is Accepted before step 3, which squash-merges (`git merge --squash`, then one commit) from `validation` up to `rc`, pushes each parent, and opens no new PR; `council/ROLES.md` "Enoch Roles" now allows these pushes (AUTO P59) (`7d21cb4`, `baf7e3e`) |
| D3 | Hamilton 0.1.0 / Claude Opus 5.5 | no, accepted (Q1) | When: step 2 checks that Validation is Accepted before step 3. How: `git merge --squash`, then one commit, from `validation` up to `rc`, each parent pushed by Enoch, no new PR. Who: "Git Work in the Worktree" has the Operator run the merges and commits, not Enoch (`completing-a-release`, lines 27-35 and 48-55) (`baf7e3e`) |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `completing-a-release` step 8: after retargeting each other open PR whose base was the Release Branch, Enoch merges `main` into its head, resolves conflicts on the archived step documents in `main`'s favor, and pushes (`7d21cb4`, `baf7e3e`) |
| D4 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `completing-a-release` step 8: Enoch retargets the other open PRs whose base was the Release Branch, then merges `main` into each retargeted head in the current checkout, resolving conflicts on the archived step documents in `main`'s favor, and pushes (`7d21cb4`, `baf7e3e`) |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `complete_release.py`: `parse()` makes `--worktree <path>` the `Release.root` used by every check and action, and `check_worktree_of_this_repository` compares `git rev-parse --git-common-dir`; `Makefile` `complete-release` passes `--worktree $(WORKTREE)`; `test_r14_*`, `test_r15_*` (both), `test_r16_*` (both) (`0594c11`, `862ffe6`) |
| D5 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `parse()` roots `Release` at `--worktree <path>` (made absolute against the checkout); every check and every action in `complete()` and `restore()` runs on `release.root`; `check_worktree_of_this_repository` compares `--git-common-dir` and is added only with `--worktree`; without it the root is `Path.cwd()`; `Makefile` passes `--worktree` only when `WORKTREE` is set; `test_r14_*` through `test_r16_*` (`0594c11`, `862ffe6`) |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `090_verification/.template.md` `name: <release-tag-with-underscores>-<project-code>`; `100_validation/.template.md` `name: "<release-tag-with-underscores>"`, quoted so a filled-in `0_1_0` stays a string (Implementation ruling, T1); `test_r1_*`, `test_r2_*`, `test_r3_*` (`862ffe6`) |
| D6 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `090_verification/.template.md` `name: <release-tag-with-underscores>-<project-code>`; `100_validation/.template.md` `name: "<release-tag-with-underscores>"`, the same YAML string value quoted (T1 ruling); `test_r1_*` through `test_r3_*` (`862ffe6`) |
| 1.0.0 D2 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The completion is Python in `src/council_monorepo/complete_release.py`, run by `make complete-release` through uv; no shell script was added |
| 1.0.0 D2 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `src/council_monorepo/complete_release.py`, run through uv by the `Makefile` `complete-release` target, whose only shell is the `TAG` check and the call |
| 1.0.0 D17 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `complete_release.py`: `on_uat_branch()` decides tagging from the branch name alone (`UAT_FORM`), and `main()` prints `would run: git tag ...`; no flag or environment variable; `make-release` logs the `git tag` command on the UAT form; `test_r10_*` through `test_r13_*` (`ca8f35b`, `7d21cb4`) |
| 1.0.0 D17 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `on_uat_branch()` matches the branch at the completion's root against `UAT_FORM`; `main()` reads no flag or environment variable beyond `--worktree`; `make-release` logs the `git tag` command on the UAT form; `test_r10_*` through `test_r13_*` (`ca8f35b`, `7d21cb4`) |
| 1.0.0 D18 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `completing-a-release` "Where the Release Stands": Enoch works out where the Release stands from branches, PRs, and statuses at the start and before each step, and MUST NOT rely on a state file (`7d21cb4`) |
| 1.0.0 D18 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `completing-a-release` "Where the Release Stands": Enoch works out the state from branches, PRs, and statuses at the start and before each step, and MUST NOT rely on a state file or an earlier session (`7d21cb4`) |
| 1.0.0 D24 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `council/repos/council/agent-skills/completing-a-release/SKILL.md` is its own skill, and Enoch's `PROFILE.md` "Orchestration" maps "Completing a Release" to it; `test_r18_*`, `test_r19_*` (`7d21cb4`) |
| 1.0.0 D24 | Hamilton 0.1.0 / Claude Opus 5.5 | yes | `council/repos/council/agent-skills/completing-a-release/SKILL.md`; Enoch's `PROFILE.md` "Orchestration" maps "Completing a Release" to it; `test_r18_*`, `test_r19_*` (`7d21cb4`) |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| Release 0.1.0 is completed with `completing-a-release`, from a worktree of `agent/0.1.0/rc`, with its step documents archived, as the skill's first use and as 0.2.0's Validation | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | The tooling is in place (D1-D5 above, R6-R9 and R14-R19 pass); the criterion is met only by the practical completion of 0.1.0, which the Release names as 0.2.0's Validation |
| Release 0.1.0 is completed with `completing-a-release`, from a worktree of `agent/0.1.0/rc`, with its step documents archived, as the skill's first use and as 0.2.0's Validation | Hamilton 0.1.0 / Claude Opus 5.5 | not yet testable | Agree with Rosalind: the tooling and skill are in place and their tests pass at `5884f7e`; only the practical completion of 0.1.0, 0.2.0's Validation, shows it |

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the nonconformance with D3 is accepted. 
  `completing-a-release` has the Operator run the squash merges and commits in the worktree, and 
  Enoch pushes each parent, until Enoch can run git commands in the worktree itself (AUTO P62 or 
  a devcontainer). D3 is unchanged. (Q1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 
  13:10)

## Future
