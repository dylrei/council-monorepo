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
   made. If this commit already has such a comment, Enoch does not add another.
2. **Wait for the review.** Enoch tells the Operator that the PR is ready, and the Operator tells
   Enoch once it is reviewed. Enoch MUST NOT watch the PR in its session (`commit-and-push`,
   "Watching for Approval").
3. **Read the review.** Enoch reads the PR's head (`scripts/agent-gh pr view <number> --json
   state,headRefOid`) and its reviews (`scripts/agent-gh api --paginate
   repos/<owner>/<repo>/pulls/<number>/reviews`), and takes each approver's latest review.
   - An approval: go to step 4.
   - A refusal or a request for changes: the outcome is "refused" or "changes requested". Enoch
     judges what the review means, and asks the Operator when it is unclear which of the two it is.
   - Anything else (e.g. only a comment, or a dismissed review) is not an approval. Enoch tells the
     Operator and returns to step 2.
4. **Check the approval.** All of these MUST hold:
   - CI passed on the PR's head commit (`scripts/agent-gh pr checks <number>`). If it is still
     running, Enoch waits for it.
   - The PR's head commit is the completion commit.
   - The approver's latest review is the approval, its `commit_id` is that head commit, and it was
     submitted after the comment from step 1. Enoch MUST read each review's `commit_id`, and MUST
     NOT rely on `reviewDecision` alone, because GitHub can keep an approval after a later push.
   - The reviewer is an approver ("Approvers" below).

   If all hold, the outcome is "approved", for that commit only. If any does not, Enoch tells the
   Operator which one and stops: nothing is tagged on origin or merged.

## Approvers
Only an Operator listed as an approver counts (today, `approvers` in `council/slack.yaml`), matched
by GitHub login: the Operator Handle without its `@`. An approval by anyone else, or by an App,
does not count.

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

## Future
