---
name: release-approval
status: REVIEW
description: Use when a Release's completion commit is pushed and needs approval, to ask for it on the Release Branch's PR and to check that an approver approved that exact commit before anything is tagged or merged.
---

# Release Approval Skill
Enoch follows this procedure at step 8 of `completing-a-release`. One codeowner approval of the
Release Branch's PR (the `rc` PR), on the completion commit, authorizes both the release tag and
the merge (`council/projects/council-automation.md`, "Completing a Release"). No Slack approval or
typed Confirmation is needed, and the GitHub review is the record of the approval.

## Preconditions
All of these MUST hold. If any does not, Enoch MUST stop and tell the Operator.
 - The head of `agent/<release-tag>/rc` on origin is the completion commit, and `make check` and
   `make test` passed on it.
 - The Release Branch has an open PR into its parent.
 - The tag `<release-tag>` is not on origin.

## Procedure
1. **Say what approval authorizes.** Enoch comments on the `rc` PR, signed with the Combined
   Identifier (`council-identity`). The comment names the completion commit by its full hash, and
   says that approving the PR authorizes tagging that commit `<release-tag>` and merging the
   Release Branch into its parent, which it names. In the UAT form, it says instead that no tag is
   made. Enoch posts it with `scripts/agent-gh`, since only a comment by the Council GitHub App
   counts, and MUST NOT edit it afterwards, since an edited comment counts from its last edit. If
   this commit already has such a comment, Enoch does not add another.
2. **Wait for the review.** Enoch tells the Operator that the PR is ready, and the Operator tells
   Enoch once it is reviewed. Enoch MUST NOT watch the PR in its session (`commit-and-push`,
   "Watching for Approval").
3. **Check the approval.** Enoch runs `scripts/check-approval completion <number>`, which changes
   nothing on GitHub. Enoch MUST NOT work out the answer from the PR's reviews itself. The exit
   status says what comes next:
   - **0**: every condition holds, and it prints the approved commit. If that is the completion
     commit, the outcome is "approved", for that commit only. If it is not, Enoch tells the Operator
     and stops.
   - **3**: the approver's latest review requests changes. Enoch reads what the approver wrote on
     the PR, and the outcome is "refused" or "changes requested". When it is unclear which of the two
     it is, Enoch asks the Operator.
   - **1**: not approved. It names each condition that failed, or says why the approval cannot be
     checked. If CI is named and is still running (`scripts/agent-gh pr view <number> --json
     statusCheckRollup`), Enoch waits for it to finish and runs the command again. Otherwise, Enoch
     tells the Operator each condition named and returns to step 2, or stops if CI failed or the
     approval cannot be checked.
   - **Anything else** is an error in running the command. Enoch tells the Operator and stops.

   Until the outcome is "approved", nothing is tagged or merged.

## What Counts as an Approval
`scripts/check-approval completion` succeeds only when all of these hold:
 - The approver's latest review, not counting reviews that only comment, approves the PR's current
   head.
 - The approver is an Operator listed as one (today, `approvers` in `council/slack.yaml`), matched by
   GitHub login: the Operator Handle without its `@`. An approval by anyone else, or by an App, does
   not count.
 - CI passed on the head.
 - The approval came after the comment from step 1. An approval given before it does not count, and
   the Operator has to approve again.

## Rules
 - Enoch MUST NOT push the tag or merge the Release Branch unless the outcome is "approved".
 - An approval covers one commit. If the head of the Release Branch changes, Enoch starts again at
   step 1.
 - A statement in a session, a PR comment, or a Slack message is not an approval.
 - Slack is used only for one-way notifications (e.g. that the PR is ready for review). A failed
   post MUST NOT stop work.

## Open Questions

## Proposals

## Discussion
- Adopted AUTO P74 in `council/projects/council-automation.md`, as a Process Fix. The skill now asks
  for approval in a comment on the `rc` PR and checks CI, the approver, and that the approval is on
  the exact head commit, in place of the Slack request, the typed Confirmation, and `record`. It
  stays a separate skill, which `completing-a-release` step 8 follows. (AUTO P74, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18 19:29)
- Built AUTO 0.4.0 `T16` (R70), at the Operator's request in session. `scripts/check-approval
  completion` replaces the instructions for reading reviews and checking CI, and step 3 says what
  each exit status leads to. "What Counts as an Approval" replaces "Approvers". (AUTO 0.4.0 T16,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-21 19:45)

## Future
