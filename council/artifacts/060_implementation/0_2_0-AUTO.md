---
name: 0_2_0-AUTO
status: REVIEW
project: AUTO
release: 0.2.0
description: >-
  Implementation for AUTO in Release 0.2.0, the first minor Release of 1.0.0
---
# Implementation for AUTO in 0.2.0

## Context
Implements the Accepted Plans `040_plans/0_2_0-AUTO.md` (`T1`-`T6`) and Requirements 
`050_requirements/0_2_0-AUTO.md` (`R1`-`R19`, the binding authority): the tooling to complete a 
Release. The completion is `python -m council_monorepo.complete_release <release-tag>` 
(`src/council_monorepo/complete_release.py`), run by `make complete-release TAG=<release-tag>`.

BASE: `6ae99f9` (the Implementation step branch `agent/0.2.0/implementation` started from 
`agent/0.2.0/requirements` at this commit). At BASE, `make test` gave 140 passed, 22 xfailed.

This step's grant (`council/ROLES.md`, "Step-Specific Files") covers 
`council/artifacts/060_implementation/**` and `src/council_monorepo/**`. `T1`, `R13`, the 
`Makefile` part of `R14`, and `T6` change files outside it (Q1).

## Pre-flight
| Consumer | Producer | Produces / consumes | Found |
|---|---|---|---|
| `T4` | `T3` | the archive of the step documents | `R11`'s test asserts a step document has left its original path. `T3` is done before `T4`; no conflict. |
| `T5` | `T3` | the archive, and `archive-absent` reported after `plan-exists` | `R15`'s test asserts the archive in the worktree, and `R16` reports `worktree-of-this-repository` after `archive-absent`. `T3` is done before `T5`; no conflict. |
| `T5` | `T4` | `on-rc-branch` and tagging, decided by the branch at the completion's root | Both read the branch at the root, which `T5` makes the worktree. No conflict. |
| METHOD `T3` tests | `T3` | step documents at their archive paths after a completion | The METHOD tests read the archive path when it exists (Requirements, Context). No conflict. |
| `T6` | `T2`-`T5` | `make complete-release TAG=<release-tag> WORKTREE=<path>` | `T6` and the `Makefile` line are outside this step's grant (Q1). |

