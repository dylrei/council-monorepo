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

## UAT Isolation
A UAT is designed to be thrown away (AUTO "UAT Isolation", `council/projects/
council-automation.md`). When a Release's features need a trivial Release to test, the agent
describes the trivial Project and Release in the Test Plan, and the Operator approves them before
the UAT starts. Then:
 - **Where it runs:** a UAT MUST run in the staging devcontainer (`INDEX=99`: `make start
   INDEX=99`, and every session with `INDEX=99`), apart from devcontainer 0. 0.3.0's UAT is the
   exception: it runs in devcontainer 0 and removes no devcontainer.
 - **Setup:** before the Script's first step, the agent asks the Operator to start Enoch where the
   UAT runs and has Enoch run `uat-setup`, which creates `agent/uat/<version>/main` and the trivial
   Release and Project.
 - **PR titles:** every PR the UAT opens MUST have a title starting with `UAT:`.
 - **The trivial Release's Validation:** a one-step script in which the Operator confirms the
   trivial feature is present.
 - **Reaching the release tooling:** the trivial Release MUST reach `make-release` and
   `make complete-release` on UAT-form branches (`agent/uat/<release-tag>/<name>`), which log the
   `git tag` command they would have run instead of tagging. The agent records each logged
   `git tag` command in the Results.
 - **Cleanup:** once the Results are recorded, the agent asks the Operator to start Enoch in a host
   session (`make enoch LOCAL=1`) and has Enoch run `uat-cleanup`, which deletes the UAT's
   `agent/uat/...` branches and, except in 0.3.0's UAT, removes the staging devcontainer.

A UAT MUST NOT tag the repository or change `main`.

## Open Questions

## Proposals

## Discussion
- Updated at the Operator's request in session. The new "Features Added After Validation"
  section lets an Operator waive further testing when the features added after a passed
  Validation are unrelated to the Completion Criteria, recorded in the Validation document;
  otherwise the test is repeated with scenarios for the added features. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 09:19)

## Future
