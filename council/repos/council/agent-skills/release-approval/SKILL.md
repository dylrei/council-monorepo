---
name: release-approval
status: REVIEW
description: Use when an Operator asks for a Release to be approved and completed through Slack, to obtain an approver's approval and exact Confirmation before running the completion.
---

# Release Approval Skill
A Council Agent follows this procedure to obtain an approver's approval, through Slack, to
complete a Release, and then completes it or records why not. It uses the commands in
`python -m council_monorepo.interaction` (`post`, `await`, `record`) and
`make complete-release TAG=<release-tag>`.

## Preconditions
All of these MUST hold. If any does not, the agent MUST stop and tell the Operator.
 - An Operator asked for this Release's approval in this session.
 - The current branch is `agent/<release-tag>/rc`, the working tree is clean, and the Release
   working copy (`council/artifacts/010_releases/release-<release-tag-with-underscores>.md`) has
   `status: TESTING`.
 - `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` are set in the environment.

## Commands
Every command prints one JSON object. Exit statuses: 0 success; 1 error; 3 `await` timed out;
4 `await --expect` received a different reply. On exit status 1 the agent MUST stop and tell the
Operator. Every `post` MUST pass `--agent "<agent-identifier>"`, including replies in the 
request thread, and the agent MUST NOT start an `await` until the `post` before it has succeeded.

## Procedure
1. **Set the deadline.** The wait is set now: 60 minutes unless the Operator gives another.
   Every `await` below MUST pass the time left until this deadline as `--timeout`.
2. **Post the request.** `post --agent "<agent-identifier>" --text "<request>"`. The request
   names the Release, summarizes its Completion Criteria and status, and asks the approver to
   approve or refuse. Keep the returned `ts` as the request thread.
3. **Await the reply.** `await --thread <ts> --from <approver-handle> --timeout <seconds left>`.
   On exit status 3, go to step 9 with outcome `no-reply`.
4. **Classify the reply** as approval, refusal, request for changes, or unclear. The agent MUST
   judge the reply's meaning, not its keywords. A reply that is not clearly one of the first
   three is unclear, and MUST NOT count as an approval.
   - Unclear: `post --thread <ts>` asking the approver to approve, refuse, or say what should
     change; then return to step 3.
   - Refusal: go to step 9 with outcome `refusal`, passing the reply's `ts` as `--reply`.
   - Request for changes: go to step 9 with outcome `changes`, passing the reply's `ts` as
     `--reply`.
   - Approval: keep the reply's `ts` and go to step 5.
5. **Restate and ask for the Confirmation.** `post --thread <ts>` saying exactly what completion
   will do: set the Release working copy to RELEASED, set the Release's step documents to
   COMPLETED, write the working copy back to the plan in `council/releases/`, and make one
   commit and the annotated tag `<release-tag>`, all locally; the Operator pushes. Ask the
   approver to reply `confirm <release-tag>` exactly to proceed.
6. **Await the Confirmation.** `await --thread <ts> --from <approver-handle> --expect
   "confirm <release-tag>" --timeout <seconds left>`.
   - Exit status 0: the Confirmation is accepted; keep its `ts` and go to step 7.
   - Exit status 4: the agent MUST NOT act on it. Classify the reply as in step 4: refusal or
     request for changes goes to step 9; anything else gets a `post --thread <ts>` repeating the
     exact phrase required, then repeat step 6.
   - Exit status 3: go to step 9 with outcome `no-reply`.
7. **Record the approval.** `record --release <release-tag> --thread <ts> --outcome approval
   --summary "<summary>" --reply <approval ts> --confirmation <confirmation ts>`, then commit
   only the Release working copy locally with the message
   `Record approval of Release <release-tag>`. The agent MUST NOT push.
8. **Complete the Release.** `make complete-release TAG=<release-tag>`. On success, `post
   --thread <ts>` that the Release is completed and tagged locally, and tell the Operator that
   the branch and the tag `<release-tag>` are ready to push. On failure, post that completion
   failed, report the error to the Operator, and stop.
9. **Record and stop.** `record --release <release-tag> --thread <ts> --outcome
   <refusal|changes|no-reply> --summary "<summary>" [--reply <ts>]`, post a short closing reply
   in the thread (except after `no-reply`, where a closing post is optional), tell the Operator
   the outcome, and stop. Nothing is completed, tagged, or committed beyond the record.

## Rules
 - The agent MUST NOT run `make complete-release` unless an approval it classified is followed
   by a Confirmation that `await --expect` accepted from an approver.
 - The agent MUST NOT supply the text of Slack messages to `record`; `record` fetches them by
   `ts`.
 - Only `--from` handles listed as approvers in `council/slack.yaml` may give the approval or the
   Confirmation. The agent MUST NOT treat a reply from anyone else as either.
 - The agent MUST NOT push the branch or the tag.

## Open Questions

## Proposals

## Discussion

## Future