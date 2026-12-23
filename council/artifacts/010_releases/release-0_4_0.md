---
name: release-0_4_0
tag: 0.4.0
status: WIP
description: >-
  The working copy for Release 0.4.0, a minor Release of 1.0.0
---

# Release 0.4.0

## Goals
1. Drive agents with Tasks, and give Enoch the skills to start a Release, advance its Tasks, and 
   act on a step's approval
2. Start agents on their Tasks without the Operator starting each session
3. Serve as a canary under AUTO's canary rules ("Development 'Canary' Context"), as a minor 
   Release of 1.0.0

## Included Work
### AUTO
 - "Agent Tasking", with its first test case (`T11`-`T14`, changed by P77): open Tasks in a SQLite 
   database on a shared volume, reached through `council-task`, and completed Tasks exported to the 
   repository at the end of each step and of the Release. A UAT has its own database, which 
   `uat-cleanup` removes
 - "Listener and Dispatch", a minimal Dispatch only (part of `T21`): it watches for Tasks that wait 
   for an agent and starts that agent through the launcher, one session at a time
 - "Usage Check" with no terminal (part of `T23`, changed): Dispatch starts nothing above 95%, or when 
   the usage cache is missing or more than 5 hours old, and shows why
 - "Enoch" and "Build Workflow" (`T15`, `T16`)
 - "Approving a Step", Enoch's part (`T17`), changed by "Workflow Streamlining": Enoch creates the 
   next step's branch after the PR carrying the `WIP` commit is approved, and sets `WIP` back to 
   `REVIEW` when changes are requested
 - "Workflow Streamlining"
 - "Completing a Release": `make complete-release` makes only the completion commit, and the release 
   tag is created after the `rc` PR is approved
 - Fixes from 0.3.0's Validation, built first: "Devcontainer" initializes the clone's submodules 
   (P69) and keeps allowlisted hosts reachable when their addresses change (P70), and "Usage Check" 
   takes a test cache for one command (P73). `make` targets say when `docker` is missing (P75), 
   the devcontainer image includes `vim` (P78), and text copied in a devcontainer session reaches the 
   host's clipboard, by an easy fix or a small `make` target (P79)

From Tranche C of `council/artifacts/040_plans/1_0_0-AUTO.md`, and parts of `T21` and `T23` from Tranche D. 
Its `agent/0.4.0/rc` stacks on `agent/1.0.0/plans`.

Baseline assumption: 0.4.0 uses 1.0.0's Intent and Design Choices, referring to them and recording 
where it departs from them, starting with replacing 1.0.0 AUTO D9 ("Workflow Streamlining") 
and changing D11 (P74, P67) and D15 and D19 (P77). 
`T28`'s automation stays in 0.6.0, built on the replaced D9.

## Completion Criteria (Definition of "Done")
 - The Agent Tasking first test case runs end to end, with Dispatch starting the Task's author
 - Dispatch starts nothing, and shows why, above 95% of plan usage and when the usage cache is missing 
   or more than 5 hours old
 - Open Tasks cause no commits, and each completed Task is in the repository once
 - Enoch, from a terminal, starts a Release, advances its Tasks, and creates the next step's branch 
   and Tasks after an approval
 - A step is closed with the Author setting `WIP`, writing the working-copy summary, and pushing 
   before the PR is approved; after the approval, Enoch creates the next step's branch
 - A session in a devcontainer has the external skills its `PROFILE.md` names
 - `vim` opens a file in a devcontainer shell
 - Text copied in a devcontainer session can be pasted on the host, twice in a row
 - An allowlisted host whose addresses change after the container starts stays reachable, and a host 
   not on the allowlist stays blocked
 - `COUNCIL_USAGE_CACHE=<path> make enoch` reads that cache in a devcontainer, whatever other 
   sessions are running
 - `make complete-release` creates no tag, and 0.4.0's own tag is created after its `rc` PR is 
   approved

