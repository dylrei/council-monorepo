---
name: 0_4_0-AUTO
status: REVIEW
project: AUTO
release: 0.4.0
description: >-
  Plans for AUTO in Release 0.4.0, the third minor Release of 1.0.0
---
# Plans for AUTO in 0.4.0

## Context
Responds to the Accepted Design Choices `030_design_choices/0_4_0-AUTO.md` (D1-D24). This plan
delivers the AUTO items in Release 0.4.0's "Included Work": the fixes from 0.3.0's Validation,
Tasks and their first test case, a minimal Dispatch, Enoch's skills, "Workflow Streamlining", and a
completion that creates no tag.

Not tickets here, because they happen after Implementation: Enoch creating 0.4.0's Verification
branch, 0.4.0's own steps closing the new way, its Validation (the first UAT in the staging
devcontainer), and its release tag.

This document refers to the Accepted Plans for AUTO in 1.0.0 (`040_plans/1_0_0-AUTO.md`) for
whatever does not change (`METHODOLOGY.md` "Intent"). A bare `T<n>` or `D<n>` is 0.4.0's; another
Release's is named with that Release.

### Evaluation of the 1.0.0 Plans
0.4.0's scope is Tranche C of the 1.0.0 Plans (1.0.0 AUTO T11-T17), parts of 1.0.0 AUTO T21 and
T23, and work added since. Tranche C's order still holds: Tasks come before the Enoch skills that
act on them.
 - **Changed:** 1.0.0 AUTO T11 is now `T4`, with a database in place of files (D1). 1.0.0 AUTO T13 
   is now `T7` and `T13`, with a clone per Task (D8). 1.0.0 AUTO T15 is now `T20`. 1.0.0 AUTO T16 is 
   now `T18`, which also creates a step's Tasks and checks for acceptance (D14, D16). 1.0.0 AUTO T17 
   is now `T17` and `T19` (D3).
 - **Unchanged:** 1.0.0 AUTO T14 is now `T14`, with Dispatch starting the Task's author.
 - **Dropped:** 1.0.0 AUTO T12, since a Task has its name from the start and no file moves (D1).
   The status changes it began are in `T5`.
 - **Brought forward in part:** 1.0.0 AUTO T21 as `T11` and `T12`. The Event queue, routing table,
   and session records stay in 0.5.0.
 - **Replaced:** 1.0.0 AUTO T23 by `T10`, which starts nothing and says why, instead of asking in
   Slack (D2).
 - **Added:** `T1`-`T3` (fixes), `T6` (export), `T8` (claims), `T9` (host sessions), `T15` (no tag),
   and `T16` (approval check).
 - **Not in play:** Tranches A, B, and E, and the rest of Tranche D.

## Tickets
### T1: Submodules and `vim` in the devcontainer
- **Delivers:** a session in a devcontainer has the external skills its `PROFILE.md` names: the
  entrypoint initializes the clone's submodules at their pinned commits, as `council`, on first
  clone and on reuse. A failure is reported in the container's log and does not stop the container.
  `vim` opens a file in a devcontainer shell.
- **Decisions:** `AUTO D5`
- **Blocked by:** None
- **Estimate:** less than 1 session; Operator rebuilds a devcontainer and checks both

### T2: `make` targets that explain themselves, a test cache, and `make copy`
- **Delivers:** every `make` target that needs `docker` says so when it is missing, and shows an
  error from `docker compose ps` instead of "not running". `COUNCIL_USAGE_CACHE=<path> make enoch`
  reads that cache in a devcontainer for the one command. `make copy INDEX=<n>` puts the text `/copy`
  last saved in that devcontainer on the host's clipboard.
- **Decisions:** `AUTO D5`, `AUTO D7`
- **Blocked by:** None
- **Estimate:** 1 session; Operator copies text twice in a row on the host, and starts Enoch with a
  test cache

