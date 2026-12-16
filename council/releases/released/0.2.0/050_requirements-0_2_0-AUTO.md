---
name: 0_2_0-AUTO
status: COMPLETED
project: AUTO
release: 0.2.0
description: >-
  Requirements for AUTO in Release 0.2.0, the first minor Release of 1.0.0
---
# Requirements for AUTO in 0.2.0

## Context
Responds to the Accepted Plans `040_plans/0_2_0-AUTO.md` (`T1`-`T6`) and Design Choices 
`030_design_choices/0_2_0-AUTO.md` (`AUTO D1`-`AUTO D6`), which refer to the Accepted 1.0.0 
documents for whatever does not change. These requirements cover the tooling to complete a 
Release. Using it to complete Release 0.1.0 is 0.2.0's Validation, and is not a requirement here.

The completion is the command fixed by METHOD R3 in Release 0.1.0 
(`050_requirements/0_1_0-METHOD.md`): `python -m council_monorepo.complete_release 
<release-tag>`, run through uv by `make complete-release TAG=<release-tag>`. Its checks, failure 
report, actions, and restore (METHOD R4-R12) hold unless a requirement below changes them. 
"Check names" are the names METHOD R5 fixes for each line of the failure report.

Each requirement is verified by an automated test that MUST pass under `make test` with no network 
access. Completion tests run against a temporary git repository (and, for `T5`, a worktree of it) 
built by the test, never against this repository. Tests are written in this step in 
`src/council_monorepo/tests/auto/`, each named after the requirement it verifies (e.g. 
`test_r4_...`), and each MUST be marked `xfail(strict=True)` until Implementation makes it pass 
and removes the marker.

R6's archive moves the step documents that three METHOD tests read 
(`src/council_monorepo/tests/method/test_t3_actions.py`, `test_r7_...`, `test_r9_...`, 
`test_r10_...`). Those tests read each step document from its archive path when it exists, and 
otherwise from its original path, so they pass before and after `T3` with no `xfail` marker.

## Requirements
### T1: Verification and Validation templates
- **R1** `council/artifacts/090_verification/.template.md` MUST exist, with frontmatter 
  `name: <release-tag-with-underscores>-<project-code>`, `status: REVIEW`, 
  `project: <project-code>`, `release: <release-tag>`, and a `description`; the title 
  `# Verification for <project-code> in <release-tag>`; and, in this order, the H2 sections 
  Context, Conformance, Completion Criteria, Open Questions, Proposals, Discussion, and Future. 
  Conformance and Completion Criteria MUST each give the table header that 
  `verify-design-choices` defines for it.
  - **Decisions:** AUTO "Verification and Validation Templates", `AUTO D6`
  - **Verified by:** automated test
- **R2** `council/artifacts/100_validation/.template.md` MUST exist, with frontmatter 
  `name: <release-tag-with-underscores>`, `status: REVIEW`, `release: <release-tag>`, and a 
  `description`, and no `project`; the title `# Validation for Release <release-tag>`; and, in 
  this order, the H2 sections Context, Test Plan, Environment, Script, Results, Open Questions, 
  Proposals, Discussion, and Future. Results MUST give the table header that 
  `user-acceptance-testing` defines for it.
  - **Decisions:** AUTO "Verification and Validation Templates", `AUTO D6`
  - **Verified by:** automated test
- **R3** Each template, copied to its step folder as a sample Release's document (e.g. 
  `9_8_7-ABC.md` and `9_8_7.md`) with its placeholders filled in, MUST pass the frontmatter 
  validation that `make check` runs, and its `name` MUST equal the copy's file name without `.md`.
  - **Decisions:** AUTO "Verification and Validation Templates", `AUTO D6`
  - **Verified by:** automated test

### T2: The completion accepts pre-P8 `ACTIVE`
- **R4** The `step-documents-active` check MUST pass a step document of the Release whose status 
  is `WIP` or `ACTIVE`, and MUST fail on any other status, its failure line naming each step 
  document that fails and its status.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R5** When every check passes, the completion MUST set every step document of the Release, 
  whether `WIP` or `ACTIVE`, to `COMPLETED`.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test

