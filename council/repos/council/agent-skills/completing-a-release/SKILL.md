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
is already done (e.g. a parent that already holds a step's squash merge) is not repeated. If what
it finds does not match any point in this procedure, Enoch MUST stop and tell the Operator what
it found.

## Procedure
1. **Ask for the worktree.** Enoch's sandbox blocks `git worktree add` and `git worktree remove`,
   so Enoch asks the Operator to create a worktree of the Release Branch at the git-ignored path
   `.worktrees/` (e.g. `git worktree add .worktrees/<release-tag> agent/<release-tag>/rc`), and
   waits until the Operator says it exists. Enoch then checks that the path is a worktree of this
   repository on the Release Branch.
2. **Check that Validation is Accepted.** The Release's `validation` PR is approved by a
   codeowner and the Validation documents are `WIP`. If not, Enoch stops and tells the Operator.
3. **Squash-merge the step branches up.** From `validation` up to the Release Branch, Enoch
   merges each step branch into its parent with `git merge --squash`, then one commit, and pushes
   the parent. It opens no new PRs, since each step is already Accepted. The order is
   `validation` → `verification` → `implementation` → `requirements` → `plans` →
   `design_choices` → `intent` → `rc`. A merge conflict stops the procedure, and Enoch tells the
   Operator.
4. **Obtain approval.** In the worktree, where the current branch is the Release Branch, Enoch
   follows the `release-approval` skill through its step 7 (recording the approval). In place of
   that skill's step 8, Enoch continues with step 5 below. A refusal, a request for changes, or no
   reply ends the procedure as `release-approval` step 9 says.
5. **Run the completion.** From the current checkout, Enoch runs
   `make complete-release TAG=<release-tag> WORKTREE=<path>`, where `<path>` is the worktree. It
   archives the step documents, sets the statuses, writes the working copy back to the plan, and
   makes one commit and the tag on the worktree's Release Branch, leaving the current checkout
   unchanged. If it fails, Enoch reports the error to the Operator and stops; the completion has
   changed nothing.
6. **Push the Release Branch and the tag.** `git push origin agent/<release-tag>/rc`, then
   `git push origin <release-tag>`. This overrides `release-approval`'s rule that the agent does
   not push, as "Enoch Roles" in `council/ROLES.md` allows.
7. **Merge the Release Branch into `main`.** Once a codeowner approves the Release Branch's PR,
   Enoch merges it into `main`. If the session cannot merge (e.g. when run with `LOCAL=1`, whose
   settings deny merging), Enoch says so and asks the Operator how to proceed.
8. **Bring the next stack up to date.** Enoch retargets each open PR whose base was the Release
   Branch (e.g. the next Release's `rc` PR) to `main`; it stays open until its own Release is
   completed. Enoch then merges `main` into each retargeted PR's head branch, resolving conflicts
   on the completed Release's archived step documents in `main`'s favor, and pushes it. Any other
   conflict stops the procedure, and Enoch tells the Operator.
9. **Ask for the worktree's removal.** Enoch asks the Operator to remove the worktree (e.g.
   `git worktree remove .worktrees/<release-tag>`), and tells the Operator the Release is
   completed.

## UAT Form
When the Release Branch is in the UAT form (`agent/uat/<release-tag>/rc`), `main` means
`agent/uat/<version>/main`, and the completion logs the `git tag` command it would have run
instead of tagging (AUTO "UAT Isolation"), so step 6 pushes no tag.

## Open Questions

## Proposals

## Discussion

## Future