### T3: Allowlisted hosts stay reachable
- **Delivers:** a root process re-resolves every allowlisted host every 30 seconds, opens new
  addresses in the firewall, and only then writes them to `/etc/hosts`. Unused addresses expire
  after an hour, only after a successful re-resolve and never a host's last known ones. The process
  is restarted when it stops, with the firewall's rules in place, and logs every failure. The
  entrypoint gains a way to keep a process running beside the container's main one, which `T11` uses
  for Dispatch. Built as two commits, first the way to keep a process running, then the firewall
  change, so that the second can be reverted alone.
- **Decisions:** `AUTO D6`
- **Blocked by:** `T1`, `T2` (their live checks run sessions, so they come before the firewall
  changes)
- **Estimate:** 1 session; Operator runs the live check and decides whether it passed ("Dependencies")

### T4: Create, list, and show a Task
- **Delivers:** `council-task create`, `list`, and `show` work in any devcontainer, on one SQLite
  database kept on a volume all of them mount. The command is installed in the image. A Task is named
  `<agent-code>-T<serial>` when it is created, a colliding Agent Code is refused with the reason, and
  a new database continues the serials of the exported files. The actor comes from the session's
  environment, which `make <agent>` sets. The staging devcontainer has a database of its own, and
  `make remove INDEX=99` and `uat-cleanup` remove it with its session logs.
- **Decisions:** `AUTO D1`, `AUTO D11`
- **Blocked by:** None
- **Estimate:** 1 session; Operator rebuilds a devcontainer
- **Boundaries:** refines 0.3.0 AUTO D14; reads the Operators INTR keeps in `council/slack.yaml`

### T5: A Task from `DRAFT` to `COMPLETED`
- **Delivers:** `council-task` carries a Task through review, questions, answers, and each status
  change, with its history. Every open Task waits for exactly one of its author, its owner, the
  Operator, or other Tasks, and a wait that would form a circle is refused. A Task can be held, and
  only an Operator act releases it. `--operator @<handle>` records the Operator's words in a terminal
  session, and every Operator act is refused in a session Dispatch started. `list` shows the Operator
  the Tasks waiting for them and those held. The module knows each Task's family.
- **Decisions:** `AUTO D9`, `AUTO D11`, `AUTO D22` (`reviewers` as a record only)
- **Blocked by:** `T4`
- **Estimate:** 1 session

### T6: Export completed Tasks
- **Delivers:** `council-task export` writes each `COMPLETED` Task of a Release to
  `council/artifacts/000_tasks/<author-name>/`, once, with its questions, answers, and status
  history, and reports the Release's Tasks that are still open. `make check` passes on the files.
- **Decisions:** `AUTO D1`, AUTO "Agent Tasking"
- **Blocked by:** `T5`
- **Estimate:** less than 1 session

### T7: `make <agent> TASK=<id>` in the Task's clone
- **Delivers:** the command starts the agent in a devcontainer, with the prompt to report the Task's
  status and next steps, in a clone made for that Task: on the Task's `branch`, pushing to `origin`,
  with its submodules, and kept on a volume. When the session ends, the clone is removed if it is
  clean and fully pushed. Otherwise it is kept, the Task is held, and its path is shown. A released
  Task continues in the clone it left. `LOCAL=1` with `TASK` is refused, naming the command without
  it. `make remove INDEX=99` also removes the staging devcontainer's volume of Task clones.
- **Decisions:** `AUTO D8`, `AUTO D25` (1.0.0)
- **Blocked by:** `T5`
- **Estimate:** 1 session; Operator starts a session on a Task

### T8: A session claims its Task
- **Delivers:** a session started on a Task claims it until the session ends, and a second `make
  <agent> TASK=<id>` on it is refused. When a session fails, or ends with the Task still waiting for
  that agent, the Task is held. A claim left by a crash or restart is cleared and its Task held.
- **Decisions:** `AUTO D9`, `AUTO D20`
- **Blocked by:** `T7`
- **Estimate:** 1 session

