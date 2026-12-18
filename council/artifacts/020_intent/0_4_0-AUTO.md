---
name: 0_4_0-AUTO
status: REVIEW
project: AUTO
release: 0.4.0
description: >-
  Intent for AUTO in Release 0.4.0, the third minor Release of 1.0.0
---
# Intent for AUTO in 0.4.0

Release 0.4.0 is the third minor Release of 1.0.0. This document refers to the Accepted Intent for 
AUTO in 1.0.0 (`020_intent/1_0_0-AUTO.md`) for whatever does not change, and records where 0.4.0 
departs from it (`METHODOLOGY.md` "Intent"; Release 0.4.0, "Included Work").

The reference was evaluated. 1.0.0's Goals still hold, and 0.4.0 is the first Release to deliver 
the center of them: agents driven by Tasks and orchestrated by Enoch. Unlike for 0.3.0, decisions 
made since 1.0.0's Intent was Accepted do change parts of it (AUTO P64, P67, P74, and P77). Those 
parts are listed under "Departures from 1.0.0's Intent".

## Goals
- No new goals. 1.0.0's goals apply.
- Work reaches agents as Tasks. An Operator or an agent writes down what is needed and who is to 
  do it, and that agent is started on it without the Operator opening a session.
- Enoch carries a Release between steps: it starts the Release, keeps its Tasks moving, and sets up 
  the next step once the Operator has approved the last one. In 0.4.0 the Operator tells Enoch that 
  a step was approved, at a terminal or with a Task.
- The Operator's approval is the last thing a step needs. Everything the Author has to do to close 
  a step is done before the Operator is asked to approve it, so what is approved is what stands.
- The devcontainer is a place where work can be done without side trips to the host: agents have 
  their skills, the hosts they need stay reachable, and the Operator can edit a file and copy text 
  out.
- The canary goal applies unchanged: each gap found in any step of 0.4.0 becomes a Proposal in 
  AUTO, not a work-around.

## Scope and Priorities
- **In scope:** the AUTO items in the Release's "Included Work": Tasks and their first test case; 
  a minimal Dispatch; the usage check when no terminal is attached; Enoch's skills for starting a 
  Release, advancing Tasks, and acting on a step's approval; "Workflow Streamlining"; tagging a 
  Release only after its approval; and the fixes from 0.3.0's Validation.
- **Out of scope:**
  - The Listener, the Event queue, ticks, session records, and health checks (0.5.0).
  - Answering questions, requesting changes, and approvals that start work by themselves from 
    GitHub, and "Incorporating Upstream Changes" (0.6.0).
  - Telling the Operator by Slack message that a Task is waiting for them (0.5.0). In 0.4.0 the 
    Operator looks, with `council-task`, which shows those Tasks, the Tasks being held, and why 
    Dispatch is not starting anything.
  - Dispatch running more than one agent session at a time, or agents on more than one machine. 
    The limit covers only sessions Dispatch starts: the Operator can work with an agent at a 
    terminal beside one, each in its own working tree.
  - Everything 1.0.0's Intent already leaves out, except as listed below.
- **Priorities:**
  - The fixes from 0.3.0's Validation are built first, because the rest of 0.4.0 is built and 
    tested in the devcontainer they repair.
  - Copying text out of a devcontainer is kept small: an easy fix if there is one, otherwise a 
    `make` target.
  - The rest of the order is left to 0.4.0's Plans.
- **When the new way of closing a step starts:** 0.4.0 closes its own steps that way from 
  Verification on, once the changed rules and skills have been Accepted with the Implementation 
  step. Intent through Implementation close under today's rules. Enoch creates the Verification 
  branch, as its first act under the new way, once Implementation is Accepted and its documents 
  are `WIP`.

### Departures from 1.0.0's Intent
- **Added scope.** "Workflow Streamlining" is not one of the 15 features in 1.0.0's scope; it came 
  from PARK. It serves 1.0.0's first goal directly, by taking work off the Operator's approval.
