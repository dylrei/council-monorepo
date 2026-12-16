---
name: 0_2_0-AUTO
status: COMPLETED
project: AUTO
release: 0.2.0
description: >-
  Design Choices for AUTO in Release 0.2.0, the first minor Release of 1.0.0
---
# Design Choices for AUTO in 0.2.0

## Context
Responds to the Accepted Intent `020_intent/0_2_0-AUTO.md`: build the tooling an Operator and 
agents use to complete a Release, and complete Release 0.1.0 with it, from a separate worktree 
of `agent/0.1.0/rc`, as 0.2.0's Validation. As a canary, each gap found becomes a Proposal in 
AUTO.

Release 0.2.0 is the first minor Release of 1.0.0. This document refers to the Accepted Design 
Choices for AUTO in 1.0.0 (`030_design_choices/1_0_0-AUTO.md`) for whatever does not change 
(`METHODOLOGY.md` "Intent"), and records below which of those decisions 0.2.0's narrower scope 
brings into play and where it calls for new ones.

### Evaluation of the 1.0.0 Design Choices
0.2.0's scope is the four features in its Release document's "Included Work" (`T1`-`T4` of 
`040_plans/1_0_0-AUTO.md`). The "Decisions" lines of those tickets name only AUTO D17 and 
AUTO D24, plus AUTO's feature text ("Verification and Validation Templates", "Archive a 
Release's Step Documents", "Completing a Release").
 - **Apply as they are:** D2 (Python in this repository: `make complete-release` is Python in 
   `src/council_monorepo/`), D17 (UAT mode comes from the branch name), D18 (Enoch keeps no 
   state of its own: `completing-a-release` works out where 0.1.0 stands from branches, PRs, and 
   statuses), D24 (each of Enoch's procedures is its own skill).
 - **Replaced by rule:** D1 ("One Design Choices document for 1.0.0") says each minor Release 
   uses the 1.0.0 document as it is. Under AUTO P57 (`METHODOLOGY.md` "Intent"), that means 0.2.0 
   has this document, which refers to the 1.0.0 document; D1 is otherwise unchanged.
 - **Do not come into play:** D3-D16 and D19-D23, D25-D33 (devcontainers, the Listener, 
   Dispatch, the Usage Check, Tasks, and GitHub interaction belong to Tranches B-E). 0.2.0 runs 
   no Listener or Dispatch and no UAT branch, so none of them constrains its work.

The 1.0.0 document does not decide the questions that completing a real, already-validated 
Release from another Release's tooling raises. "Decisions" below settles them (D1-D6).

## Decisions
### D1: The completion check accepts `ACTIVE` as the pre-P8 name of `WIP`
- **Decision:** `make complete-release`'s `step-documents-active` check MUST accept a step 
  document whose status is `WIP` or `ACTIVE`, and the completion MUST set either to `COMPLETED`. 
  No other status passes.
- **Options considered:** accept `ACTIVE` in the check; rename 0.1.0's statuses to `WIP` on its 
  branches before completing it.
- **Rationale:** 0.1.0's step documents are `ACTIVE`, the Accepted status before AUTO P8. 
  Renaming them on 0.1.0's branches would break 0.1.0's own `make check`, whose validation does 
  not allow `WIP` for step documents.
- **Consequences:** a small allowance in the check, removed once 0.1.0 is completed (Future). 
  Easy to reverse.

### D2: The completion worktree is created and removed outside `make complete-release`
- **Decision:** The worktree of the Release Branch MUST sit at the git-ignored path 
  `.worktrees/`. Until a later Release settles how Enoch can run `git worktree add` and `git 
  worktree remove` (AUTO P62, in Future), the `completing-a-release` skill MUST have Enoch ask the 
  Operator to create the worktree before completing and to remove it after the Release Branch and 
  tag are pushed. `make complete-release` MUST NOT create or remove worktrees; it only uses the 
  path it is given (D5).
- **Options considered:** the skill creates it with `git worktree add`; `make complete-release` 
  creates it; the Operator creates it at Enoch's request; Enoch uses `EnterWorktree` and 
  `ExitWorktree` with hooks (AUTO P62).
- **Rationale:** creating and removing the worktree belong to the procedure, not to the 
  completion's checks and actions, which stay testable on any given path. Enoch's sandbox keeps 
  `.git/worktrees` read-only, so `git worktree add` fails in Enoch's session, and P62's approach 
  has unanswered questions (AUTO Q19-Q21).
- **Consequences:** completing a Release needs two Operator actions, one before and one after. 
  Easy to reverse once P62 or another approach is adopted.

### D3: Step branches are squash-merged up, after Validation, without new PRs
- **Decision:** Only after the Release's Validation is Accepted, Enoch MUST merge each step 
  branch into its parent with a squash merge (`git merge --squash`, then one commit), from 
  `validation` up to the Release Branch, and push each parent. No new PR is opened for these 
  merges, since each step is already Accepted.
- **Options considered:** squash merges after Validation; merge commits (`--no-ff`) that keep 
  every commit and its ancestry; one new PR per step, each approved by a codeowner.
- **Rationale:** a step branch's ancestry and commit history are valuable while the Release is 
  being built, verified, and validated, so the stack is not merged before Validation is 
  Accepted. After that they are not worth keeping: one commit per step on the Release Branch is 
  enough, as with 0.1.0's step PRs (#1-#7), which were squash-merged. A new approval for an 
  Accepted step adds nothing.
- **Consequences:** the Release Branch does not contain its step branches as ancestors, and 
  their individual commits stay only on the step branches. "Enoch Roles" in `council/ROLES.md` 
  does not yet say Enoch MAY push these merges (AUTO P59).

### D4: After retargeting, `main` is merged into each retargeted PR's head
- **Decision:** After the Release Branch merges into `main` and Enoch retargets each open PR 
  whose base was that Release Branch, Enoch MUST merge `main` into each retargeted PR's head 
  branch, resolving conflicts on the completed Release's archived step documents in `main`'s 
  favor, and push it.
- **Options considered:** merge `main` into the retargeted head; leave the conflicts to the next 
  Release's completion.
- **Rationale:** the 1.0.0 stack shares only "Create CODEOWNERS" with 0.1.0's step branches and 
  holds its own copies of 0.1.0's documents, set to `WIP` on `agent/1.0.0/rc` (c37353b), while 
  `main` will have them archived and `COMPLETED`. Resolving once, at the retargeted head 
  (`agent/1.0.0/rc`), keeps PR #10 to 1.0.0's own work. No branch above it changes those files, 
  so later merges up are clean.
- **Consequences:** one more merge in the skill, at the bottom of the next stack.

### D5: `WORKTREE` makes the worktree the completion's repository root
- **Decision:** With `WORKTREE=<path>`, `make complete-release` MUST use that path as the 
  repository root for every check (including `working-tree-clean` and `on-rc-branch`) and every 
  action (archive, statuses, write-back, commit, tag). One more check MUST require the path to be 
  a worktree of the same repository as the current checkout, so the tag lands in the shared 
  refs. Only the code comes from the current checkout. Without `WORKTREE`, the root is the current 
  checkout, as today.
- **Options considered:** the path as the root for everything; checks in the worktree with 
  actions split between it and the checkout.
- **Rationale:** one root keeps the completion as it is, and testable on a test repository with 
  or without a worktree.
- **Consequences:** a path that is not a worktree of this repository fails the checks and changes 
  nothing.

### D6: The new templates use the underscored release tag in `name`
- **Decision:** `090_verification/.template.md` MUST use `name: 
  <release-tag-with-underscores>-<project-code>`, and `100_validation/.template.md` MUST use 
  `name: <release-tag-with-underscores>`, matching the file names (e.g. `0_1_0-INFRA`, `0_1_0`).
- **Options considered:** the underscored tag, as every step document uses; `<release-tag>`, as 
  the feature text and the existing templates say.
- **Rationale:** every existing step document's `name` matches its file name, with the 
  underscored tag.
- **Consequences:** the feature text and the existing templates still say `<release-tag>` (AUTO 
  P60).

## Hazards and Guardrails
- *Enoch tags `0.1.0` only after @dylrei approves the release:* unchanged from "Completing a 
  Release" (`release-approval`); D1 and D5 let the completion's checks pass on 0.1.0's worktree 
  and fail on anything else, changing nothing.
- *The merge into `main` waits for a codeowner's approval:* unchanged (`council/ROLES.md` "Enoch 
  Roles"). D3's merges happen only after Validation is Accepted and stay below `main`, and D4 
  merges `main` into another branch, never into `main`.
- *The completion runs in a separate worktree of 0.1.0's Release Branch, not in the checkout 
  where 0.2.0 is being worked on:* D2 (at `.worktrees/`, created and removed at Enoch's request), D5 (`WORKTREE` makes it 
  the root, and it must be a worktree of this repository).

## Terms
- **Pre-P8 status:** `ACTIVE` on a step document, the Accepted status before AUTO P8 renamed it 
  `WIP` (D1).

## Prototypes
- None run.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the check accepts `ACTIVE` as the pre-P8 name of `WIP`. 
  Written into D1. (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 01:27)
- Resolved by the Operator in session: `completing-a-release` creates and removes the worktree; 
  the sandbox gap is AUTO P58. Written into D2. (Q2, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 
  2026-12-16 01:27)
- Revised to follow AUTO P58 as the Operator adopted it, with P62 tabled: the worktree sits at 
  `.worktrees/`, and Enoch asks the Operator to create and remove it, since Enoch's sandbox 
  blocks `git worktree add` and `git worktree remove`. D2 is rewritten to match. (Q2, @dylrei :: 
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 02:17)
- Resolved by the Operator in session: step branches merge up with merge commits, without new 
  PRs; Enoch's push grant is AUTO P59. Written into D3. (Q3, @dylrei :: Rosalind 0.1.0 / Claude 
  Opus 5.5 2026-12-16 01:27)
- Revised by the Operator in session: step branches are squash-merged, not merged with merge 
  commits, and only after the Release's Validation is Accepted. Ancestry and commit history are 
  valuable until then and not worth keeping after. D3 is rewritten to match, and P61 in AUTO says 
  squash merges. (Q3, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 01:32)
- Resolved by the Operator in session: after retargeting, `main` is merged into each retargeted 
  PR's head, conflicts resolved in `main`'s favor. Written into D4. (Q4, @dylrei :: Rosalind 0.1.0 
  / Claude Opus 5.5 2026-12-16 01:27)
- Resolved by the Operator in session: `WORKTREE` makes the worktree the completion's root, with 
  a check that it is a worktree of this repository. Written into D5. (Q5, @dylrei :: Rosalind 
  0.1.0 / Claude Opus 5.5 2026-12-16 01:27)
- Resolved by the Operator in session: the new templates use the underscored tag in `name`; 
  aligning the feature text and existing templates is AUTO P60. Written into D6. (Q6, @dylrei :: 
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 01:27)

## Future
- Remove D1's allowance for `ACTIVE` from `make complete-release` once 0.1.0 is completed. 
  (@dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-16 01:27)
