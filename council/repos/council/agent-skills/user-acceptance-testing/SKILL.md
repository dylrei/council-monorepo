---
name: user-acceptance-testing
status: REVIEW
description: Use in the Validation step when the Validation mode is User Acceptance Testing (UAT), to write a staged test of the Release, walk an Operator through it, and record the results.
---

# User Acceptance Testing Skill
Validation is a staged, practical test of the Release Candidate, recorded in the Release's
Validation document (`100_validation/`, `METHODOLOGY.md`). The Validation mode is set in the
Release document's "Validation" section; when the Release names none, the mode is User Acceptance
Testing (UAT). This skill applies only when the mode is UAT.

The Council Agent that holds the Author Role for the Validation step (`council/ROLES.md`) performs
it.

## Writing the Test
The agent writes these sections of the Validation document, drawn from the Release's Goals and
Completion Criteria and from any thresholds in its "Validation" section:
 - **Test Plan**: one scenario per Goal or Completion Criterion, each naming what it shows and its
   pass condition.
 - **Environment**: what the Operator needs before starting: the commit under test, setup
   commands, accounts, tokens, and test data, and how to reset afterwards. The test MUST NOT touch
   production data or Release records unless the Release says so; use a throwaway Release or test
   data where it can.
 - **Script**: numbered steps for each scenario, each with the action the Operator takes and the
   expected result.

Steps the agent can run itself (e.g. commands) it MAY run, but every result that the Release's
goals put in the Operator's hands MUST be observed by the Operator.

## Walking the Operator Through It
The agent walks the Operator through the Script one step at a time: it states the step and the
expected result, waits for the Operator to report what happened, and records it in the "Results"
section before moving on:

| Step | Result | Observed | Operator | Time |
|---|---|---|---|---|
| S<n>.<m> | pass / fail / blocked | <what happened> | <Operator Handle> | YYYY-MM-DD HH:MM |

When a step fails or is blocked, the agent records it and asks the Operator whether to continue,
retry, or stop. It MUST NOT change the Release Candidate's code during Validation.

## Outcome
A scenario passes when every step in it passes and its pass condition holds. The test passes when
every scenario passes.
 - If the test passes and `make check` passes, the agent records the outcome in the Validation
   document and in the Release's "Validation" section, then commits and pushes with
   `commit-and-push`.
 - If the test does not pass, the agent records each failure as an Open Question in the Validation
   document and tells the Operator. It does not commit and push until the Operator decides.

## Features Added After Validation
When features are added to the Release after a Validation has passed (e.g. a new release
candidate from `make-release`), the agent checks whether each added feature relates to the
Release's Completion Criteria.
 - If none does, the agent tells the Operator, who MAY waive further testing. The agent records the
   waiver in the Validation document's "Results" section, naming the added features, the
   Operator, and the time, then commits and pushes with `commit-and-push`.
 - Otherwise, or if the Operator does not waive it, the agent adds scenarios for the added
   features and walks the Operator through the test again, as above.

## Open Questions

## Proposals

## Discussion
- Updated at the Operator's request in session. The new "Features Added After Validation"
  section lets an Operator waive further testing when the features added after a passed
  Validation are unrelated to the Completion Criteria, recorded in the Validation document;
  otherwise the test is repeated with scenarios for the added features. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 09:19)

## Future
