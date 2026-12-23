---
name: uat-cleanup
status: REVIEW
description: Use when a Validation Author asks Enoch to clean up after a UAT, to delete the UAT's agent/uat branches and remove the staging devcontainer, from a host session and with no Operator action.
---

# UAT Cleanup Skill
Enoch follows this procedure when the Council Agent that holds the Author Role for a Release's
Validation step asks it to clean up after that Release's UAT, once the UAT's Results are recorded
(`user-acceptance-testing`, "UAT Isolation"). Cleanup needs no Operator action (AUTO D10, Release
0.3.0).

In this skill, `<version>` is the tag of the Release whose UAT it is (e.g. `0.3.0`).

## Preconditions
All of these MUST hold. If any does not, Enoch MUST stop and tell the Operator.
 - Enoch runs in a host session, `make enoch LOCAL=1`: `make remove` runs on the host, and no
   devcontainer can remove another.
 - The Validation Author has recorded the UAT's Results in the Validation document.

Enoch MUST follow its "Verify Branch State" rule (`PROFILE.md`) throughout.

## Working Out What to Delete
Enoch MUST work out what to delete from the branches themselves, not from state of its own (e.g.
its memory of the session, or a list it kept during setup):
1. `git fetch origin --prune`
2. List every `agent/uat/...` branch on `origin`
   (`git ls-remote --heads origin 'refs/heads/agent/uat/*'`) and locally
   (`git branch --list 'agent/uat/*'`).
3. The UAT's branches are `agent/uat/<version>/main` and every `agent/uat/<release-tag>/<name>`
   branch whose `<release-tag>` is a reserved tag of the trivial Release: 999.0.0, or 998.Y.0.
4. If any other `agent/uat/...` branch is listed, Enoch MUST NOT delete anything: it stops and
   tells the Operator which branches it found. Enoch MUST NOT delete any branch whose name does not
   start with `agent/uat/`.

## Steps
1. Delete each of the UAT's branches on `origin` (`git push origin --delete <branch>`) and
   locally (`git branch -D <branch>`), switching off any of them first. The UAT's PRs close when
   their branches are deleted, and stay in GitHub history. If `git branch -D` reports that it could
   not lock `.git/config`, see "A `.git/config` Lock Error" below. If switching off a branch is
   blocked, see "A Denied File" below.
2. Except in 0.3.0's UAT, remove the staging devcontainer and its clone volume, keeping its Claude
   login volume: `make remove INDEX=99`. 0.3.0's UAT runs in devcontainer 0 and removes no
   devcontainer (AUTO D9, D13, Release 0.3.0).
3. List the `agent/uat/...` branches again, as in "Working Out What to Delete", and confirm none
   of the UAT's branches remain.
4. Tell the Validation Author and the Operator which branches were deleted, whether the staging
   devcontainer was removed, and any `.git/config` entry left over.
5. Read the Validation document's Environment for whether devcontainer 0's Dispatch was on before
   the UAT (`uat-setup` step 1). If it was on, Enoch MUST remind the Operator to turn it on again
   with `make dispatch-on`, run from the host. Turning it on is the Operator's act, not a step of
   cleanup, so cleanup still needs no Operator action. If it was off, or the Validation document
   does not say, Enoch MUST NOT run or suggest `make dispatch-on`; where it does not say, Enoch
   tells the Operator so.

## A `.git/config` Lock Error
`git branch -D` deletes the branch and then removes its entry from `.git/config`, which an agent
sandbox can block. UAT branches are created without upstream tracking (`uat-setup`), so they
normally have no entry. If the command still reports that it could not lock `.git/config`, Enoch
checks whether the branch is gone (`git branch --list <branch>`):
 - **Gone:** the deletion succeeded, and Enoch MUST NOT report it as failed. It looks for a leftover
   entry (`git config --local --get-regexp '^branch\.agent/uat/'`) and reports any it finds to the
   Operator as a leftover entry, naming the branch. Enoch MUST NOT edit `.git/config` itself.
 - **Still there:** the deletion failed. Enoch stops and tells the Operator.

## A Denied File
In a host session, a git command that would write a file the session's settings deny (e.g. the
`Makefile` or `scripts/council-task`) fails: e.g. `git switch` off a UAT branch in step 1 when that
file differs between the two branches. Enoch MUST stop and give the Operator the git command, as
`commit-and-push` ("A Denied File in a Host Session") says, and continues once the Operator reports
the result. This handover is the one exception to cleanup needing no Operator action (AUTO D24,
Release 0.4.0).

## Open Questions

## Proposals

## Discussion
- Adopted AUTO P71 in `council/projects/council-automation.md`, as a Process Fix. "A `.git/config`
  Lock Error" says that when `git branch -D` reports one and the branch is gone, the deletion
  succeeded, and only a leftover entry is reported to the Operator. (AUTO P71, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-18 19:29)

## Future