## Intent
Accepted: `020_intent/0_4_0-AUTO.md` (PR #44), which refers to 1.0.0's Intent 
(`020_intent/1_0_0-AUTO.md`) for whatever does not change. No new goals: 0.4.0 is the first Release 
to deliver the center of 1.0.0's, agents driven by Tasks and orchestrated by Enoch. In scope are the 
AUTO items in "Included Work"; the Listener, Event queue, session records, health checks, and Slack 
messages about waiting Tasks (0.5.0), approvals that start work by themselves from GitHub (0.6.0), 
and more than one Dispatch session at a time are out. Departures from 1.0.0's Intent: "Workflow 
Streamlining" is added; approvals are given only in GitHub, and Slack only notifies; with no 
terminal, nothing starts above 95% and nobody is asked; Dispatch starts every agent through the 
launcher; open Tasks are not in git. The fixes from 0.3.0's Validation come first. 0.4.0 closes its 
own steps the new way from Verification on. Guardrails added include holding a Task that fails or 
makes no progress, a limit on sessions without the Operator, and no agent session behind the changed 
firewall until the Operator decides, after a live check, that it works. The step produced AUTO P80-P83, 
all adopted.

## Design Choices
Accepted: `030_design_choices/0_4_0-AUTO.md` (PR #45), which refers to 1.0.0's and 0.3.0's Design 
Choices for whatever does not change, and evaluates them. It changes 1.0.0 AUTO D9, D11, D15, D19, 
D22, and D29, and parts of 1.0.0 AUTO D7 and 0.3.0 AUTO D3 and D14. New decisions:
 - D1, D8, D9, D20: open Tasks live in one SQLite database behind `council-task`, which runs from the 
   image. Each Task has its own clone, waits for exactly one thing, and is claimed by the session 
   working on it.
 - D2, D10, D12, D13, D18, D21, D22: Dispatch runs behind a switch that persists, one per Task 
   database, and starts the longest-waiting Task first. With no terminal, nothing starts above 95% of 
   plan usage or on a usage cache that is missing, unreadable, or more than 5 hours old. It holds a 
   Task family after 8 sessions without the Operator, ends a session after 4 hours, and keeps a log 
   of each.
 - D11, D19, D24: `council-task` takes the actor from the session's environment and refuses Operator 
   acts in Dispatch sessions. On the host it runs in the devcontainer, and host sessions cannot edit 
   it or the `Makefile`.
 - D3, D14-D17, D23: the Author closes a step before its approval, which starts only Enoch. Enoch MAY 
   signal acceptance of a step's work, approvals are checked by one command, Enoch creates a step's 
   Tasks together, and the Operator reports an approval by answering a Task. Skills are added and 
   removed to match.
 - D4: `make complete-release` makes only the completion commit; Enoch tags after the approval.
 - D5-D7: the devcontainer fixes, including a root process that keeps allowlisted hosts reachable 
   through `/etc/hosts`, and `make copy`.

No prototypes were run. The step produced AUTO P84, which is adopted.

## Plans
Accepted: `040_plans/0_4_0-AUTO.md` (PR #46), which evaluates Tranche C of the 1.0.0 Plans (1.0.0 
AUTO T11-T17) and the parts of 1.0.0 AUTO T21 and T23 brought forward. 1.0.0 AUTO T12 is dropped, 
since a Task has its name from the start and no file moves. Twenty tickets in four Tranches, built 
one at a time in number order, about 20 agent sessions:
 - A, fixes from 0.3.0's Validation: `T1` submodules and `vim`, `T2` clearer `make` targets, a test 
   usage cache, and `make copy`, `T3` allowlisted hosts stay reachable. Done when the Operator has 
   checked these live and decided that the changed firewall works.
 - B, Tasks: `T4`-`T6` `council-task`, from creating a Task to exporting it, `T7` a clone per Task, 
   `T8` claims, `T9` Tasks from a host session. Done when a Task goes from creation to its exported 
   file at a terminal, with no commit while it was open.
 - C, Dispatch: `T10` the launcher with no terminal, `T11` Dispatch, `T12` its limits, `T13` the 
   `agent-tasking` skill, `T14` the first test case. Every limit is built before the first session 
   starts with nobody at a terminal.
 - D, Enoch and "Workflow Streamlining": `T15` a completion that creates no tag, `T16` the approval 
   check, `T17`-`T20` the closing, advancing, approving, and starting skills. Done when they are in 
   place for 0.4.0's Verification.

Much of the work is outside Implementation's grant: the Operator applies the `Makefile`, 
`.devcontainer/`, `scripts/`, and `.claude/` changes Hamilton drafts, the `REQUIRED.md` line, and the 
`council/ROLES.md` grants (between the `implementation` and `verification` branches), and Jefferson 
writes the skills, profiles, `METHODOLOGY.md`, and `FRAMEWORK.md`. Implementation closes under the 
rules on `agent/0.4.0/requirements`.

Main risks: the changed firewall may fail its live check (its commit can be reverted without holding 
up the other tickets), `T11` is the least certain estimate, `T14` runs an agent unattended on the 
`implementation` branch, and Enoch's skills get their first full use in 0.4.0's own Verification and 
Validation. The step produced no AUTO Proposals.

## Requirements
Accepted: `050_requirements/0_4_0-AUTO.md` (PR #47), responding to the 0.4.0 Plans (`T1`-`T20`) and 
Design Choices (AUTO D1-D24). Eighty-one requirements (R1-R81), grouped by ticket, and ten live 
checks (LC1-LC10). "Interfaces" fixes the commands, environment variables, and JSON that the tests 
use; everything else is Implementation's choice. Main decisions:
 - R13: devcontainers share one volume of Tasks and one of Task clones, except 99, which has its own.
 - R14, R71: a step's closing Author creates the approval Task already waiting for the Operator.
 - R22, R23: only a Task's author, its owner, or the Operator can change what it waits for.
 - R38, R39: a claim is a file lock that ends with its session; no timeout decides it.
 - R41, R43: on the host, `scripts/council-task` refuses `export` and `create --body-file`, and 
   Enoch's and Jefferson's sessions cannot write ten files that run, or set what runs, outside the 
   sandbox.
 - R46, R50: the launcher exits 75 for "not started", and the Task keeps waiting.
 - R66: `scripts/check-approval` checks an approval, for a step or a completion.

Tests are in `src/council_monorepo/tests/auto/test_0_4_0_t<n>_*.py`, run under `make test` with no 
network, Docker, or Claude login. Older tests of behaviour 0.4.0 changes were moved there and 
rewritten. Requirements on skills, profiles, and `METHODOLOGY.md` are checked by their text only; 
0.4.0's Validation shows whether the procedures work. The Operator performs the live checks during 
Implementation, except LC9 (Hamilton) and LC10 (Enoch, before creating the Verification branch). A 
failed live check blocks its ticket, except as the Plans' "Risks" say for `T3`. `make test`: 264 
passed, 196 xfailed. The step produced no AUTO Proposals.

## Implementation
Paused by the Operator on 2026-12-22, until the way roles and access are organized is improved; no
further work on 0.4.0 is done until the Operator resumes it. At the pause, T1-T4, T7-T12, and T15
are complete, with LC1-LC7 passed, and Dispatch is off in devcontainers 0 and 99. T13's
`agent-tasking` skill and its rule changes are committed as they stood, with `make check` and `make
test` passing, but not reviewed. T14 and T17-T20 are not started, and T16 waits on LC9.

## Verification

## Release Candidate

## Validation

## Release Approval

## Open Questions

## Proposals

## Discussion
- Decided by the Operator in session, with AUTO P74: "Included Work" adds the `make complete-release`
  change, and "Completion Criteria" a check of it. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:53)
- Decided by the Operator in session: "Included Work" and "Completion Criteria" add AUTO P69, P70, and
  P73, built first. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Decided by the Operator in session: "Goals", "Included Work", and "Completion Criteria" add AUTO P75
  and P77 and a minimal Dispatch, moved from Release 0.5.0. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Resolved by the Operator in session, as recommended, with an age limit of 5 hours: with no terminal,
  Dispatch starts nothing above 95% until the window resets, or with an older cache until an
  interactive session refreshes it. "Included Work" and "Completion Criteria" say so. A missing cache
  is treated as an old one. (Q1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:19)
- Decided by the Operator in session: "Included Work" and "Completion Criteria" add AUTO P78 (`vim`).
  "Included Work" also says that `uat-cleanup` removes a UAT's Task database, as P77 decided. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:21)
- Decided by the Operator in session: "Included Work" and "Completion Criteria" add AUTO P79 (copying
  out of a devcontainer), kept small. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:24)
- Finalized by the Operator in session, as one Release: the devcontainer fixes are built first in it
  rather than split into their own Release. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:28)
- Decided by the Operator in session: Enoch writes the Intent and Design Choices summaries on 
  `agent/0.4.0/plans`, not on each approved step's branch as AUTO "Approving a Step" says, because the 
  Plans branch already existed and both PRs were approved. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 23:32)
- Decided by the Operator in session: 0.4.0 is paused after committing and pushing its work as it
  stands, until the way roles and access are organized is improved. "Implementation" says where it
  stopped. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-22 17:00)

## Future
