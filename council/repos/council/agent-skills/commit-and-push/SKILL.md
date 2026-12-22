---
name: commit-and-push
status: REVIEW
description: Use when it is time to commit and push code.
---

# Commit and Push Skill
Council Agents SHOULD regularly "save" their progress whenever a significant 
unit/tranche of work has been performed.

Events that SHOULD trigger a commit and push include:
 - When an Operator asks for one
 - When a step is completed and the next step is Operator review
 - All step-related artifacts (e.g., Intent document) have resolved all Open Questions

Performing a commit and push does not require additional permission from the Operator; the agent 
SHOULD commit and push on its own.

A "commit and push" consists of:
 - Running `make check` and `make test` before committing; code and documentation that don't pass 
   MUST NOT be committed. If a check fails because of a file the agent may not edit (Read Role), 
   the agent MUST stop and tell the Operator
 - Adding every changed file in the working tree, as `council/ROLES.md` "Git Access" requires
 - Committing changes with a commit message that summarizes decisions and features, but not 
   questions or future items, and that ends with a git trailer carrying the Combined Identifier 
   (`council-identity`), e.g. 
   `Council-Identifier: @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5`
 - Pushing changes, naming the remote and the branch explicitly: `git push origin <branch>`. 
   Agents MUST NOT use `git push -u` or `--set-upstream`, or otherwise write upstream tracking: 
   that writes `.git/config`, which agent sandboxes block because git config can make git run 
   other commands
 - Opening an acceptance PR (if one does not already exist) that targets the branch's nearest 
   parent in the step-branch stack (`METHODOLOGY.md`), e.g. `agent/<release-tag>/plans` → 
   `agent/<release-tag>/design_choices`, so that PRs are stacked like their branches
 - Adding a PR comment for each commit that summarizes the decisions made and features added in 
   that commit
 - Updating the PR description whenever the scope of the PR changes, so that it summarizes the 
   decisions made and features added in the branch

PR comments and the PR description MUST be signed with the Combined Identifier 
(`council-identity`).

## Authentication
Council Agents authenticate to GitHub as the Council GitHub App, never with an Operator's 
credentials. git needs no extra step: agent sessions configure `scripts/github_app_token.py` as 
git's credential helper. `gh` MUST be given the App's token on each call, e.g. 
`scripts/agent-gh pr create ...`. If a token cannot be 
issued, or git or `gh` fails to authenticate, the agent MUST stop and tell the Operator, and MUST 
NOT fall back to other credentials.

## Watching for Approval
Only an agent that holds the Author Role for the current step (`council/ROLES.md`, with the step 
taken from the branch name) watches a PR; any other agent that commits and pushes MUST NOT watch 
it. In a step that has no Author Role (e.g. Verification), the agent that opened the acceptance 
PR watches it instead. After opening an acceptance PR, or pushing to one, that agent MUST watch the PR in the 
background until a codeowner approves it, a codeowner requests changes, or the PR is closed or 
merged. The watch polls the PR about every five minutes and mints a token for each poll, e.g. 
`scripts/agent-gh pr view <number> --json state,headRefOid,latestReviews,reviewDecision`.

An approval counts only when it was given on the PR's current head commit: the agent checks each 
reviewer's latest approving review's commit against `headRefOid`, not `reviewDecision` alone, 
because GitHub keeps an approval after later pushes. `gh pr view` leaves the commit of each review 
in `latestReviews` empty, so the agent reads it as `commit_id` from the reviews API, e.g. 
`scripts/agent-gh api repos/<owner>/<repo>/pulls/<number>/reviews`. If the only approval is on an 
older commit, the agent keeps watching and tells the Operator the PR needs approval on its current 
head.

When the watch ends, the agent MUST tell the Operator what happened and act on it as 
`METHODOLOGY.md` requires (e.g. setting `WIP` when a document is Accepted). At the start of a 
session on a step branch, that agent MUST check that branch's open PR the same way, because an 
approval can arrive while no session is running.

