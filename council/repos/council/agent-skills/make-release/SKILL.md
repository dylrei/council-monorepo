---
name: make-release
status: REVIEW
description: Use when deciding whether a Release is complete, to check that every feature the Release identifies, including features added or removed during development, has been implemented.
---

# Make Release Skill
A Council Agent uses this skill to determine whether every feature identified for a Release has
been implemented. A Release's scope can change while it is developed: later steps can add features
the Release document did not list, and Operators can drop or defer listed ones. The skill builds
the Release's current feature list from every step's documents, then checks each feature against
the Implementation.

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
The agent records a "Feature Coverage" table in the Release working copy:

| Feature | Origin | Decided by | Traces to | Implemented | Evidence |
|---|---|---|---|---|---|
| <feature> | listed / added / dropped | <Discussion entry or document> | D<n>, T<n>, R<n> | yes / no / n/a | <tests, ledger lines, live checks> |

The Release is complete when every feature is either implemented or a decided drop, and no
feature is left not decided. The agent then tells the Operator the result, listing every feature
that is not implemented or not decided.

## Open Questions
- **Q1** [UPSTREAM] Which step runs this skill, and with which role? The Release Candidate step
  ("establishing whether all release-related work has been merged", `METHODOLOGY.md`) fits, but
  it has no branch, documents, or roles in `council/ROLES.md` yet. Before Verification is another
  option, or as a precondition of `release-approval`. (@dylrei :: Jefferson 0.1.0 / Claude Opus
  5.5 2026-12-14 20:41)
- **Q2** [DOWNSTREAM] Where does "Feature Coverage" go: the Release working copy's "Release
  Candidate" section, or a document of its own? Writing to the Release working copy needs the
  Author Role on it (`council/ROLES.md`). (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14
  20:41)
- **Q3** [CLARIFY] Should the Release working copy's "Included Work" be updated to add the added
  features and strike the dropped ones, so that the record in `council/releases/` shows what the
  Release delivered, or does "Feature Coverage" alone record the change? (@dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-14 20:41)
- **Q4** [OTHER] The name `make-release` is close to `make complete-release`, which tags the
  Release and is a different action. Should the skill be named for what it does (e.g.
  `release-coverage`)? (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:41)

## Proposals

## Discussion

## Future