### T9: Tasks from a host session
- **Delivers:** on the host, `scripts/council-task` runs the command in running devcontainer `INDEX`,
  and stops, naming `make start`, when it is not running. Enoch's and Jefferson's host settings let
  that one script run outside the sandbox, and deny writing to it, to the `Makefile`, and to any
  other file Requirements finds that these two run on the host. The skills for host sessions say to
  stop and hand the Operator the git command when a denied file blocks it.
- **Decisions:** `AUTO D19`, `AUTO D24`
- **Blocked by:** `T4`
- **Estimate:** less than 1 session; Operator checks, in a host session, that the script runs and
  that writes to the denied files fail

### T10: The launcher with no terminal
- **Delivers:** with no terminal, the launcher starts nothing above 95% of plan usage, or when the
  cache is missing, unreadable, or more than 5 hours old. It exits with a status of its own for "not
  started", with the reason and when that can next change. At a terminal, nothing changes.
- **Decisions:** `AUTO D2`
- **Blocked by:** None
- **Estimate:** less than 1 session
- **Boundaries:** AUTO no longer asks with INTR's `post` and `await` ("AUTO / INTR")

### T11: Dispatch starts a Task's agent
- **Delivers:** Dispatch, installed in the image, runs whenever devcontainer 0 or the staging
  devcontainer does, one per Task database. While its switch is on, it starts the Task that has
  waited longest for an agent, one session at a time, in the Task's clone, and writes the session's
  output to a log that `council-task show` names. It uses a launcher installed in the image, not the
  clone's. When the launcher starts nothing, the Task keeps waiting, is not held, and does not count
  toward the 8 sessions (`T12`). When a session fails, or ends with the Task still waiting for that
  agent, the Task is held. If the clone's submodules cannot be initialized, it starts nothing and
  holds the Task. `make dispatch-on` and `make dispatch-off` work the switch, which starts off and
  survives restarts. `council-task` shows why Dispatch is starting nothing. Tested with a stand-in
  for `claude`: no real agent session starts until `T12` is complete.
- **Decisions:** `AUTO D1`, `AUTO D2`, `AUTO D8`, `AUTO D9`, `AUTO D12`, `AUTO D13`, `AUTO D21`,
  `AUTO D22`, `AUTO D10` (1.0.0)
- **Blocked by:** `T3` (only its first commit, if the firewall change is reverted), `T8`, `T10`
- **Estimate:** 1 session

### T12: Dispatch's limits
- **Delivers:** Dispatch ends a session after 4 hours and holds its Task. It holds a whole Task
  family after 8 sessions without an Operator act, and any Operator act on the family sets the count
  to 0. Both numbers are configurable. `make dispatch-off NOW=1` ends the running session and holds
  its Task. Logs older than 14 days are deleted. `uat-setup` has the Operator turn the real Dispatch
  off before a UAT, and `uat-cleanup` reminds them to turn it on again if it was on before.
- **Decisions:** `AUTO D10`, `AUTO D12`, `AUTO D13`, `AUTO D18`, `AUTO D21`
- **Blocked by:** `T11`
- **Estimate:** 1 session; Operator turns Dispatch on and off, both ways, with a session running

### T13: The `agent-tasking` skill
- **Delivers:** a skill, used by every agent, that says when to use each `council-task` command, how
  a Task moves from `DRAFT` to `COMPLETED`, and what a session Dispatch started does when it needs
  the Operator: what it can alone, then its questions on the Task, which waits for the Operator.
  `REQUIRED.md` lists it, and the profiles do not change. `FRAMEWORK.md` and `METHODOLOGY.md` no
  longer say that Tasks do not exist yet.
- **Decisions:** `AUTO D9`, `AUTO D23`
- **Blocked by:** `T6`, `T8`
- **Estimate:** less than 1 session

### T14: Agent Tasking first test case
- **Delivers:** Enoch creates a Task for Jefferson to change the minor-Release numbering in
  `METHODOLOGY.md` to (X-1).Y.0, with `branch: agent/0.4.0/implementation`. Dispatch starts
  Jefferson, who asks a question on the Task. Once it is answered, Dispatch starts Jefferson again to
  make the change, push it, and set the Task `COMPLETED`. Hamilton exports it on the same branch.
