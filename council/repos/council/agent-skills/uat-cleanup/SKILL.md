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
   their branches are deleted, and stay in GitHub history.
2. Except in 0.3.0's UAT, remove the staging devcontainer and its clone volume, keeping its Claude
   login volume: `make remove INDEX=99`. 0.3.0's UAT runs in devcontainer 0 and removes no
   devcontainer (AUTO D9, D13, Release 0.3.0).
3. List the `agent/uat/...` branches again, as in "Working Out What to Delete", and confirm none
   of the UAT's branches remain.
4. Tell the Validation Author and the Operator which branches were deleted and whether the staging
   devcontainer was removed.

## Open Questions

## Proposals

## Discussion

## Future
