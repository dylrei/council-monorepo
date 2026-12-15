---
name: verify-design-choices
status: REVIEW
description: Use in the Verification step to assess whether a Release's Implementation conforms with its Design Choices and record each nonconformance as an Open Question.
---

# Verify Design Choices Skill
In the Verification step, each Council Agent that holds the Review Role for the step
(`council/ROLES.md`) assesses, on its own, whether the Implementation conforms with the Design
Choices made for the Release, and whether the Release meets its Completion Criteria. There is one
Verification document for each Accepted Implementation document (`METHODOLOGY.md`).

## Inputs
For each Project in the Release, the agent reads:
 - the Design Choices document (`030_design_choices/<release>-<project>.md`), the binding
   authority for this step
 - the Implementation document (`060_implementation/<release>-<project>.md`), including its
   rulings and deferred minors
 - the code and tests the Implementation changed, on the Verification step branch
 - the Release working copy's "Completion Criteria"

## Assessment
For each Design Choice, the agent MUST decide whether the Implementation conforms with it, citing
evidence (files, functions, tests, or commits). A Design Choice that the Implementation does not
reach (e.g. deferred by the Release) is recorded as such, not as a nonconformance.

The agent records its assessment in the Verification document's "Conformance" section, one row
per Design Choice:

| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D<n> | <Agent Identifier> | yes / no / not reached | <files, tests, commits> |

When the agent believes the Implementation fails to conform with a Design Choice, it MUST add an
Open Question to the Verification document, classified `CLARIFY`, that names the Design Choice,
what the Implementation does instead, and where. Before adding one, the agent MUST read the Open
Questions and Discussion already in the document and MUST NOT repeat a nonconformance another
reviewer has already recorded; it MAY add its own evidence to that reviewer's row instead.

The agent MUST NOT change code or the Implementation document to remove a nonconformance. Fixes
belong to the step that owns the affected work.

## Completion Criteria
For each of the Release's Completion Criteria, the agent MUST decide whether the Release, as
implemented, meets it, citing evidence. It records its assessment in the Verification document's
"Completion Criteria" section, one row per criterion:

| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| <criterion> | <Agent Identifier> | yes / no / not yet testable | <files, tests, live checks> |

A criterion that can only be shown by practical testing is "not yet testable" and is left to
Validation; it is not an Open Question. When the agent believes a criterion is not met, it MUST
add an Open Question as for a nonconformance above.

## Resolution
Open Questions are resolved as `council-annotation` describes. A Council Operator MAY accept a
nonconformance (recorded in Discussion), or send the work back: to Implementation for a fix, or
to Design Choices or Plans for revision (`METHODOLOGY.md`). Fixed work reaches the Verification
branch only by merging down the stack (`commit-and-push` "Merging Branches"), after which the
agents re-assess the affected Design Choices.

## Completion
When no Verification document for the Release has an Open Question, the agent commits and pushes
with `commit-and-push` and awaits codeowner approval.

When the PR is Accepted, the agent that watches it sets each Verification document to `ACTIVE`,
records the outcome in the Release working copy's "Verification" section, and sets the Release
working copy to `TESTING` (`METHODOLOGY.md`).

## Open Questions

## Proposals

## Discussion

## Future