- **Decisions:** AUTO "Agent Tasking" (first test case)
- **Blocked by:** `T12`, `T13`
- **Estimate:** 1 session for Enoch and 2 for Jefferson; Operator rebuilds devcontainer 0, turns
  Dispatch on, and watches

### T15: A completion that creates no tag
- **Delivers:** `make complete-release` makes only the completion commit, on any branch, and its
  restore no longer deals with a tag. `completing-a-release` has Enoch create and push the tag only
  after the `rc` PR is approved on that commit, or log the command in the UAT form, and drops its
  text for the old behaviour.
- **Decisions:** `AUTO D4`
- **Blocked by:** None
- **Estimate:** less than 1 session

### T16: One command checks an approval
- **Delivers:** a command, told whether it checks a step or a completion, that succeeds only when
  every condition D15 sets for that one holds. It prints the approved commit, or says what failed.
  `release-approval` uses it in place of its own instructions for reading reviews.
- **Decisions:** `AUTO D15`
- **Blocked by:** None
- **Estimate:** 1 session; run against PRs already approved, without changing them

### T17: The `closing-a-step` skill
- **Delivers:** a skill with which a step's Author does all closing work before the approval: `WIP`,
  the working-copy summary, the Task export, the final PR description, the Task for Enoch to act on
  the approval (except in Validation), and commit and push. In Implementation, it includes
  `make-release`'s check that every feature is built. `commit-and-push` loses "Watching for
  Approval", and `METHODOLOGY.md` says who closes a step and when. Every changed rule says that it
  applies to 0.4.0's own steps from Verification on, and that 0.4.0's Implementation closes under the
  versions on `agent/0.4.0/requirements`.
- **Decisions:** `AUTO D3`, `AUTO D17`, `AUTO D23`
- **Blocked by:** `T13`
- **Estimate:** 1 session

### T18: The `advancing-tasks` skill
- **Delivers:** a skill with which Enoch creates a step's Tasks together, waiting on each other as
  D16 says, with one Author Task per ticket and one for the final review in Implementation. It
  checks whether the step's work can be accepted, then creates the Author's closing Task, or Tasks
  for what is missing and checks again after them. It works out each open Release's state from
  branches, PRs, statuses, and Tasks, and keeps no state file. `T19` and `T20` use it to create
  Tasks.
- **Decisions:** `AUTO D14`, `AUTO D16`, `AUTO D23`, `AUTO D18` (1.0.0)
- **Blocked by:** `T17`
- **Estimate:** 1 session

### T19: The `approving-a-step` skill
- **Delivers:** a skill with which Enoch, told that a step's PR was reviewed, runs the approval
  check, then creates the next step's branch from the approved commit and that step's Tasks. After
  Implementation, it first creates the release-candidate tag on that commit. If changes were
  requested, it sets the step's documents to `REVIEW` and creates the step's Tasks again. If the
  check fails, it says why on the Task, which waits for the Operator again. In a step with no Author,
  Enoch does the closing work. Two approvals have no next step branch: for a major Release's Plans,
  the skill hands over to `start-release` (`T20`), and for Validation, it names
  `completing-a-release`. `start-step` is removed, `make-release` keeps only the Author's part, and
  `METHODOLOGY.md` and Enoch's `PROFILE.md` match. The changed rules say which of 0.4.0's steps they
  apply to, as in `T17`.
- **Decisions:** `AUTO D3`, `AUTO D16`, `AUTO D17`, `AUTO D23`
- **Blocked by:** `T16`, `T18`
- **Estimate:** 1 session

