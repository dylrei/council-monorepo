---
name: uat-setup
status: REVIEW
description: Use when a Validation Author asks Enoch to set up a UAT, to have the Operator turn devcontainer 0's Dispatch off and create the stand-in for main and the trivial Release and Project with their reserved tags and code, before the UAT Script's first step.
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

## No Upstream Tracking
Every UAT branch MUST be created without upstream tracking, in every clone, so that deleting it
leaves no entry in `.git/config` to remove:
 - a new branch: `git switch --no-track -c <branch> <start-point>`
 - a branch another clone pushed: `git switch --no-track -c <branch> origin/<branch>`, not
   `git switch <branch>`, which sets up tracking
 - pushing: `git push origin <branch>`, without `-u` or `--set-upstream`

## Steps
1. Turn off devcontainer 0's Dispatch, so that it starts no session on a real Task during the UAT
   (AUTO D13, Release 0.4.0). Enoch cannot reach devcontainer 0 from the staging devcontainer, so
   it asks the Operator to:
   - say whether devcontainer 0's Dispatch is on: `council-task dispatch status`, run in
     devcontainer 0 (e.g. `make exec`), says "Dispatch is on" or "Dispatch is off"
   - turn it off from the host with `make dispatch-off`, which lets a running session finish

   Enoch MUST NOT go on to step 2 until the Operator confirms that Dispatch is off. It tells the
   Validation Author whether it was on, and the Validation Author records whether it was on in the
   Validation document's Environment, where `uat-cleanup` reads it (Enoch keeps no state of its
   own).
2. `git fetch origin`
3. Create the stand-in for `main`, `agent/uat/<version>/main`, at the commit under test, and push
   it (`git push origin <commit>:refs/heads/agent/uat/<version>/main`). It gets no commits of its
   own: everything that would merge to `main` during the UAT merges into it instead.
4. Write the trivial Project file in `council/projects/`, with `code: UATX`, and the trivial
   Release documents in `council/releases/` (e.g. `release-999_0_0.md`, `release-998_1_0.md`), as
   the Test Plan describes. Each trivial Release document's "Validation" section MUST name a
   one-step UAT script in which the Operator confirms the trivial feature is present.
5. Start the trivial major release, 999.0.0, as `METHODOLOGY.md` "Release" describes, in the UAT
   form: every branch is `agent/uat/<release-tag>/<name>` (e.g. `agent/uat/999.0.0/rc`), and
   `agent/uat/<version>/main` stands in for `main` as the base of the Release Branch and the target
   of its PR. The documents from step 4 are committed on the Release Branch, as a Release's plan
   and working copy are. Enoch MUST NOT start 998.1.0 yet ("Reaching 998.1.0").
6. Every PR the UAT opens MUST have a title starting with `UAT:`.
7. Enoch MUST NOT create or push any tag during the UAT; where a skill or `make` target would tag,
   it logs the `git tag` command instead (`council/ROLES.md` "UAT Branches").
8. Tell the Validation Author and the Operator which branches and PRs were created, that 999.0.0's
   step runs come next, and that every clone used in the UAT follows "No Upstream Tracking". The
   UAT's Script then starts.

## Reaching 998.1.0
A minor Release's `rc` stacks on its major release's `plans` branch, so 999.0.0's Intent, Design
Choices, and Plans MUST be run before 998.1.0 starts. They are ordinary step runs, by each step's
own Author and with each step's PR approved, on UAT-form branches (`agent/uat/999.0.0/intent`,
`design_choices`, `plans`), with minimal documents.

Once 999.0.0's Plans are Accepted, Enoch starts 998.1.0 the same way as step 5, with
`agent/uat/999.0.0/plans` as the base of `agent/uat/998.1.0/rc` and the target of its PR.

## Open Questions

## Proposals

## Discussion
- Adopted AUTO P68 in `council/projects/council-automation.md`, as a Process Fix. Step 4 now starts
  only 999.0.0, and "Reaching 998.1.0" has its Intent, Design Choices, and Plans run as step runs,
  with minimal documents, before 998.1.0 starts on its `plans` branch. (AUTO P68, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18 19:29)
- Adopted AUTO P71, as a Process Fix. "No Upstream Tracking" has every UAT branch created without
  upstream tracking, in every clone. (AUTO P71, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-18 19:29)

## Future
