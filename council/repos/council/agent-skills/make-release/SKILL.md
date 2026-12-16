---
name: make-release
status: REVIEW
description: Use when a Release's Implementation is Approved, to check that every feature the Release identifies, including features added or dropped during development, has been implemented, and if so to tag the commit as a release candidate.
---

# Make Release Skill
A Council Agent uses this skill to determine whether every feature identified for a Release has
been implemented. A Release's scope can change while it is developed: later steps can add features
the Release document did not list, and Operators can drop or defer listed ones. The skill builds
the Release's current feature list from every step's documents, then checks each feature against
the Implementation. If every feature has been implemented, the agent tags the commit as a release
candidate.

## When It Runs
The skill runs when the Release's Implementation is Approved: a codeowner approves the
Implementation step's acceptance PR. The agent that watches that PR (`commit-and-push`, "Watching
for Approval"), which holds the Author Role for the Implementation step, runs it as part of acting
on the approval. It checks the approved commit, the head of `agent/<release-tag>/implementation`.

## Inputs
For the Release (`<release-tag>`), the agent reads:
 - the Release working copy (`council/artifacts/010_releases/`): "Included Work" and "Completion
   Criteria", including the Discussion entries that record changes to them
 - for each Project, the Intent, Design Choices, Plans, Requirements, and Implementation documents
   for the Release, including their Discussion and Future sections
 - the test results of `make test` on the branch being checked

## Building the Feature List
A feature is an item of "Included Work" or a "Completion Criteria" item in the Release working
copy. The agent then traces each item down the steps (Intent → Design Choices D<n> → Plans T<n> →
Requirements R<n>) and adds to the list any Design Choice, ticket, or requirement that no item
traces to. Each feature is recorded with its origin:
 - **listed**: in the Release document
 - **added**: first appears in a later step's document
 - **dropped**: listed or added, then removed or deferred (e.g. moved to a document's Future
   section)

An added or dropped feature counts only if a Council Operator decided it: a Discussion entry, an
Operator's edit to the document, or an Accepted step document records the decision. Otherwise the
agent MUST record an Open Question asking the Operator to confirm it, and the feature counts as
not decided.

## Checking Implementation
A feature is implemented when all of these hold:
 - every requirement it traces to has a test that passes in `make test` with no `xfail` marker
 - every ticket it traces to has a `complete` line in the Implementation document's Ledger
 - every live check its requirements name has a passing result recorded in the Implementation
   document
 - no Open Question remains on it in its Implementation document

A dropped feature needs no implementation, but its decision MUST be recorded.

## Recording the Result
The agent records a "Feature Coverage" table in the "Release Candidate" section of the Release
working copy:

| Feature | Origin | Decided by | Traces to | Implemented | Evidence |
|---|---|---|---|---|---|
| <feature> | listed / added / dropped | <Discussion entry or document> | D<n>, T<n>, R<n> | yes / no / n/a | <tests, ledger lines, live checks> |

The agent also updates the working copy's "Included Work", so that the Release's record shows
what it delivered:
 - an added feature is added under its Project, followed by "(added in <step>; <decision>)"
 - a dropped feature is struck through (`~~<feature>~~`), followed by "(dropped in <step>;
   <decision>)"

where `<decision>` points to the Discussion entry or document that records the Operator's
decision. Features not decided are not changed until the Operator decides them.

All release-related work has been implemented when every feature is either implemented or a
decided drop, and no feature is left not decided.

## Tagging the Release Candidate
If all release-related work has been implemented, the agent tags the approved commit as a release
candidate and pushes the tag:
 1. `git fetch --tags origin`
 2. Find the highest existing `<release-tag>-rc.<n>` tag; the new serial is `n + 1`, or `1` if
    there is none.
 3. `git tag -a <release-tag>-rc.<serial> -m "Release candidate <release-tag>-rc.<serial>"
    <approved-commit>`
 4. `git push origin <release-tag>-rc.<serial>`

The agent then tells the Operator the tag it created.

When the approved commit's branch is in the UAT form (`agent/uat/`, AUTO "UAT Isolation"), the
agent MUST NOT create or push the tag. It works out the serial as in steps 1-2, then logs the
`git tag` command it would have run (step 3) instead of tagging and pushing the tag: it records
the command in the "Release Candidate" section of the Release working copy, below the "Feature
Coverage" table, and tells the Operator. Off the UAT form, it tags as usual.

If any feature is not implemented or not decided, the agent MUST NOT tag. It tells the Operator
the result, listing every feature that is not implemented or not decided.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the skill runs when Implementation is Approved, and if all
  release-related work has been implemented, the commit is tagged `<release>-rc.<serial_id>`. The
  new "When It Runs" section has the Implementation PR's watching agent run it on the approved
  commit, and "Tagging the Release Candidate" creates and pushes the next `-rc.<n>` tag. Pushing a
  tag needs a grant (P7 in `council/ROLES.md`). (Q1, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:55)
- Resolved by content update, as the Operator decided in session. "Recording the Result" puts
  the "Feature Coverage" table in the Release working copy's "Release Candidate" section. (Q2,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:57)
- Resolved by content update, as the Operator decided in session. "Recording the Result" now
  updates "Included Work": added features are added with "(added in <step>; <decision>)", and
  dropped ones are struck through with "(dropped in <step>; <decision>)". (Q3, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:57)
- Resolved by the Operator in session: the skill keeps the name `make-release`. (Q4, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:57)

## Future