### T20: The `start-release` skill
- **Delivers:** a skill with which Enoch starts a finalized Release: the working copy, both
  `description`s, both statuses set to `WIP`, the `rc` branch on its base and its PR, the `intent`
  branch, and Intent's Tasks. For a major Release whose Plans are approved, Enoch proposes a Release
  document for each minor Release. `uat-setup` uses it for the trivial Release. Enoch's `PROFILE.md`
  says which skill applies to which request.
- **Decisions:** `AUTO D23`, AUTO "Build Workflow", AUTO "Major Release Decomposition"
- **Blocked by:** `T18`
- **Estimate:** 1 session

## Tranches and Sequence
Tickets are built one at a time, in number order. In all, about 20 agent sessions.

### Tranche A: Fixes from 0.3.0's Validation
- **Tickets:** `T1`, `T2`, `T3`
- **Done when:** a rebuilt devcontainer has its submodules and `vim`, copied text can be pasted on
  the host twice in a row, a test cache is read, and the Operator has decided that the changed
  firewall works.
- **Why this order:** the Intent puts these first, since the rest is built and tested in the
  devcontainer they repair. The firewall is last in the Tranche, because sessions stay off it until
  its live check passes.

### Tranche B: Tasks
- **Tickets:** `T4`, `T5`, `T6`, `T7`, `T8`, `T9`
- **Done when:** an Operator and an agent at a terminal take a Task from creation to its exported
  file, with no commit made while it was open, and a second session on it is refused.
- **Why this order:** everything later acts on Tasks, and a person can watch them work before
  Dispatch starts anything.

### Tranche C: Dispatch and the first test case
- **Tickets:** `T10`, `T11`, `T12`, `T13`, `T14`
- **Done when:** the first test case has run end to end, and Dispatch starts nothing, and shows why,
  above 95% and on a missing or old cache.
- **Why this order:** `T14` is the first session to start with nobody at a terminal, so every limit
  (`T10`, `T12`) comes before it. It comes before Enoch's skills so that a flaw in Tasks or Dispatch
  is found before they are written around it.

### Tranche D: Enoch and Workflow Streamlining
- **Tickets:** `T15`, `T16`, `T17`, `T18`, `T19`, `T20`
- **Done when:** the completion creates no tag, the approval check gives the right answer on real
  PRs, and the skills are in place for 0.4.0's Verification. Validation shows them working together,
  on the trivial Release.
- **Why this order:** last, since 0.4.0 first uses these rules from Verification on. Two tickets
  with no blockers (`T15`, `T16`) can move earlier if another ticket is waiting on the Operator.

## Dependencies
- **Changes outside Implementation's grant.** Nearly every ticket changes files Hamilton cannot edit
  in that step:
  - The Operator applies changes to the `Makefile`, `.devcontainer/`, `scripts/`, and `.claude/`,
    drafted by Hamilton (`T1`-`T4`, `T7`, `T9`, `T11`, `T12`).
  - Jefferson writes the changes to skills, profiles, `METHODOLOGY.md`, and `FRAMEWORK.md`, in
    sessions on the `implementation` branch (`T4`, `T9`, `T12`, `T13`, `T15`-`T20`).
  - The Operator adds `agent-tasking`'s line to `REQUIRED.md`, on which Jefferson has only the Review
    Role (`T13`).
- **The firewall's live check (`T3`).** The Operator runs it in devcontainer 99, with no agent
  session there. Devcontainer 0 MUST NOT be started again with `make start` until the check has
  passed, or the firewall change is reverted, because that rebuilds it with the changed firewall.
- **Image rebuilds.** `council-task` and Dispatch run from the image (D1), so the Operator rebuilds
  a devcontainer before each live check that uses them.
- **`council/ROLES.md`.** The Operator applies the grants "Workflow Streamlining" names after the
  `implementation` branch exists, since Rosalind and Hamilton create the branches up to it, and
  before Enoch creates Verification's: the Author's section of the working copy, Enoch as Author in
  a step with no Author, Enoch setting `WIP` to `REVIEW` when changes are requested on a step's PR,
  and only Enoch creating step branches.