## Merging Branches
Changes flow down the branch stack, never up. An agent MAY bring its branch up to date by merging 
(not rebasing) its parent branch, or any branch above it in the stack, into it, e.g. merging 
`agent/<release-tag>/design_choices` into `agent/<release-tag>/plans`. If that merge has conflicts 
in files the agent may not edit (Read Role), the agent MUST stop and tell the Operator.

An agent MUST NOT merge its branch, or any other branch, into a parent branch or `main`: it MUST 
NOT merge PRs, push to a parent branch, or prompt Operators to merge on its behalf. Merging changes 
into a parent branch is outside the scope of this skill. The one exception is Enoch, which MAY 
merge pull requests a codeowner has approved (`council/ROLES.md`, "Enoch Roles").

## A Denied File in a Host Session
A host session (e.g. `make enoch LOCAL=1` or `make jefferson LOCAL=1`) cannot write the files its 
settings deny, which include the `Makefile` and `scripts/council-task` (`permissions.deny` and 
`sandbox.filesystem.denyWrite` in `.claude/<agent>-settings.json`; AUTO D24, Release 0.4.0). A 
git command that would write one of them fails there: e.g. `git switch`, `git merge`, or 
`git pull` when the file differs between the two commits. When a denied file blocks a git 
command, the agent MUST stop and give the Operator the git command to run, as one single-line 
command run from the repository root, and wait for the Operator to report the result, checking it 
before going on. The agent MUST NOT try to get around the block (e.g. by editing the file another 
way, or with a different command that writes it) or ask to run the command outside its sandbox 
(`COUNCIL.md`, "Sandboxing and 'Technical Obstacles'").

## Open Questions

## Proposals

## Discussion
- Resolved by content update. Line 19 says `make check` and `make test` run before committing, and
  code that doesn't pass them MUST NOT be committed. As Author I reworded the plain command "don't
  commit" as MUST NOT. (Q3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:39)
- Resolved by content update. Line 12 adds an Operator's request as a trigger, and lines 15-16 say
  the agent commits and pushes on its own, without asking. As Author I capitalized "should" to
  "SHOULD" and fixed the comma splice on line 15. (Q4, @dylrei :: Jefferson 0.1.0 (@dylrei) /
  Claude Opus 5.5 2026-12-14 09:39)
- Resolved by adopting P3 in `council/ROLES.md`. When an agent uses this skill, it MUST commit every
  changed file in the working tree, including files on which it holds only the Read Role (e.g. an
  Operator's edits). (Q1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:47)
- Resolved by the Operator in session. Branches are stacked in the Council Methodology, and PRs
  target the branch's nearest parent branch so that PRs are stacked as well. Writing this into line
  25 is P1. (Q5, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:47)
- Resolved by adopting P3 in `council/ROLES.md`. Every changed file in the working tree is committed,
  so changes to tracked files and files left from an earlier session are included. Line 21 still
  says "created during the session"; aligning it is P1. (Q6, @dylrei :: Jefferson 0.1.0 (@dylrei) /
  Claude Opus 5.5 2026-12-14 09:47)
- Resolved by the Operator in session: the skill should include instructions for how to
  authenticate. Writing them into the file is P2. (Q2, @dylrei :: Jefferson 0.1.0 (@dylrei) /
  Claude Opus 5.5 2026-12-14 09:50)
- Partly resolved by the Operator in session: the PR summary comment uses the Combined Identifier.
  Whether there is one comment edited after each push or a new comment for each push remains in Q7.
  (Q7, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:51)
- Resolved by the Operator in session. Each commit gets its own PR comment, and the PR has one
  description that is updated whenever the PR's scope changes. Writing this into line 26 is P3.
  (Q7, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:52)
- Resolved by the Operator in session: commit messages include the Combined Identifier. Writing
  this into lines 22-23 is P4. (Q8, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5
  2026-12-14 09:53)
- Adopted. Line 21 now adds every changed file in the working tree, and lines 27-29 say the
  acceptance PR targets the branch's nearest parent in the step-branch stack. (P1, @dylrei ::
  Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:54)
