---
name: 0_1_0-METHOD
status: COMPLETED
project: METHOD
release: 0.1.0
description: >-
  Requirements for METHOD in Release 0.1.0
---
# Requirements for METHOD in 0.1.0

## Context
Responds to the Accepted Plans `040_plans/0_1_0-METHOD.md` and Design Choices 
`030_design_choices/0_1_0-METHOD.md`: a "Release Approval" section in the Release document format, 
and `make complete-release TAG=<release-tag>`, which checks its preconditions and changes nothing 
if any fail, and otherwise completes the Release in one commit and one tag. The process for 
approving a step (`METHOD D8`) is written, not built, and has no requirements here.

Each requirement is verified by an automated test that MUST pass under `make test` with no network 
access. Completion tests run against a temporary git repository built by the test, never against 
this repository. Tests are written in this step in `src/council_monorepo/tests/method/`, each 
named after the requirement it verifies (e.g. `test_r3_...`), and each MUST be marked 
`xfail(strict=True)` until Implementation makes it pass and removes the marker.

The tests run the completion as a command, which fixes this interface: 
`python -m council_monorepo.complete_release <release-tag>`, run from the repository root, exits 
0 on success and 1 when a check fails, and writes each failed check on its own line to standard 
error. `make complete-release TAG=<release-tag>` runs it through uv.

## Requirements
### T1: Release Approval section
- **R1** `METHODOLOGY.md` MUST list "Release Approval" among the sections a Release document 
  contains when created, directly after Validation.
  - **Decisions:** `METHOD D4`, `INTR D6`
  - **Verified by:** automated test
- **R2** The Release plan template (`council/releases/.template.md`) and the 0.1.0 working copy 
  (`council/artifacts/010_releases/release-0_1_0.md`) MUST each have an H2 "Release Approval" 
  section directly after the Validation section and before the Annotation Sections.
  - **Decisions:** `METHOD D4`, `INTR D6`
  - **Verified by:** automated test

### T2: `complete-release` checks
- **R3** `make complete-release TAG=<release-tag>` MUST run 
  `python -m council_monorepo.complete_release <release-tag>` through uv. Run without `TAG`, it 
  MUST fail and change nothing.
  - **Decisions:** `METHOD D1`
  - **Verified by:** automated test
- **R4** Before changing anything, the completion MUST check that:
  1. the working tree is clean;
  2. the current branch is `agent/<release-tag>/rc`;
  3. the Release working copy has `status: TESTING`;
  4. every step document of the Release has `status: ACTIVE`;
  5. the tag `<release-tag>` does not exist;
  6. the Release working copy exists;
  7. the plan exists.
  - **Decisions:** `METHOD D6`, `METHOD D7`
  - **Verified by:** automated test (one test per check)
- **R5** If any check fails, the completion MUST report every failed check, not only the first, 
  each on its own line of standard error starting with the check's name and ": " (in R4's order: 
  `working-tree-clean`, `on-rc-branch`, `working-copy-testing`, `step-documents-active`, 
  `tag-absent`, `working-copy-exists`, `plan-exists`). The `step-documents-active` line MUST name 
  each step document that is not `ACTIVE`. It MUST exit with status 1, and leave the files, the index, the branch, the commits, and the 
  tags exactly as they were.
  - **Decisions:** `METHOD D7`
  - **Verified by:** automated test

### T3: `complete-release` actions
- **R6** When every check passes, the completion MUST set the Release working copy to 
  `status: RELEASED`.
  - **Decisions:** `METHOD D1`, `METHOD D3`
  - **Verified by:** automated test
- **R7** When every check passes, the completion MUST set every step document of the Release to 
  `status: COMPLETED`, and MUST NOT change any other file in the step folders.
  - **Decisions:** `METHOD D1`
  - **Verified by:** automated test
- **R8** When every check passes, the plan 
  `council/releases/release-<release-tag-with-underscores>.md` MUST receive the working copy's 
  full content, with `status: RELEASED`. The working copy MUST stay in `010_releases/`.
  - **Decisions:** `METHOD D3`
  - **Verified by:** automated test
- **R9** A status change MUST change only the `status` value in the file's frontmatter; the rest 
  of the file MUST stay byte-for-byte the same.
  - **Decisions:** `METHOD D1`
  - **Verified by:** automated test
- **R10** The completion MUST make exactly one commit, on `agent/<release-tag>/rc`, containing all 
  of its changes and nothing else, with the message `Complete Release <release-tag>`. It MUST then 
  create an annotated tag named exactly `<release-tag>` (no `v` prefix) on that commit, with the 
  message `Release <release-tag>`.
  - **Decisions:** `METHOD D5`, `METHOD D6`, `METHOD D7`
  - **Verified by:** automated test
- **R11** The completion MUST NOT push the branch or the tag, and MUST NOT contact any remote.
  - **Decisions:** `METHOD D1`, `METHOD D6`
  - **Verified by:** automated test (a temporary bare repository as `origin` gains no refs)

- **R12** If anything fails after every check has passed (e.g. the commit), the completion MUST 
  put the files and the index back as they were, MUST NOT create the tag, and MUST exit non-zero 
  with the error.
  - **Decisions:** `METHOD D7`
  - **Verified by:** automated test (a commit made to fail by a `pre-commit` hook in the temporary 
    repository)

## Terms
Terms are as defined in `030_design_choices/0_1_0-METHOD.md`: Completion, Write-back.
- **Release working copy:** `council/artifacts/010_releases/release-<release-tag-with-underscores>.md`.
- **Plan:** `council/releases/release-<release-tag-with-underscores>.md`.
- **Step documents of the Release:** the `.md` files in the step folders `020_intent`, 
  `030_design_choices`, `040_plans`, `050_requirements`, `060_implementation`, `090_verification`, 
  and `100_validation` under `council/artifacts/` whose frontmatter `release` equals the release 
  tag, excluding `README.md` and files whose names start with "." (such as `.template.md`).

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: step documents of the Release are the `.md` files in the 
  seven step folders whose frontmatter `release` equals the tag, excluding `README.md` and files 
  starting with ".". Recorded in Terms. (Q1, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 
  2026-12-14 12:37)
- Resolved by the Operator in session: R4 adds two checks, that the working copy exists and that 
  the plan exists. (Q2, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 12:37)
- Resolved by the Operator in session: the completion is `python -m 
  council_monorepo.complete_release <release-tag>`, which `make complete-release` runs through uv; 
  exit 0 on success, 1 on a failed check, one failed check per line on standard error. Recorded in 
  Context and R3. (Q3, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 12:37)
- Resolved by the Operator in session: a failure after the checks pass restores the files and the 
  index, creates no tag, and exits non-zero (R12). (Q4, @dylrei :: Rosalind 0.1.0 (@dylrei) / 
  Claude Opus 5.5 2026-12-14 12:37)
- Resolved by the Operator in session: the commit message is `Complete Release <release-tag>`, and 
  the tag is annotated with the message `Release <release-tag>` (R10). (Q5, @dylrei :: Rosalind 
  0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 12:37)
- Resolved by the Operator in session: each failed check's line starts with a fixed name and ": " 
  (R5), and the `step-documents-active` line names each step document that is not `ACTIVE`. 
  (Q6, @dylrei :: Rosalind 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 13:30)

## Future