## Ledger
- T1: blocked on Q1 (every file it changes is outside this step's grant). Taken up after `T5`.
- T2: complete (commits 6ae99f9..this commit, tests: make test → exit 0 — 142 passed, 20 xfailed)
- T3: Ruling: `test_r6_step_documents_are_moved_to_the_archive` checks each move with `git diff -M`, but the fixture's seven step documents are identical, and git's rename detection keeps at most four candidate sources per destination, so three correct `git mv` moves show as delete and add — the test now gives each step document a distinct body line before the completion, and its assertions are unchanged; R6's behaviour is settled by the Requirements, only the test's way of seeing it changed — cost if wrong: a Requirements-step test was edited in Implementation, and Rosalind may want it written another way.
- T3: complete (commits 0b7619e..this commit, tests: make test → exit 0 — 146 passed, 16 xfailed)
- T4: Ruling: `test_t4_uat.py` had one module-level `xfail` marker over R10-R13, and R13 (`make-release`) is outside this step's grant (Q1) — the marker now applies to `test_r13` alone, so R10-R12 run — cost if wrong: none to behaviour; no assertion changed.
- T4: complete for R10-R12 (commits 7f16552..this commit, tests: make test → exit 0 — 149 passed, 13 xfailed). R13 waits on Q1.
- T5: Ruling: `test_t5_worktree.py` had one module-level `xfail` marker over R14-R17, and `test_r14` runs `make`, whose `WORKTREE` line is outside this step's grant (Q1) — the marker now applies to `test_r14` alone, and R14's Python side (`--worktree ../wt` from the checkout) was checked by hand: exit 0, the worktree's working copy `RELEASED`, the checkout's branch unchanged — cost if wrong: R14's relative-path assertion runs only once Q1 is resolved.
- T5: Ruling: `test_r17_no_worktree_is_created_or_removed` compared `git worktree list --porcelain` before and after, which includes each worktree's `HEAD`, and R15 requires a successful completion to commit in the worktree, moving its `HEAD` — R17's first sentence (MUST NOT create or remove worktrees) and R15 settle it: the test now compares the list without its `HEAD` lines, so worktrees and their branches must be the same — cost if wrong: R17's text ("`git worktree list` MUST be the same") reads more strictly than the test now checks; the Requirements wording may want aligning.
- T5: Ruling: `worktree-of-this-repository` also fails when `<path>` is not the top level of its worktree (e.g. a plain directory inside this checkout, where git would find the checkout's own repository) — R16 says the check passes "only when" the common directories match, which allows a further condition, and this keeps a mistyped path from passing — cost if wrong: a path that R16's wording alone would pass is refused, and the completion changes nothing.
- T5: complete for R15-R17 and R14's Python side (commits ca8f35b..this commit, tests: make test → exit 0 — 154 passed, 8 xfailed). R14's `Makefile` line waits on Q1.
- T4: R13 complete (commits 349b868..7d21cb4, tests: make test → exit 0 — 158 passed, 5 xfailed). Jefferson wrote the `make-release` text and removed the `test_r13` marker (Q1). T4 is complete.
- T6: complete (commits 349b868..7d21cb4, tests: make test → exit 0 — 158 passed, 5 xfailed). Jefferson wrote `completing-a-release` and Enoch's `PROFILE.md` entry and removed the module marker in `test_t6_skill.py` (Q1).
- T1: complete (commits 845f27c..this commit, tests: make test → exit 0 — 163 passed). The Operator made both templates (Q1); Hamilton removed the module-level marker in `test_t1_templates.py`.
- T1: Ruling: the Validation template quotes its `name` (`"<release-tag-with-underscores>"`), because filled in, `name: 9_8_7` reads in YAML as the integer 987 and R3's `name` equals the file name fails — R2's assertion on the unfilled `name` is unchanged — cost if wrong: none; a quoted YAML string is the same value.
- T5: R14 complete (commits 845f27c..this commit, tests: make test → exit 0 — 163 passed). The Operator added the `Makefile` `WORKTREE` line (Q1); Hamilton removed the `test_r14` marker. T5 is complete.

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_verification_template` | yes | — |
| R2 | `test_r2_validation_template` | yes | — |
| R3 | `test_r3_filled_in_copies_pass_the_frontmatter_validation` | yes | — |
| R4 | `test_r4_wip_and_active_pass_and_other_statuses_fail` | yes | — |
| R5 | `test_r5_wip_and_active_are_both_completed` | yes | — |
| R6 | `test_r6_step_documents_are_moved_to_the_archive` | yes | — |
| R7 | `test_r7_the_archive_is_part_of_the_one_commit` | yes | — |
| R8 | `test_r8_an_existing_archive_path_fails_the_checks` | yes | — |
| R9 | `test_r9_failure_after_checks_restores_the_moves_and_removes_the_archive` | yes | — |
| R10 | `test_r10_on_rc_branch_accepts_the_uat_form_and_tag_absent_still_runs` | yes | — |
| R11 | `test_r11_uat_form_logs_the_tag_command_instead_of_tagging` | yes | — |
| R12 | `test_r12_only_the_branch_form_decides_whether_it_tags` | yes | — |
| R13 | `test_r13_make_release_logs_instead_of_tagging_on_the_uat_form` | yes | — |
| R14 | `test_r14_make_passes_worktree_and_a_relative_path_is_resolved` | yes | — |
| R15 | `test_r15_checks_and_actions_run_in_the_worktree`, `test_r15_checks_are_made_in_the_worktree` | yes | — |
| R16 | `test_r16_the_worktree_must_belong_to_this_repository`, `test_r16_the_checkouts_main_worktree_passes` | yes | — |
| R17 | `test_r17_no_worktree_is_created_or_removed` | yes | — |
| R18 | `test_r18_the_skill_describes_each_step_in_order` | yes | — |
| R19 | `test_r19_enochs_profile_names_the_skill` | yes | — |

## Final Review
Fresh reviewer (Claude Opus 5.5, general-purpose subagent, read-only) on the whole branch, `6ae99f9..0594c11`, against the Requirements and the ledger's Ruling lines; verdict "With fixes": 0 Critical, 1 Important, 6 Minor, and 6 behaviours declined to judge (one of them T1, R13, R14's `Makefile` line, and T6, excluded under Q1). It found the three T3/T5 test rulings and the stricter worktree check sound. #3 (inherited `GIT_DIR`) was re-graded and stays Minor: it needs the completion run from inside a git hook, and Enoch runs it through `make`. PR #19 was approved at `0594c11` during the fix pass; at the Operator's choice the fix was made first, for approval again. This review does not replace the Review Role.
- Final: fixed: Ctrl-C arriving after `git tag` had written the tag made the restore reset the branch, leaving a tag that is never moved or deleted on a commit the branch no longer has (Important) — `complete()` now treats a tag already pointing at the new commit as a finished completion and does not restore — `test_interrupt_after_the_tag_is_written_keeps_the_completion` RED→GREEN, suite 155/155 (8 xfailed under Q1).
- Final: Ruling: `read_text`/`write_text` turn CRLF into LF and use the locale encoding (reviewer: declined to judge) — the behaviour predates this branch and is already a 0.1.0 deferred minor — cost if wrong: a CRLF step document is not archived byte for byte.
- Final: Ruling: a silent `pre-commit` failure gives `git commit ... failed:` with no detail (reviewer: declined to judge) — cosmetic and pre-existing; the restore still runs — cost if wrong: the Operator looks at the hook to learn why.
- Final: Ruling: `commit.gpgsign` or `tag.gpgSign` prompts in the user's git config (reviewer: declined to judge) — outside the spec; a failed signature is a failed action, which the restore handles — cost if wrong: a signing prompt stalls the completion until answered.
- Final: Ruling: a second Ctrl-C during `restore()` stops it partway (reviewer: declined to judge) — outside the spec, and the restore is a few quick git calls — cost if wrong: a half-restored repository repaired by hand.
- Final: Ruling: `--worktree` naming the current checkout passes and changes it (reviewer: declined to judge) — R16 says the checkout's own main worktree passes — cost if wrong: none beyond running without `--worktree`.
- Final: minor (deferred): an interrupted `git mv` can leave its archive file behind (reported as "repair by hand"); the restore could unlink every archive path, since `archive-absent` passed.
- Final: minor (deferred): inherited `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, or `GIT_COMMON_DIR` override the completion's root; `git()` could drop them.
- Final: minor (deferred): for a missing `--worktree` path, `on-rc-branch` says "(detached HEAD)", and `tag-absent` reads any `rev-parse` failure as absent.
- Final: minor (deferred): the archive directory is created even when the Release has no step documents, leaving an empty untracked directory.
- Final: minor (deferred): no test of a failed completion when `council/releases/released/` already exists (0.2.0's real case), of a failed tag after the commit, or of the restore under `--worktree`; the reviewer's probes passed.
- Final: minor (deferred): `except (BaseException) as error:` is spread over three lines by its trailing comment.


### Second final review
One-time exception authorized by the Operator in session: a fresh reviewer (Claude Opus 5.5, general-purpose subagent, read-only) reviewed `0594c11..862ffe6`, everything after the first review's range, including Jefferson's `7d21cb4` and the Operator's `862ffe6`. Verdict "With fixes": 0 Critical, 5 Important, 8 Minor. The code, the templates, and the `Makefile` line met R1-R3, R13, and R14. All five Important findings are in `council/repos/council/agent-skills/completing-a-release/SKILL.md`, Jefferson's file, and are Q2. Minor #8 was re-graded Important by effect: the worktree at `.worktrees/` that 0.2.0's own Validation creates would fail `make check` in the current checkout for as long as it exists.
- Second: fixed: the frontmatter validation walked into `.worktrees/`, so another branch's files failed this checkout's `make check` (Important, re-graded from Minor) — `.worktrees` is now in `SKIP_DIRS` — `test_worktrees_are_not_validated` RED→GREEN, suite 164/164. The reviewer's example (an `ACTIVE` step document) already passed, since under `.worktrees/` its path is not a step folder; the test uses 0.1.0's `TESTING` working copy, which does fail.
- Second: Ruling: once the tag is written, an interrupted completion returns success with exit 0 (reviewer: declined to judge) — the Release is complete, and a failure code would invite a second run that `tag-absent` refuses — cost if wrong: an Operator's Ctrl-C is not echoed by the exit status.
- Second: Ruling: `uv run` inside the worktree may create a `.venv` there (reviewer: declined to judge) — `.venv` is git-ignored, so `working-tree-clean` is unaffected — cost if wrong: disk space in the worktree until it is removed.
- Second: Ruling: 0.1.0's `prototype-slack-roundtrip` branch is not in the skill's squash-merge list (reviewer: declined to judge) — prototype branches are never merged into a step branch (`METHODOLOGY.md`) — cost if wrong: none.
- Second: minor (deferred): `tag_written` resolves `<tag>^{commit}` without `refs/tags/`; a branch of the same name would be ambiguous, though git prefers the tag.
- Second: minor (deferred): `test_interrupt_after_the_tag_is_written_keeps_the_completion` does not assert that `complete()` returns `True`.
- Second: minor (Jefferson's file, in Q2): five `completing-a-release` and `make-release` wording gaps.

### Rulings I made
- T3: Ruling: `test_r6_step_documents_are_moved_to_the_archive` checks each move with `git diff -M`, but the fixture's seven step documents are identical, and git's rename detection keeps at most four candidate sources per destination, so three correct `git mv` moves show as delete and add — the test now gives each step document a distinct body line before the completion, and its assertions are unchanged; R6's behaviour is settled by the Requirements, only the test's way of seeing it changed — cost if wrong: a Requirements-step test was edited in Implementation, and Rosalind may want it written another way.
- T4: Ruling: `test_t4_uat.py` had one module-level `xfail` marker over R10-R13, and R13 (`make-release`) is outside this step's grant (Q1) — the marker now applies to `test_r13` alone, so R10-R12 run — cost if wrong: none to behaviour; no assertion changed.
- T5: Ruling: `test_t5_worktree.py` had one module-level `xfail` marker over R14-R17, and `test_r14` runs `make`, whose `WORKTREE` line is outside this step's grant (Q1) — the marker now applies to `test_r14` alone, and R14's Python side (`--worktree ../wt` from the checkout) was checked by hand: exit 0, the worktree's working copy `RELEASED`, the checkout's branch unchanged — cost if wrong: R14's relative-path assertion runs only once Q1 is resolved.
- T5: Ruling: `test_r17_no_worktree_is_created_or_removed` compared `git worktree list --porcelain` before and after, which includes each worktree's `HEAD`, and R15 requires a successful completion to commit in the worktree, moving its `HEAD` — R17's first sentence (MUST NOT create or remove worktrees) and R15 settle it: the test now compares the list without its `HEAD` lines, so worktrees and their branches must be the same — cost if wrong: R17's text ("`git worktree list` MUST be the same") reads more strictly than the test now checks; the Requirements wording may want aligning.
- T5: Ruling: `worktree-of-this-repository` also fails when `<path>` is not the top level of its worktree (e.g. a plain directory inside this checkout, where git would find the checkout's own repository) — R16 says the check passes "only when" the common directories match, which allows a further condition, and this keeps a mistyped path from passing — cost if wrong: a path that R16's wording alone would pass is refused, and the completion changes nothing.
- Final: Ruling: `read_text`/`write_text` turn CRLF into LF and use the locale encoding (reviewer: declined to judge) — the behaviour predates this branch and is already a 0.1.0 deferred minor — cost if wrong: a CRLF step document is not archived byte for byte.
- Final: Ruling: a silent `pre-commit` failure gives `git commit ... failed:` with no detail (reviewer: declined to judge) — cosmetic and pre-existing; the restore still runs — cost if wrong: the Operator looks at the hook to learn why.
- Final: Ruling: `commit.gpgsign` or `tag.gpgSign` prompts in the user's git config (reviewer: declined to judge) — outside the spec; a failed signature is a failed action, which the restore handles — cost if wrong: a signing prompt stalls the completion until answered.
- Final: Ruling: a second Ctrl-C during `restore()` stops it partway (reviewer: declined to judge) — outside the spec, and the restore is a few quick git calls — cost if wrong: a half-restored repository repaired by hand.
- Final: Ruling: `--worktree` naming the current checkout passes and changes it (reviewer: declined to judge) — R16 says the checkout's own main worktree passes — cost if wrong: none beyond running without `--worktree`.
- T1: Ruling: the Validation template quotes its `name` (`"<release-tag-with-underscores>"`), because filled in, `name: 9_8_7` reads in YAML as the integer 987 and R3's `name` equals the file name fails — R2's assertion on the unfilled `name` is unchanged — cost if wrong: none; a quoted YAML string is the same value.
- Second: Ruling: once the tag is written, an interrupted completion returns success with exit 0 (reviewer: declined to judge) — the Release is complete, and a failure code would invite a second run that `tag-absent` refuses — cost if wrong: an Operator's Ctrl-C is not echoed by the exit status.
- Second: Ruling: `uv run` inside the worktree may create a `.venv` there (reviewer: declined to judge) — `.venv` is git-ignored, so `working-tree-clean` is unaffected — cost if wrong: disk space in the worktree until it is removed.
- Second: Ruling: 0.1.0's `prototype-slack-roundtrip` branch is not in the skill's squash-merge list (reviewer: declined to judge) — prototype branches are never merged into a step branch (`METHODOLOGY.md`) — cost if wrong: none.

### Deferred minors
- An interrupted `git mv` can leave its archive file behind (reported as "repair by hand").
- Inherited `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, or `GIT_COMMON_DIR` override the completion's root.
- For a missing `--worktree` path, `on-rc-branch` says "(detached HEAD)", and `tag-absent` reads any `rev-parse` failure as absent.
- The archive directory is created even when the Release has no step documents.
- No test of a failed completion with `council/releases/released/` already present, of a failed tag after the commit, or of the restore under `--worktree`.
- `except (BaseException) as error:` is spread over three lines by its trailing comment.

- `tag_written` resolves `<tag>^{commit}` without `refs/tags/`.
- The interrupt-after-tag test does not assert that `complete()` returns `True`.
## Open Questions
- **Q2** [UNEXPECTED] The second final review found five Important defects in `council/repos/council/agent-skills/completing-a-release/SKILL.md` (R18, Jefferson's file; Hamilton holds the Read Role), each of which would stop or misdirect Enoch completing 0.1.0: (1) step 2 requires the Validation documents to be `WIP`, but 0.1.0's are the pre-P8 `ACTIVE` (AUTO D1); (2) step 3 does not say the squash merges run in the worktree, where the Release Branch is checked out, leaving the current checkout on the branch whose tooling runs the completion; (3) step 8 retargets every open PR based on the Release Branch, which includes the completed Release's own `intent` PR, and the skill does not say what happens to the squash-merged step PRs; (4) step 4 follows `release-approval`'s restatement, which tells the approver everything stays local and omits the archive and the merge into `main`; (5) git work in the worktree (steps 3-5) likely fails in Enoch's sandbox, which keeps `.git/worktrees` read-only (D2), and the skill does not say to stop (medium confidence). It also found five Minors: the "changed nothing" wording for an exit-2 failed restore, the not-yet-existing `LOCAL=1` example, no handling when the Release Branch has no PR into `main`, undefined `<version>` and UAT-form branch names in the UAT section, and `make-release` not naming where it logs the `git tag` command. R18's test passes, so none blocks the requirement as written. Who fixes them, and before this step is approved? Recommended: Jefferson fixes the five Important items before approval, since 0.2.0's Validation is the skill's first use. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 12:28)

## Proposals

## Discussion
- One-time exception authorized by the Operator in session: a second final whole-branch review of `0594c11..862ffe6`, covering the commits after the first review, to settle the confusion over that review's partial range; recorded under "Second final review". (@dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 12:28)
- Resolved by the Operator in session: Jefferson writes the `make-release` text (`R13`), the
  `completing-a-release` skill (`R18`), and Enoch's `PROFILE.md` entry (`R19`); the Operator makes
  the Verification and Validation templates (`R1`-`R3`) and the `Makefile` `WORKTREE` line
  (`R14`). Hamilton then removes the remaining `xfail` markers, ledgers `T1`, `T4`, `T5`, and
  `T6`, and runs `make-release` again. (Q1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16
  12:09)

## Future