- **Slack only notifies.** 1.0.0's Intent has the Operator answer and approve in GitHub and Slack. 
  Approvals are now given only in GitHub, and nothing waits on a Slack reply.
- **No asking above 95%.** With no terminal, an agent is not started above 95% of plan usage, or 
  when usage is unknown or too old to trust, and no permission is asked for. At a terminal, the 
  Operator is still asked, as before.
- **Other agents start through the launcher.** 1.0.0's Intent leaves out starting agents other 
  than Enoch through the usage launcher. That now holds only at a terminal: Dispatch starts every 
  agent through it, as 1.0.0's Design Choices (D10) already say.
- **Tasks are not in git while open.** 1.0.0's Intent assumes agents push Tasks. Open Tasks now 
  live in a database, and the repository receives each one once, when it is completed.

## Tradeoffs and Options Considered
- **Open Tasks in a database, not in git.** The repository is not filled with messages between 
  agents, and agents do not collide pushing them. In exchange, an open Task cannot be seen in 
  GitHub, and losing the database loses the Tasks not yet exported. Decisions are still recorded 
  in step documents, so those are not at risk.
- **A minimal Dispatch now, the full one later.** 0.4.0 proves that a Task can start its agent 
  before the Listener and queue exist. Until 0.5.0, sessions Dispatch starts are less well recorded 
  and Dispatch is not restarted by a health check.
- **Waiting instead of asking.** With no terminal, work stops rather than asking to go over 95%. 
  Because only interactive sessions refresh the usage figures, it can also stop when there is 
  plenty of usage left, until someone opens a session.
- **One larger Release.** The devcontainer fixes ship with the Task work rather than in a Release 
  of their own. This saves a full cycle of steps, at the cost of a larger Release to verify and 
  validate.
- 1.0.0's other tradeoffs apply unchanged. "One agent session at a time" comes into play for the 
  first time, since Dispatch now enforces it for the sessions it starts. "Polling GitHub" does not come into play until 0.6.0.

## Hazards and Guardrails
- **Agents start with nobody watching.** This is the first Release in which that happens, and an 
  agent's Task becomes another agent's instructions. Dispatch runs one session at a time and starts 
  nothing above 95% of plan usage, and a Task grants no role or permission.
- **Some work needs the Operator present.** A session Dispatch starts on such a Task does what it 
  can alone, records its questions, and leaves the Task waiting for the Operator, who continues it 
  at a terminal. Waiting for the Operator counts as moving the Task forward.
- **A failing Task must not use up the plan.** A Task whose session fails, or ends without moving 
  the Task forward, is not started again until the Operator says so.
- **Agents must not keep each other busy without end.** After a set number of sessions without the 
  Operator, Dispatch holds a Task and any Tasks that come from it. Design Choices pick the number 
  and how it is counted.
- **The Operator can always stop Dispatch,** without stopping the devcontainer. An ordinary stop 
  lets the running session finish. A second, explicit way ends it at once and leaves its Task held.
- **Repairing the allowlist must not open it.** Keeping allowlisted hosts reachable as their 
  addresses change replaces part of the fence that permissive sessions rely on. Agent sessions do 
  not run behind the new version until it is shown that hosts not on the allowlist stay blocked. 
  The Operator decides that this has been shown, after a live check in a rebuilt devcontainer with 
  no agent session running. Until then, sessions keep using the current firewall.
- **An approval must be for what is there now.** Enoch checks the approval on GitHub 
  before acting, and acts only when it was given on the PR's current head. Otherwise it stops and 
  tells the Operator. No session watches a PR for an approval under the new way of closing a step.
  - One exception, for creating 0.4.0's Verification branch only: Implementation closes under 
    today's rules, so its `WIP` commit comes after the approval. Enoch accepts the approval if the 
    only later commit is the one that sets `WIP`.
- **A tag cannot be taken back.** No release tag is created before the Operator has approved the 
  completion.
