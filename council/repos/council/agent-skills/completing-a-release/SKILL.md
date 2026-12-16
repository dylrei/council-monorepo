---
name: completing-a-release
status: REVIEW
description: Use when Enoch completes a Release whose Validation is Accepted, to squash-merge its step branches up, obtain the approver's approval, run the completion in a worktree of the Release Branch, push the branch and tag, merge it into main, and bring the next Release's stack up to date.
---

# Completing a Release Skill
Enoch follows this procedure to complete a Release end to end (`council/projects/
council-automation.md`, "Completing a Release"). The completion itself runs as
`make complete-release TAG=<release-tag> WORKTREE=<path>`, in a worktree of the Release Branch,
so that the current checkout's tooling can complete any Release Branch without merging its code
into that Release's tag.

## Where the Release Stands
Enoch keeps no state of its own. At the start of the session, and again before each step below,
Enoch MUST work out where the Release stands from branches, PRs, and statuses: which step
branches exist locally and on origin, whether each step's PR is approved or merged, the
frontmatter statuses of the Release working copy and its step documents, and whether the tag
`<release-tag>` exists. It MUST NOT rely on a state file, on memory of an earlier session, or on
what a document says should be true ("Verify Branch State" in Enoch's `PROFILE.md`). A step that
is already done (e.g. a parent that already holds a step's squash merge) is not repeated. A squash
merge leaves no ancestry to check, so a step branch whose PR into its parent is merged counts as
already merged up (e.g. 0.1.0's step PRs #1-#7, squash-merged on GitHub), and step 3 skips it. If
what it finds does not match any point in this procedure, Enoch MUST stop and tell the Operator
what it found.

## Git Work in the Worktree
Enoch's sandbox keeps `.git/worktrees` read-only, so git commands that change the worktree
(switching its branch, merging, committing, and the completion, which commits and tags there)
fail in Enoch's session. Until Enoch runs where that is allowed (e.g. in a devcontainer), the
Operator runs them: Enoch gives the Operator one single-line command at a time, run from the
repository root (e.g. `git -C .worktrees/<release-tag> commit ...`), waits for the Operator to
report the result, and checks it before the next step. Enoch MUST NOT try these commands itself
or ask to run them outside its sandbox (`COUNCIL.md`, "Sandboxing and 'Technical Obstacles'").
Commands that only read the worktree, writing files in it, and pushing from it are Enoch's.

## Procedure
1. **Ask for the worktree.** Enoch's sandbox blocks `git worktree add` and `git worktree remove`,
   so Enoch asks the Operator to create a worktree of the Release Branch at the git-ignored path
   `.worktrees/` (e.g. `git worktree add .worktrees/<release-tag> agent/<release-tag>/rc`), and
   waits until the Operator says it exists. Enoch then checks that the path is a worktree of this
   repository on the Release Branch. Every git command below that names the worktree runs in it;
   the current checkout stays on the branch whose tooling runs the completion.
2. **Check that Validation is Accepted.** The Release's `validation` PR is approved by a
   codeowner (or was merged after that approval), and the Validation documents are `WIP`, or
   `ACTIVE`, the pre-P8 name of `WIP` that Releases from before AUTO P8 (e.g. 0.1.0) still use
   (AUTO D1, 0.2.0). If not, Enoch stops and tells the Operator.
3. **Squash-merge the step branches up, in the worktree.** From `validation` up to the Release
   Branch, each step branch is merged into its parent in the worktree, with `git merge --squash`,
   then one commit, and the parent is pushed. These are worktree commands the Operator runs (see
   "Git Work in the Worktree"); Enoch pushes each parent. No new PRs are opened, since each step
   is already Accepted. The order is `validation` → `verification` → `implementation` →
   `requirements` → `plans` → `design_choices` → `intent` → `rc`, and the worktree ends on the
   Release Branch. A step branch whose PR into its parent is merged is already merged up and is
   skipped ("Where the Release Stands"); when every step's PR is merged, this step does nothing.
   A merge conflict stops the procedure, and Enoch tells the Operator.
4. **Obtain approval.** In the worktree, where the current branch is the Release Branch, Enoch
   follows the `release-approval` skill through its step 7 (recording the approval), with two
   changes. In that skill's step 5, Enoch's restatement MUST describe what this procedure will do,
   not what `release-approval` says: archive the Release's step documents to
   `council/releases/released/<release-tag>/`, set the Release working copy to RELEASED and the
   step documents to COMPLETED, write the working copy back to the plan in `council/releases/`,
   make one commit and the annotated tag `<release-tag>` on the Release Branch, have Enoch push
   the branch and the tag, and merge the Release Branch into its parent (`main`, or, for a minor
   Release, its major release's `plans` branch; see step 7) once a codeowner approves its PR. In that skill's step 7, the Operator makes the commit, since it is in the worktree. In
   place of that skill's step 8, Enoch continues with step 5 below. A refusal, a request for
   changes, or no reply ends the procedure as `release-approval` step 9 says.
5. **Run the completion.** Enoch asks the Operator to run, from the current checkout,
   `make complete-release TAG=<release-tag> WORKTREE=<path>`, where `<path>` is the worktree. It
   archives the step documents, sets the statuses, writes the working copy back to the plan, and
   makes one commit and the tag on the worktree's Release Branch, leaving the current checkout
   unchanged. Enoch checks the result:
   - Exit status 1: a check failed and nothing was changed. Enoch reports the failed checks to
     the Operator and stops.
   - Exit status 2: the completion failed after its checks passed, and it tried to restore what
     it had changed. Enoch reports the error, checks the worktree for anything left changed
     (`git -C <path> status`), tells the Operator what it finds, and stops.
6. **Push the Release Branch and the tag.** `git push origin agent/<release-tag>/rc`, then
   `git push origin <release-tag>`. This overrides `release-approval`'s rule that the agent does
   not push, as "Enoch Roles" in `council/ROLES.md` allows.
7. **Merge the Release Branch into its parent.** The parent is `main`, or, for a minor Release,
   its major release's `plans` branch (the base of its `rc` PR; `METHODOLOGY.md`, "Release"). If
   the Release Branch has no open PR into its parent, Enoch opens one (`scripts/agent-gh pr create
   --base <parent> --head agent/<release-tag>/rc`). Once a codeowner approves it, Enoch merges it
   into the parent with a merge commit. If the session cannot merge (e.g. its settings deny
   merging), Enoch says so and asks the Operator how to proceed.
8. **Close the Release's step PRs and bring the next stack up to date.** Each of the Release's
   own step PRs that is still open (its head is an `agent/<release-tag>/<step>` branch, squash-
   merged in step 3) is closed with a comment naming the squash commit on its parent; it is not
   retargeted. Enoch then retargets each other open PR whose base was the Release Branch (e.g. the
   next Release's `rc` PR) to the Release Branch's parent (step 7); it stays open until its own
   Release is completed. When the parent is `main`, Enoch, in the current checkout, merges `main`
   down every open Release stack, in stack order from its `rc`, so each stack holds the completed
   Release, resolving conflicts on the completed Release's archived step documents in `main`'s
   favor and pushing each branch. Enoch then switches back to the branch it started on. Any other
   conflict stops the procedure, and Enoch tells the Operator.
9. **Ask for the worktree's removal.** Enoch asks the Operator to remove the worktree (e.g.
   `git worktree remove .worktrees/<release-tag>`), and tells the Operator the Release is
   completed.

## UAT Form
A Release Branch is in the UAT form when it is named `agent/uat/<release-tag>/rc`, as every branch
of a UAT is named `agent/uat/<release-tag>/<name>` (AUTO "UAT Isolation"). In the UAT form:
 - where the Release Branch's parent would be `main` (steps 4, 7, and 8), it is
   `agent/uat/<version>/main`, where `<version>` is the tag of the Release whose UAT it is; a
   minor Release's parent is its major release's UAT-form `plans` branch, as usual
 - the completion logs the `git tag` command it would have run instead of tagging, so step 6
   pushes no tag, and the restatement in step 4 says no tag is made

## Open Questions

## Proposals

## Discussion
- Adopted PARK P8 in `council/projects/parking-lot.md`. Step 7 merges the Release Branch into
  its parent with a merge commit once a codeowner approves its PR: `main`, or, for a minor
  Release, its major release's `plans` branch, opening the PR if there is none. Step 8 retargets
  the other PRs based on the Release Branch to that parent and, when the parent is `main`, merges
  `main` down every open Release stack from its `rc`. Step 4's restatement and "UAT Form" now name
  the Release Branch's parent; a UAT-form parent is `agent/uat/<version>/main` only where it
  would be `main`. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-16 14:41)

## Future
