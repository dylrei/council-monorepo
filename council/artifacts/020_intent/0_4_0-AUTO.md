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
    Operator looks, with `council-task`, which shows those Tasks.
  - Running more than one agent session at a time, or agents on more than one machine.
  - Everything 1.0.0's Intent already leaves out, except as listed below.
- **Priorities:**
  - The fixes from 0.3.0's Validation are built first, because the rest of 0.4.0 is built and 
    tested in the devcontainer they repair.
  - Copying text out of a devcontainer is kept small: an easy fix if there is one, otherwise a 
    `make` target.
  - The rest of the order is left to 0.4.0's Plans.
- **When the new way of closing a step starts:** 0.4.0 closes its own steps that way from 
  Verification on, once the changed rules and skills have been Accepted with the Implementation 
  step. Intent through Implementation close under today's rules.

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
  first time, since Dispatch now enforces it. "Polling GitHub" does not come into play until 0.6.0.

## Hazards and Guardrails
- **Agents start with nobody watching.** This is the first Release in which that happens, and an 
  agent's Task becomes another agent's instructions. One session runs at a time, nothing starts 
  above 95% of plan usage, and a Task grants no role or permission.
- **A failing Task must not use up the plan.** A Task whose session fails, or ends without moving 
  the Task forward, is not started again until the Operator says so. The Operator can stop Dispatch 
  at any time without stopping the devcontainer.
- **Repairing the allowlist must not open it.** Keeping allowlisted hosts reachable as their 
  addresses change replaces part of the fence that permissive sessions rely on. Agent sessions do 
  not run behind the new version until it is shown that hosts not on the allowlist stay blocked.
- **An approval must be for what is there now.** Enoch checks the approval on GitHub 
  before acting, and acts only when it was given on the PR's current head. Otherwise it stops and 
  tells the Operator. No session watches a PR for an approval under the new way of closing a step.
- **A tag cannot be taken back.** No release tag is created before the Operator has approved the 
  completion.
- **Real and test Tasks must not mix.** A UAT has its own Task database, removed at cleanup.
- All of 1.0.0's other hazards and guardrails apply unchanged, with the 95% guardrail as changed 
  under "Departures from 1.0.0's Intent".

## Open Questions
- **Q6** [USE-CASE] "Goals" has an agent started on its Task without the Operator opening a session, 
  but some step work needs the Operator present (e.g. walking through a UAT Script, or settling an 
  Intent). What should a session Dispatch starts do with such a Task? Recommended: it does what it 
  can alone, records its questions, and leaves the Task waiting for the Operator, who continues it 
  at a terminal with `make <agent> TASK=<id>`. Waiting for the Operator counts as moving the Task 
  forward, so the Task is not held as failed. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- **Q7** [DOWNSTREAM] In 0.4.0 nothing tells the Operator that a Task is held after a failed session, 
  or that Dispatch is waiting on usage: the Release only has Dispatch show the usage reason in its 
  output. Should `council-task` also show held Tasks, and why Dispatch is not starting anything, so 
  the Operator has one place to look? Recommended: yes. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- **Q8** [UNEXPECTED] The guardrail on failing Tasks does not cover Tasks that keep succeeding: two 
  agents can answer each other's questions, or create Tasks for each other, until usage reaches 
  95%, with nobody watching. Should there be a limit? Recommended: yes, Dispatch holds a Task, and 
  any Tasks that come from it, after a set number of sessions without the Operator. Design Choices 
  pick the number and how it is counted. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- **Q9** [CLARIFY] "The Operator can stop Dispatch at any time": does stopping it also end the session 
  it is running, or only prevent new ones? Recommended: the Operator can do either. An ordinary stop 
  lets the running session finish, and a second, explicit way ends it at once, leaving its Task 
  held. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- **Q10** [CLARIFY] "One session runs at a time": does a session the Operator opens at a terminal 
  count? If it does, Dispatch does nothing while a terminal is open; if it does not, two agents can 
  work at once, which "Out of scope" excludes. Recommended: the limit covers only sessions Dispatch 
  starts, and a terminal session may run beside one, in separate working trees (1.0.0 AUTO D22). 
  "Out of scope" would then say so. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- **Q11** [DOWNSTREAM] 0.4.0 closes its steps the new way "from Verification on", but the text does 
  not say who creates the Verification branch, which falls between the two ways: today a 
  Verification reviewer does, and under the new way Enoch does. Recommended: Enoch creates it, as 
  its first act under the new way, once Implementation is Accepted and its documents are `WIP`. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)
- **Q12** [UPSTREAM] Agent sessions wait for the repaired allowlist "until it is shown" that other 
  hosts stay blocked. Who decides that it has been shown, given that the repair is used to build the 
  rest of 0.4.0, before Implementation is approved? Recommended: the Operator does, after a live 
  check in a rebuilt devcontainer with no agent session running. Until then, sessions keep using the 
  current firewall. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:12)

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

## Future