### T3: Archive a Release's step documents
- **R6** When every check passes, the completion MUST move each step document of the Release with 
  `git mv`, after setting it to `COMPLETED` and before committing, from 
  `council/artifacts/<step-folder>/<file>` to 
  `council/releases/released/<release-tag>/<step-folder>-<file>`. The archived file MUST be the 
  document with only its `status` changed (METHOD R9), and the original path MUST no longer exist.
  - **Decisions:** AUTO "Archive a Release's Step Documents"
  - **Verified by:** automated test
- **R7** The archive MUST be part of the completion's one commit (METHOD R10). The Release working 
  copy MUST stay in `council/artifacts/010_releases/`, and no other file in the step folders 
  (templates, `README.md` files, other Releases' documents) MUST change.
  - **Decisions:** AUTO "Archive a Release's Step Documents"
  - **Verified by:** automated test
- **R8** Before changing anything, the completion MUST also check that no archive path 
  (`council/releases/released/<release-tag>/<step-folder>-<file>`) of a step document of the 
  Release exists. The check is named `archive-absent` and is reported after `plan-exists`; its 
  failure line MUST name each archive path that exists, and the completion MUST change nothing 
  (METHOD R5).
  - **Decisions:** AUTO "Archive a Release's Step Documents"
  - **Verified by:** automated test
- **R9** If anything fails after every check has passed, the completion MUST restore the moved 
  step documents to their original paths and content, as part of METHOD R12's restore, and MUST 
  remove the directories the archive created: afterwards, 
  `council/releases/released/<release-tag>/` (and `council/releases/released/`, if the completion 
  created it) MUST NOT exist.
  - **Decisions:** AUTO "Archive a Release's Step Documents"
  - **Verified by:** automated test (a commit made to fail by a `pre-commit` hook in the temporary 
    repository)

### T4: Tag logging on UAT-form branches
- **R10** The `on-rc-branch` check MUST pass when the branch at the completion's root is 
  `agent/<release-tag>/rc` or `agent/uat/<release-tag>/rc`, and fail on any other branch. 
  `tag-absent` MUST still run on the UAT form.
  - **Decisions:** AUTO "UAT Isolation", `council/ROLES.md` "UAT Branches"
  - **Verified by:** automated test
- **R11** When the branch at the completion's root is in the UAT form 
  (`agent/uat/<release-tag>/<name>`), the completion MUST NOT create a tag, and MUST instead print 
  the line `would run: git tag -a <release-tag> -m "Release <release-tag>"` on standard output 
  and exit 0. Every other action (statuses, archive, write-back, commit) is unchanged.
  - **Decisions:** AUTO "UAT Isolation", `AUTO D17` (1.0.0)
  - **Verified by:** automated test
- **R12** Off the UAT form, the completion MUST tag as METHOD R10 says. No flag, option, or 
  environment variable MUST change whether it tags.
  - **Decisions:** AUTO "UAT Isolation", `AUTO D17` (1.0.0)
  - **Verified by:** automated test
- **R13** The `make-release` skill's "Tagging the Release Candidate" MUST say that, when the 
  approved commit's branch is in the UAT form (`agent/uat/`), the agent logs the `git tag` command 
  it would have run instead of tagging and pushing the tag, and tags as usual otherwise.
  - **Decisions:** AUTO "UAT Isolation", `AUTO D17` (1.0.0)
  - **Verified by:** automated test (of the skill's text)

### T5: `WORKTREE` makes the worktree the completion's root
- **R14** `make complete-release TAG=<release-tag> WORKTREE=<path>` MUST run 
  `python -m council_monorepo.complete_release <release-tag> --worktree <path>` through uv, and 
  the completion MUST use `<path>`, resolved against the current directory when relative, as its 
  root. Without `WORKTREE`, the make target's command and the root (the current directory) MUST 
  be as before.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test
- **R15** With a worktree as its root, the completion MUST run every check (including 
  `working-tree-clean` and `on-rc-branch`) and every action (archive, statuses, write-back, 
  commit, tag) in the worktree. The commit MUST land on the worktree's Release Branch, and the tag 
  MUST be visible from the current checkout. The current checkout's files, index, branch, and 
  HEAD MUST NOT change.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test
- **R16** With `--worktree`, one more check, `worktree-of-this-repository`, MUST pass only when 
  `git rev-parse --git-common-dir`, resolved to an absolute path, is the same in `<path>` and in 
  the current checkout (so the checkout's own main worktree passes). It runs only with 
  `--worktree` and is reported last, after `archive-absent`. When `<path>` is not a git 
  repository, it fails and the other checks still run against `<path>` and report what fails. A 
  failure changes nothing (METHOD R5).
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test
- **R17** The completion MUST NOT create or remove worktrees: `git worktree list` MUST be the same 
  before and after, whether it succeeds or fails.
  - **Decisions:** `AUTO D2`
  - **Verified by:** automated test

### T6: Enoch's `completing-a-release` skill
- **R18** `council/repos/council/agent-skills/completing-a-release/SKILL.md` MUST exist, with 
  frontmatter `name: completing-a-release` and a `description`, and MUST describe, in this order: 
  asking the Operator to create a worktree of the Release Branch at `.worktrees/`; checking that 
  the Release's Validation is Accepted; squash-merging each step branch into its parent from 
  `validation` up to the Release Branch, pushing each parent, without new PRs; obtaining approval 
  with `release-approval`; running `make complete-release TAG=<release-tag> WORKTREE=<path>`; 
  pushing the Release Branch and the tag; merging the Release Branch into `main` once a codeowner 
  approves; retargeting each open PR whose base was that Release Branch to `main` and merging 
  `main` into its head, resolving conflicts on the archived step documents in `main`'s favor; 
  and asking the Operator to remove the worktree. It MUST have Enoch work out where the Release 
  stands from branches, PRs, and statuses, not from state of its own.
  - **Decisions:** AUTO "Completing a Release", `AUTO D2`, `AUTO D3`, `AUTO D4`, `AUTO D18` and 
    `AUTO D24` (1.0.0)
  - **Verified by:** automated test (of the skill's text); whether the procedure works is shown by 
    0.2.0's Validation
- **R19** Enoch's `PROFILE.md` MUST name `completing-a-release` as the skill for completing a 
  Release.
  - **Decisions:** `AUTO D24` (1.0.0)
  - **Verified by:** automated test (of the profile's text)

## Terms
Terms are as defined in `050_requirements/0_1_0-METHOD.md` (Release working copy, Plan, Step 
documents of the Release) and `030_design_choices/0_2_0-AUTO.md` (Pre-P8 status).
- **Completion's root:** the repository directory the completion checks and changes: the 
  `WORKTREE` path when given, otherwise the current directory (R14).
- **UAT form:** a branch named `agent/uat/<release-tag>/<name>` (`council/ROLES.md`, "UAT 
  Branches").

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: `WORKTREE` reaches the completion as `--worktree <path>`, 
  a relative path resolved against the current directory. Written into R14. (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:01)
- Resolved by the Operator in session: the worktree check is `worktree-of-this-repository`, 
  comparing absolute `git rev-parse --git-common-dir`, run only with `--worktree` and reported 
  last. Written into R16. (Q2, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:01)
- Resolved by the Operator in session: an existing archive path fails a new check, 
  `archive-absent`, reported after `plan-exists`. Written into R8, which renumbers the later 
  requirements. (Q3, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:01)
- Resolved by the Operator in session: `on-rc-branch` accepts `agent/<release-tag>/rc` or 
  `agent/uat/<release-tag>/rc`, `tag-absent` still runs, and on the UAT form the completion prints 
  `would run: git tag ...` on standard output and exits 0. Written into R10 and R11. (Q4, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:01)
- Resolved by the Operator in session: the skill and profile text (R13, R18, R19) are verified by 
  automated tests of the text; the procedure itself is shown by 0.2.0's Validation, with no live 
  check. (Q5, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:01)
- Resolved by the Operator in session: a failed completion's restore also removes the 
  directories the archive created. Written into R9. (Q6, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:01)
- Resolved by the Operator in session: the three METHOD tests that read step documents after a 
  completion now read each from its archive path when it exists, and otherwise from its original 
  path, passing before and after `T3`; METHOD's requirements are unchanged. Written into Context. 
  (Q7, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 10:12)

## Future
