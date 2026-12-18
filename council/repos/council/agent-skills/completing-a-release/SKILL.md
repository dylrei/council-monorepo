---
name: completing-a-release
status: REVIEW
description: Use when Enoch completes a Release whose Validation is Accepted, to squash-merge its step branches up, run the completion in a worktree of the Release Branch, obtain approval on the Release Branch's PR, push the tag, merge into the parent branch, and bring the next Release's stack up to date.
---

# Completing a Release Skill
Enoch follows this procedure to complete a Release end to end (`council/projects/
council-automation.md`, "Completing a Release"). The completion itself runs as
`make complete-release TAG=<release-tag> WORKTREE=<path>`, in a worktree of the Release Branch,
so that the current checkout's tooling can complete any Release Branch without merging its code
into that Release's tag.

The approval of the Release's Validation PR starts this procedure. Until Enoch acts on approvals
itself, the Operator tells Enoch. One more approval is needed, of the Release Branch's PR (the
`rc` PR) on the completion commit: it authorizes both the release tag and the merge.

## Where the Release Stands
Enoch keeps no state of its own. At the start of the session, and again before each step below,
Enoch MUST work out where the Release stands from branches, PRs, and statuses: which step
branches exist locally and on origin, whether each step's PR is approved or merged, the
frontmatter statuses of the Release working copy and its step documents, whether the Release
Branch holds the completion commit (`Complete Release <release-tag>`) and whether it was pushed or
reverted, the reviews and comments on the `rc` PR, and whether the tag `<release-tag>` exists
locally and on origin. It MUST NOT rely on a state file, on memory of an earlier session, or on
what a document says should be true ("Verify Branch State" in Enoch's `PROFILE.md`).

`RELEASED` on the Release Branch does not show that the Release is completed: the completion sets
it before the approval, and the approval is what makes it count.

A step that is already done (e.g. a parent that already holds a step's squash merge) is not
repeated. A squash merge leaves no ancestry to check, so a step branch whose PR into its parent is
merged counts as already merged up (e.g. 0.1.0's step PRs #1-#7, squash-merged on GitHub), and
step 3 skips it. A step that ran again after changes were requested is merged up again. If what
Enoch finds does not match any point in this procedure, it MUST stop and tell the Operator what it
found.

## Git Work in the Worktree
Enoch creates and removes the worktree, and runs the git commands and the completion in it, where
its session allows that (e.g. in a devcontainer).

Where it does not (e.g. a host session, whose sandbox keeps `.git/worktrees` read-only), Enoch
hands those commands to the Operator: one single-line command at a time, run from the repository
root (e.g. `git -C .worktrees/<release-tag> commit ...`). It waits for the Operator to report the
result, and checks it before the next step. Once its session has blocked such a command, Enoch MUST
NOT try to get around the block or ask to run the command outside its sandbox (`COUNCIL.md`,
"Sandboxing and 'Technical Obstacles'"). Commands that only read the worktree, writing files in it,
and pushing from it stay Enoch's.

## Procedure
1. **Create the worktree.** Enoch creates a worktree of the Release Branch at the git-ignored path
   `.worktrees/` (`git worktree add .worktrees/<release-tag> agent/<release-tag>/rc`), and checks
   that the path is a worktree of this repository on the Release Branch. Every git command below
   that names the worktree runs in it; the current checkout stays on the branch whose tooling runs
   the completion.
2. **Check that Validation is Accepted.** The Release's `validation` PR is approved by a
   codeowner (or was merged after that approval), and the Validation documents are `WIP`, or
   `ACTIVE`, the pre-P8 name of `WIP` that Releases from before AUTO P8 (e.g. 0.1.0) still use
   (AUTO D1, 0.2.0). If not, Enoch stops and tells the Operator.
3. **Squash-merge the step branches up, in the worktree.** From `validation` up to the Release
   Branch, each step branch is merged into its parent in the worktree, with `git merge --squash`,
   then one commit, and the parent is pushed. No new PRs are opened, since each step is already
   Accepted. The order is `validation` → `verification` → `implementation` → `requirements` →
   `plans` → `design_choices` → `intent` → `rc`, and the worktree ends on the Release Branch. A
   step branch whose PR into its parent is merged is already merged up and is skipped ("Where the
   Release Stands"); when every step's PR is merged, this step does nothing. A merge conflict stops
   the procedure, and Enoch tells the Operator.
4. **Say where the approval is given.** The `rc` PR targets the Release Branch's parent: `main`,
   or, for a minor Release, its major release's `plans` branch (`METHODOLOGY.md`, "Release"). If
   the Release Branch has no open PR into its parent, Enoch opens one (`scripts/agent-gh pr create
   --base <parent> --head agent/<release-tag>/rc`). In the worktree, Enoch writes in the "Release
   Approval" section of the Release working copy that the approval is given on the `rc` PR, naming
   its number, and commits that file. The GitHub review is the record of the approval, so nothing
   is added to that section afterwards.
5. **Export the remaining Tasks.** This step applies only once Release 0.4.0 has built
   `council-task`; until then, Enoch skips it. Enoch runs `council-task export` and commits the
   exported Tasks of the Release in the worktree. If any Task of the Release is still open, Enoch
   stops and tells the Operator. No Task is made for the completion itself.
6. **Run the completion.** From the current checkout,
   `make complete-release TAG=<release-tag> WORKTREE=<path>`, where `<path>` is the worktree. It
   archives the step documents to `council/releases/released/<release-tag>/`, sets the Release
   working copy to `RELEASED` and the step documents to `COMPLETED`, writes the working copy back
   to the plan in `council/releases/`, and makes one commit on the worktree's Release Branch,
   leaving the current checkout unchanged. Until Release 0.4.0 changes it to make only the commit,
   it also makes the tag `<release-tag>`, which MUST stay local until step 9. Enoch checks the
   result:
   - Exit status 1: a check failed and nothing was changed. Enoch reports the failed checks to
     the Operator and stops.
   - Exit status 2: the completion failed after its checks passed, and it tried to restore what
     it had changed. Enoch reports the error, checks the worktree for anything left changed
     (`git -C <path> status`), tells the Operator what it finds, and stops.
7. **Check and push the completion commit.** Enoch runs `make -C <path> check` and
   `make -C <path> test` on the completion commit. If either fails, Enoch pushes nothing, tells the
   Operator, and stops. If both pass, it runs `git push origin agent/<release-tag>/rc`. It MUST NOT
   push the tag here (e.g. with `--tags` or `--follow-tags`). The completion runs before the
   approval because `main`'s ruleset dismisses approvals when commits are pushed.
8. **Obtain approval on the `rc` PR.** Enoch follows the `release-approval` skill, which comments
   on the PR saying what approval authorizes, and, once the Operator has reviewed it, checks CI and
   that the approval was given on the exact head commit. Only its outcome "approved" leads to step
   9. A refusal or a request for changes goes to "Refusal or Requested Changes" below.
9. **Push the tag.** Enoch checks that the local tag points to the approved commit
   (`git rev-parse "<release-tag>^{commit}"`); if it does not, Enoch stops and tells the Operator.
   Once `make complete-release` no longer makes the tag, Enoch creates it here, at the approved
   commit (`git tag -a <release-tag> -m "Release <release-tag>" <approved-commit>`). Then
   `git push origin <release-tag>`, as "Enoch Roles" in `council/ROLES.md` allows.
10. **Merge the Release Branch into its parent**, with a merge commit, and only at the approved
    commit: `scripts/agent-gh pr merge <number> --merge --match-head-commit <approved-commit>`. If
    the session cannot merge (e.g. its settings deny merging), Enoch says so and asks the Operator
    how to proceed.
11. **Close the Release's step PRs and bring the next stack up to date.** Each of the Release's
    own step PRs that is still open (its head is an `agent/<release-tag>/<step>` branch, squash-
    merged in step 3) is closed with a comment naming the squash commit on its parent; it is not
    retargeted. Enoch then retargets each other open PR whose base was the Release Branch (e.g. the
    next Release's `rc` PR) to the Release Branch's parent (step 4); it stays open until its own
    Release is completed. When the parent is `main`, Enoch, in the current checkout, merges `main`
    down every open Release stack, in stack order from its `rc`, so each stack holds the completed
    Release, resolving conflicts on the completed Release's archived step documents in `main`'s
    favor and pushing each branch. Enoch then switches back to the branch it started on. Any other
    conflict stops the procedure, and Enoch tells the Operator.
12. **Remove the worktree** (`git worktree remove .worktrees/<release-tag>`). Enoch tells the
    Operator the Release is completed.

## Refusal or Requested Changes
Nothing is tagged on origin or merged. In the worktree, Enoch reverts the completion commit with a
new commit (`git revert --no-edit <completion-commit>`) and pushes the Release Branch. The revert
puts the Release back to `TESTING` and its step documents back to `WIP` in their step folders.

After a refusal, Enoch then tells the Operator and stops. When changes are requested:
 - If they are only to the Release document or the completion, Enoch makes them and continues from
   step 5, so a new completion commit gets its own comment and approval.
 - If they are to a step's work, Enoch merges the Release Branch down the Release's stack, from
   `intent` to `validation`, so that every step branch holds the squash merges and the revert, and
   pushes each branch. A merge conflict stops the procedure, and Enoch tells the Operator. That
   step's documents and those of every step after it then go from `WIP` to `REVIEW`: Enoch sets
   them if `council/ROLES.md` allows it, and otherwise asks the Operator to. Those steps run again,
   each with a new PR if its PR was closed, and the approval of Validation starts this procedure
   again.

While `make complete-release` still makes the tag, the completion cannot run again until the
unpushed local tag is gone. Enoch MUST NOT move or delete a tag, so it asks the Operator to delete
it (`git tag -d <release-tag>`), after checking that the tag is not on origin
(`git ls-remote --tags origin <release-tag>`). If it is on origin, Enoch stops and tells the
Operator.

## UAT Form
A Release Branch is in the UAT form when it is named `agent/uat/<release-tag>/rc`, as every branch
of a UAT is named `agent/uat/<release-tag>/<name>` (AUTO "UAT Isolation"). The same procedure
applies in the UAT form, including the approval on the `rc` PR, except that:
 - where the Release Branch's parent would be `main` (steps 4, 10, and 11), it is
   `agent/uat/<version>/main`, where `<version>` is the tag of the Release whose UAT it is; a
   minor Release's parent is its major release's UAT-form `plans` branch, as usual
 - no tag is made or pushed: the completion logs the `git tag` command it would have run instead
   of tagging (step 6), the comment in step 8 says that no tag is made, and step 9 is skipped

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
- Adopted AUTO P74 in `council/projects/council-automation.md`, as a Process Fix. One approval of
  the `rc` PR, on the completion commit, replaces the Slack approval and Confirmation. The
  completion now runs, is checked, and is pushed without its tag before the approval (steps 4-7);
  the tag is pushed and the branch merged after it (steps 8-10). "Refusal or Requested Changes" is
  new, and "Where the Release Stands" and "UAT Form" match. (AUTO P74, @dylrei :: Jefferson 0.1.0 /
  Claude Opus 5.5 2026-12-18 19:29)
- Adopted AUTO P76, as a Process Fix. "Git Work in the Worktree" and steps 1, 3, 6, and 12 have
  Enoch run the worktree commands where its session allows it, and hand them to the Operator only
  where it does not. (AUTO P76, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18 19:29)
- Adopted AUTO P77. Step 5 exports and commits the Release's remaining Tasks, only once Release
  0.4.0 has built `council-task`. (AUTO P77, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18
  19:29)

## Future
