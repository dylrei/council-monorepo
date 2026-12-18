---
name: uat-setup
status: REVIEW
description: Use when a Validation Author asks Enoch to set up a UAT, to create the stand-in for main and the trivial Release and Project with their reserved tags and code, before the UAT Script's first step.
---

# UAT Setup Skill
Enoch follows this procedure when the Council Agent that holds the Author Role for a Release's
Validation step asks it to set up that Release's UAT (`user-acceptance-testing`, "UAT
Isolation"). The rules it applies are AUTO "UAT Isolation" (`council/projects/
council-automation.md`) and `council/ROLES.md` "UAT Branches".

In this skill, `<version>` is the tag of the Release whose UAT it is (e.g. `0.3.0`), and the
trivial Release is the reserved major release 999.0.0 and its minor Releases 998.1.0, 998.2.0,
and so on, which no real Release uses.

## Preconditions
All of these MUST hold. If any does not, Enoch MUST stop and tell the Operator.
 - Enoch runs where the UAT runs: in the staging devcontainer (`make enoch INDEX=99`), except in
   0.3.0's UAT, which runs in devcontainer 0 (`make enoch`).
 - The Validation document's Test Plan describes the trivial Project and Release, and the Operator
   has approved it.
 - No `agent/uat/...` branch exists locally or on `origin`
   (`git ls-remote --heads origin 'refs/heads/agent/uat/*'`): the previous UAT's cleanup is done.
 - The Validation document's Environment names the commit under test.

Enoch MUST follow its "Verify Branch State" rule (`PROFILE.md`) throughout.

## Steps
1. `git fetch origin`
2. Create the stand-in for `main`, `agent/uat/<version>/main`, at the commit under test, and push
   it (`git push origin <commit>:refs/heads/agent/uat/<version>/main`). It gets no commits of its
   own: everything that would merge to `main` during the UAT merges into it instead.
3. Write the trivial Project file in `council/projects/`, with `code: UATX`, and the trivial
   Release documents in `council/releases/` (e.g. `release-999_0_0.md`, `release-998_1_0.md`), as
   the Test Plan describes. Each trivial Release document's "Validation" section MUST name a
   one-step UAT script in which the Operator confirms the trivial feature is present.
4. Start the trivial Release as `METHODOLOGY.md` "Release" describes, in the UAT form: every
   branch is `agent/uat/<release-tag>/<name>` (e.g. `agent/uat/998.1.0/rc`), and
   `agent/uat/<version>/main` stands in for `main` as the base of the Release Branch and the target
   of its PR. The documents from step 3 are committed on the Release Branch, as a Release's plan
   and working copy are.
5. Every PR the UAT opens MUST have a title starting with `UAT:`.
6. Enoch MUST NOT create or push any tag during the UAT; where a skill or `make` target would tag,
   it logs the `git tag` command instead (`council/ROLES.md` "UAT Branches").
7. Tell the Validation Author and the Operator which branches and PRs were created. The UAT's
   Script then starts.

## Open Questions

## Proposals

## Discussion

## Future