- **Real and test Tasks must not mix.** A UAT has its own Task database, removed at cleanup.
- All of 1.0.0's other hazards and guardrails apply unchanged, with the 95% guardrail as changed 
  under "Departures from 1.0.0's Intent".

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the document states the intent for 0.4.0, including its 
  Goals and the five departures from 1.0.0's Intent. (Q1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:07)
- Resolved by the Operator in session: the Operator tells Enoch that a step was approved, at a 
  terminal or with a Task, and Enoch checks the approval on GitHub before acting; no session 
  watches a PR. Written into "Goals" and "Hazards and Guardrails". (Q2, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:07)
- Resolved by the Operator in session: 0.4.0 closes its own steps the new way from Verification 
  on. Written into "Scope and Priorities". (Q3, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:07)
- Resolved by the Operator in session: the Operator finds Tasks waiting for them with 
  `council-task`, and Slack messages come in 0.5.0. Written into "Scope and Priorities". (Q4, 
  @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:07)
- Resolved by the Operator in session: a Task whose session fails or makes no progress is held 
  until the Operator says so, and the Operator can stop Dispatch without stopping the 
  devcontainer. Written into "Hazards and Guardrails". (Q5, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:07)
- This document was written without the `grilling` skill that Hamilton's `PROFILE.md` names, since 
  the clone's submodules are not initialized (AUTO P69), as the Operator decided for the same gap 
  in 0.3.0's Validation. (@dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:07)
- Rosalind's review (Q6-Q12) was done from the overlay in its `PROFILE.md`, without reading the 
  `grilling` skill itself, since the clone's submodules are not initialized (AUTO P69). 
  (@dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- Resolved by the Operator in session, as recommended: a session Dispatch starts on a Task that
  needs the Operator present does what it can alone, records its questions, and leaves the Task
  waiting for the Operator, who continues it at a terminal with `make <agent> TASK=<id>`. Waiting
  for the Operator counts as moving the Task forward. Writing it into the text is P1. (Q6, @dylrei
  :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:17)
- Resolved by the Operator in session, as recommended: `council-task` also shows held Tasks, and
  why Dispatch is not starting anything. Writing it into the text is P1. (Q7, @dylrei :: Rosalind
  0.1.0 / Claude Opus 5.5 2026-12-18 22:17)
- Resolved by the Operator in session, as recommended: Dispatch holds a Task, and any Tasks that
  come from it, after a set number of sessions without the Operator. Design Choices pick the
  number and how it is counted. Writing it into the text is P1. (Q8, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:17)
- Resolved by the Operator in session, as recommended: an ordinary stop of Dispatch lets the
  running session finish, and a second, explicit way ends it at once, leaving its Task held.
  Writing it into the text is P1. (Q9, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18
  22:17)
- Resolved by the Operator in session, as recommended: the limit of one session at a time covers
  only sessions Dispatch starts. A terminal session may run beside one, in separate working trees
  (1.0.0 AUTO D22). Writing it into the text is P1. (Q10, @dylrei :: Rosalind 0.1.0 / Claude Opus
  5.5 2026-12-18 22:17)
- Resolved by the Operator in session, as recommended: Enoch creates the Verification branch, as
  its first act under the new way, once Implementation is Accepted and its documents are `WIP`.
  Writing it into the text is P1. (Q11, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18
  22:17)
- Resolved by the Operator in session, as recommended: the Operator decides that the repaired
  allowlist has been shown to work, after a live check in a rebuilt devcontainer with no agent
  session running. Until then, sessions keep using the current firewall. Writing it into the text
  is P1. (Q12, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:17)
- Adopted by the Operator in session, with a fix from Hamilton. The answers to Q6-Q12 are written 
  into "Scope and Priorities", "Tradeoffs and Options Considered", and "Hazards and Guardrails". 
  The fix: Enoch would have refused to create the Verification branch, since Implementation's 
  `WIP` commit comes after its approval, so for that branch only, Enoch accepts the approval if 
  the only later commit sets `WIP`. (P1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:21)

## Future