- Adopted. The new "Authentication" section (line 38) says agents authenticate as the Council
  GitHub App, pass the App's token to `gh` on each call, and stop rather than fall back to other
  credentials. (P2, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:54)
- Adopted. Lines 30-33 add a PR comment for each commit and keep the PR description updated as
  the PR's scope changes, and lines 35-36 say both are signed with the Combined Identifier.
  (P3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:54)
- Adopted. Lines 22-25 say each commit message ends with a `Council-Identifier` git trailer
  carrying the Combined Identifier. (P4, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5
  2026-12-14 09:54)
- Partly resolved by content update. Lines 20-21 say that if a check fails because of a file the
  agent may not edit (Read Role), the agent MUST stop and tell the Operator. As Author I added "the"
  before "agent" on line 20. Whether the rule applies to commits that change only documents remains
  in Q9. (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 10:02)
- Resolved by content update. Lines 19-20 now say code and documentation that don't pass
  `make check` and `make test` MUST NOT be committed, so the rule covers commits that change only
  documents. As Author I changed "doesn't" to "don't" to match the plural subject and rewrapped
  lines 19-21. (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 10:02)
- Adopted. The new "Watching for Approval" section (line 47) says the agent watches its PR in the
  background after opening or pushing to it, tells the Operator and acts when a codeowner approves
  or requests changes or the PR is closed or merged, and checks the branch's open PR at the start
  of each session on a step branch. (P5, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5
  2026-12-14 10:10)
- Resolved by the Operator in session. Changes flow in one direction only: a branch MAY pull in
  changes made upstream, but MUST NOT merge changes into its parents. Writing this into "Merging
  Branches" is P6. (Q10, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 10:22)
- Adopted. "Merging Branches" (lines 59-66) says changes flow down the branch stack, never up: an
  agent MAY merge (not rebase) a parent or higher branch into its own, stops on conflicts in Read
  Role files, and MUST NOT merge into a parent branch or `main`, merge PRs, push to a parent
  branch, or prompt Operators to merge. (P6, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5
  2026-12-14 10:23)
- Adopted. "Watching for Approval" (lines 48-59) now says only an agent with the Author Role for
  the current step watches the PR and checks it at the start of a session; any other agent that
  commits and pushes MUST NOT watch it. (P7, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5
  2026-12-14 10:49)
- Adopted. "Watching for Approval" now says that in a step with no Author Role (e.g.
  Verification), the agent that opened the acceptance PR watches it. (P8, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:44)
- Adopted P5 in `council/projects/council-automation.md`. "Merging Branches" now names Enoch as the
  one exception: it MAY merge pull requests a codeowner has approved (`council/ROLES.md`, "Enoch
  Roles"). (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:49)
- Updated at the Operator's request in session. "Pushing changes" now says to push with an explicit
  remote and branch (`git push origin <branch>`) and never to use `git push -u` or
  `--set-upstream`, since writing upstream tracking writes `.git/config`, which the agent sandbox
  blocks. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:26)
- Adopted PARK P4 in `council/projects/parking-lot.md`. "Watching for Approval" now counts an
  approval only when it was given on the PR's current head, checking each approving review's
  commit against `headRefOid` rather than `reviewDecision` alone, since GitHub keeps an approval
  after later pushes. P4 named the review's `commit` in `latestReviews`, but `gh pr view` returns
  it empty (checked on PRs #13 and #19), so the commit is read as `commit_id` from the reviews
  API. An approval only on an older commit keeps the watch going,
  and the agent tells the Operator the PR needs approval on its current head. (@dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-16 15:02)

## Future