- **External services:** the Council GitHub App and a Claude login per devcontainer. Slack is not
  needed.

## Risks
- If the changed firewall fails its live check, D6 needs another design. `T3`'s second commit is then
  reverted, and the other tickets go on behind the current firewall while D6 is redesigned. `T3` and
  Tranche A stay open until a new design passes the check.
- `T11` is the least certain estimate: it is the first long-running process that starts agents.
- `T14` runs a real agent unattended on 0.4.0's own `implementation` branch. A push Hamilton makes
  meanwhile causes the second push to be rejected, so Hamilton pushes nothing while it runs.
- Devcontainers built at different times can run different versions of `council-task` on one
  database, so a change to its schema needs every devcontainer that shares it to be rebuilt.
- `T17` and `T19` change the rules on the branch Hamilton closes Implementation from, so Hamilton has
  to read the old ones on `agent/0.4.0/requirements`.
- Enoch's skills (`T17`-`T20`) are text, so tests show little about them. Their first full use is
  0.4.0's own Verification and Validation, where a flaw costs the most time.
- Where `/copy` saves its text is Claude Code's choice (`T2`), and can change with its version.
- As a canary, each step can find gaps that become AUTO Proposals and change later tickets.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session, as recommended: Hamilton drafts the `Makefile`,
  `.devcontainer/`, `scripts/`, and `.claude/` changes and the Operator applies them; Jefferson writes
  the skills, profiles, `METHODOLOGY.md`, and `FRAMEWORK.md` on the `implementation` branch. Written
  into "Dependencies". (Q1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:37)
- Resolved by the Operator in session, as recommended: the 20 tickets, their blocking edges, and
  their order stand, with the first test case (`T14`) before Enoch's skills. (Q2, @dylrei ::
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:37)
- Resolved by the Operator in session, as recommended: 0.4.0's Implementation closes under the rule
  versions on `agent/0.4.0/requirements`, and the changed rules say so. The Operator applies the
  `council/ROLES.md` grants after the `implementation` branch exists and before Enoch creates
  Verification's. Writing it into the text is P1. (Q3, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5
  2026-12-18 23:58)
- Resolved by the Operator in session, as recommended: `T3` is built as two commits, first the way
  to keep a process running, then the firewall change. If the live check fails, the second is
  reverted, and the other tickets go on behind the current firewall while D6 is redesigned. Writing
  it into the text is P1. (Q4, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 23:58)
- Resolved by the Operator in session, as recommended: Dispatch uses a launcher installed in the
  image. When the launcher starts nothing, the Task keeps waiting, is not held, and does not count
  toward the 8 sessions. `T11` lists D1, D2, and D9 under "Decisions". Writing it into the text is
  P1. (Q5, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 23:58)
- Resolved by the Operator in session, as recommended: `make remove INDEX=99` also removes the
  volume of Task clones (`T7`), and `uat-cleanup` reminds the Operator to turn Dispatch on again if
  it was on before the UAT (`T12`). Writing it into the text is P1. (Q6, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-18 23:58)
- Resolved by the Operator in session, as recommended: `T19` names the two approvals with no next
  step branch. For a major Release's Plans it hands over to `start-release` (`T20`), and for
  Validation it names `completing-a-release`. Writing it into the text is P1. (Q7, @dylrei ::
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 23:58)
- Resolved by the Operator in session, as recommended: `agent-tasking` gets one line in
  `REQUIRED.md`, which the Operator applies, and the profiles do not change. "Dependencies" says so.
  Writing it into the text is P1. (Q8, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 23:58)
- Adopted. The Operator's answers to Q3-Q8 are now in the text: Q3 in `T17`, `T19`, "Dependencies",
  and "Risks"; Q4 in `T3`, `T11`'s blockers, "Dependencies", and "Risks"; Q5 in `T11`; Q6 in `T7` and
  `T12`; Q7 in `T19`; Q8 in `T13` and "Dependencies". `T20` already covers what `T19` hands over to
  it. (P1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:03)

## Future
