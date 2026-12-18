---
name: 0_4_0-AUTO
status: REVIEW
project: AUTO
release: 0.4.0
description: >-
  Design Choices for AUTO in Release 0.4.0, the third minor Release of 1.0.0
---
# Design Choices for AUTO in 0.4.0

## Context
Responds to the Accepted Intent `020_intent/0_4_0-AUTO.md`: work reaches agents as Tasks, a minimal 
Dispatch starts them, Enoch carries a Release between steps, the Operator's approval is the last 
thing a step needs, and the devcontainer needs no side trips to the host. As a canary, each gap 
found becomes a Proposal in AUTO.

This document refers to the Accepted Design Choices for AUTO in 1.0.0 
(`030_design_choices/1_0_0-AUTO.md`), and to 0.3.0's 
(`council/releases/released/0.3.0/030_design_choices-0_3_0-AUTO.md`), for whatever does not change 
(`METHODOLOGY.md` "Intent"). A decision of another Release is named with that Release; a bare 
`D<n>` is one of this document's.

### Evaluation of the 1.0.0 and 0.3.0 Design Choices
 - **Apply as they are:** 1.0.0 AUTO D2 (Python in this repository), D10 (every Dispatch session 
   goes through the launcher), D12 (no permission prompts in devcontainers), D13, D14, and D30 
   (devcontainer files, credentials, and clones), D17 (UAT mode comes from the branch name), D18 
   (Enoch keeps no state of its own), D24 (one skill per procedure), and D25 (the `TASK=` prompt at 
   a terminal). 0.3.0 AUTO D1, D2, D4-D8, D10-D12, and D14.
 - **Apply in part:** 1.0.0 AUTO D3, only that Dispatch runs in the stack's devcontainer and no 
   container gets the Docker socket; the Listener comes in 0.5.0. 0.3.0 AUTO D9: 0.4.0's UAT is the 
   first to run in the staging devcontainer; the exception was 0.3.0's only.
 - **Changed here:** 1.0.0 AUTO D9 (D3), D11 (D2), D15 and D19 (D1), D22 (D8), and D29 (D13); 
   0.3.0 AUTO D3, only when hosts are resolved (D6).
 - **Replaced by rule:** 1.0.0 AUTO D1, as in 0.2.0 and 0.3.0: 0.4.0 has this document.
 - **Do not come into play:** 1.0.0 AUTO D4-D6, D8, D16, D20, D21, D23, D26-D28, and D31-D33 (the 
   Event queue, the Listener, ticks, session records, health checks, and GitHub interaction, in 
   0.5.0 and 0.6.0). 0.3.0 AUTO D13 (0.3.0's own UAT).

## Decisions
### D1: Open Tasks live in one SQLite database behind `council-task`
- **Decision:** Open Tasks MUST be kept in one SQLite database on a Docker volume that every 
  devcontainer mounts. Only `council-task`'s module MAY read or write it; Dispatch MUST use that 
  module too, not SQL of its own. A Task MUST get its `<agent-code>-T<serial>` name when it is 
  created. A UAT MUST use a database of its own, removed at cleanup.
- **Options considered:** Task files moved between branches, found with `git ls-tree` (1.0.0 AUTO 
  D15, D19); a database behind one command.
- **Rationale:** AUTO P77: messages between agents cause no commits, and agents do not collide 
  pushing them. One module at the seam lets the store be replaced without changing how agents work.
- **Consequences:** Replaces the SHA-256 identifier, the rename on review, and the `git ls-tree` 
  discovery. Losing the volume loses Tasks not yet exported. Easy to reverse behind the module.

### D2: With no terminal, the launcher starts nothing and says why
- **Decision:** With no terminal, the launcher MUST start nothing above 95% of plan usage, or when 
  the cache is missing, unreadable, or more than 5 hours old by its `written_at`. It MUST exit with 
  a status reserved for "not started", with the reason and when it can next change. Dispatch MUST 
  NOT count that as a failed session. At a terminal, the launcher is unchanged.
- **Options considered:** Ask once in Slack (1.0.0 AUTO D11); start nothing and wait.
- **Rationale:** AUTO P67 and P74, and Release 0.4.0's Q1. Nothing waits on a Slack reply.
- **Consequences:** Only interactive sessions refresh the cache (0.3.0 LC6), so Dispatch can stop 
  with plenty of usage left until someone opens a session.

### D3: A step's approval starts only Enoch
- **Decision:** The step's Author MUST do all closing work (`WIP`, the working-copy summary, the 
  Task export, commit and push) before the Operator approves the PR. After the approval, only Enoch 
  acts: it MUST check that the approval was given on the PR's current head, and create the next 
  step's branch from that commit. No session watches a PR.
- **Options considered:** The Author sets `WIP` after the approval, then Enoch runs (1.0.0 AUTO D9); 
  the Author closes first.
- **Rationale:** "Workflow Streamlining": what is approved is what stands.
- **Consequences:** Applies to 0.4.0's own steps from Verification on, with the Intent's one 
  exception for creating the Verification branch. 0.6.0 automates it.

### D4: `make complete-release` makes only the completion commit
- **Decision:** `make complete-release` MUST NOT create a tag on any branch. Enoch MUST create and 
  push the tag only after the `rc` PR is approved on the completion commit. In the UAT form, Enoch 
  logs the `git tag` command instead.
- **Options considered:** Commit and tag together; commit only.
- **Rationale:** AUTO P74: a tag cannot be taken back.
- **Consequences:** The completion's restore code no longer deals with a tag. 0.4.0's own tag is the 
  first made this way.

### D5: Devcontainer fixes that need no further choice
- **Decision:**
  - The entrypoint MUST initialize the clone's submodules at their pinned commits, as `council`, 
    on first clone and on reuse. A failure MUST be reported and MUST NOT stop the container.
  - `COUNCIL_USAGE_CACHE=<path> make enoch` MUST pass that path into the devcontainer for that one 
    command (AUTO P73).
  - Every `make` target that needs `docker` MUST first check for it, and MUST show an error from 
    `docker compose ps` (AUTO P75).
  - The image MUST include `vim` (AUTO P78).
- **Options considered:** For submodules, stop the container on failure, as the firewall does.
- **Rationale:** The rest is set by AUTO "Devcontainer". Missing skills are visible and repairable 
  in a running container; a stopped one is neither.
- **Consequences:** Easy to reverse.

### D6: A root process keeps allowlisted hosts reachable through `/etc/hosts`
- **Decision:** A root process in the devcontainer MUST re-resolve every allowlisted host every 30 
  seconds. It MUST add new addresses to the firewall's set first, and only then write them to 
  `/etc/hosts`. Addresses no longer in use MUST expire after an hour. Hosts stay exact, with no 
  wildcards. If the process fails, the firewall's rules MUST stay in place.
- **Options considered:** This; re-resolving into the firewall alone; `dnsmasq` filling the set; an 
  allowlisting proxy.
- **Rationale:** `slack.com` was seen to change to entirely different addresses within 75 seconds. 
  Re-resolving alone leaves gaps; here programs only get addresses that are already open. `dnsmasq` 
  also admits subdomains, and a proxy needs every tool configured for it.
- **Consequences:** Changes 0.3.0 AUTO D3's "resolved when the container starts"; its other rules 
  stand. Hosts that share an address with an allowlisted one stay reachable, as today. Agent sessions 
  MUST NOT run behind it until the Operator decides, after the Intent's live check, that it works.

### D7: `make copy` puts copied text on the host's clipboard
- **Decision:** `make copy INDEX=<n>`, run on the host, MUST put the text `/copy` last saved in that 
  devcontainer on the host's clipboard.
- **Options considered:** A `make` target; relying on the terminal's support for OSC 52.
- **Rationale:** It works in any terminal, and AUTO P79 asks for a small fix.
- **Consequences:** One command per paste. Where `/copy` saves its text is Claude Code's choice and 
  can change with its pinned version.

### D8: Each Task Dispatch runs has its own clone
- **Decision:** Dispatch MUST run a Task's sessions in a local clone made for that Task, apart from 
  the main checkout, on the Task's `branch` and pushing to `origin`. It MUST remove the clone only 
  when it is clean and fully pushed; otherwise it MUST keep it, hold the Task, and show its path.
- **Options considered:** A git worktree per session (1.0.0 AUTO D22); a clone per Task.
- **Rationale:** Git refuses a second worktree on a branch the main checkout has checked out, the 
  usual case while the Operator works on the same step.
- **Consequences:** Replaces 1.0.0 AUTO D22. Two sessions can still push to one branch; the second 
  push is rejected and reported.

### D9: An open Task waits for exactly one thing
- **Decision:** Every open Task MUST wait for exactly one of: its author, its owner, the Operator, 
  or other named Tasks to be completed. A session moved its Task forward only if, when it ends, the 
  Task is `COMPLETED` or waits for something other than that agent. Otherwise, or if the session 
  fails, Dispatch MUST hold the Task until the Operator releases it.
- **Options considered:** This; counting any change to the Task as progress.
- **Rationale:** Dispatch can decide it without judging the work, and a Task still waiting for the 
  same agent would otherwise start again at once.
- **Consequences:** Work too large for one session is held partway, so Tasks should be sized to one 
  session.

### D10: Dispatch holds a Task family after 8 sessions without the Operator
- **Decision:** Dispatch MUST count the sessions it starts across a Task family, and hold the whole 
  family at 8 (configurable). Any Operator act on a Task in the family (creating, answering, 
  releasing, or continuing it at a terminal) MUST set the count to 0.
- **Options considered:** Counting per family; counting per Task.
- **Rationale:** Agents that keep creating Tasks for each other would never reach a per-Task limit.
- **Consequences:** Easy to change the number.

### D11: `council-task` takes the actor from the session's environment
- **Decision:** `make <agent>` and Dispatch MUST set the agent's name in the session's environment, 
  and `council-task` MUST record it as the actor. In a terminal session, an agent MAY record the 
  Operator's words with `--operator @<handle>`. In a session Dispatch started, `council-task` MUST 
  refuse every Operator act.
- **Options considered:** This; separate users or credentials for Operator acts.
- **Rationale:** Holds and limits mean nothing if an unattended session can lift them.
- **Consequences:** Guards against mistakes, not a determined agent: both run as the same user.

### D12: Dispatch always runs, behind a switch that persists
- **Decision:** The Dispatch process MUST run whenever its devcontainer does, and start sessions only 
  while its switch is on. The switch is kept in the Task database, starts off, and survives 
  restarts. `make dispatch-on` turns it on; `make dispatch-off` turns it off and lets the running 
  session finish; `make dispatch-off NOW=1` also ends that session and holds its Task.
- **Options considered:** A persistent switch; starting and stopping the process.
- **Rationale:** A container restart never restarts work the Operator stopped.
- **Consequences:** Dispatch can report why it is idle even when it is off.

### D13: One Dispatch per Task database
- **Decision:** A lock beside the Task database MUST let only one Dispatch use it. Only devcontainer 
  0 and the staging devcontainer run Dispatch, each on its own database. The Operator turns the real 
  one off (D12) during a UAT.
- **Options considered:** This; refusing to start a second stack (1.0.0 AUTO D29).
- **Rationale:** 1.0.0 AUTO D29 protects the one Listener, which 0.4.0 does not have.
- **Consequences:** Departs from 1.0.0 AUTO D29 until 0.5.0 adds the Listener.

### D14: Enoch signals acceptance of a step's work
- **Decision:** Enoch MAY signal acceptance only when every reviewer's Task for the step is 
  `COMPLETED`, no document of the step has an Open Question or Proposal, and `make check` and `make 
  test` pass. An Operator MAY signal it at any time.
- **Options considered:** Operator only; Operator or Enoch.
- **Rationale:** The Operator's approval of the PR is still required, and is then their one act at 
  the end of a step.
- **Consequences:** Operators still answer every question before acceptance.

### D15: Approvals are checked by code
- **Decision:** One command MUST check approvals for both steps and completions. It MUST succeed only 
  when an approver's latest review approves the PR's current head, and MUST print that commit.
- **Options considered:** A command; instructions in each skill.
- **Rationale:** A wrong answer creates a branch or a tag, and a tag cannot be taken back.
- **Consequences:** The Intent's one exception, for 0.4.0's Verification branch, is checked by Enoch 
  by hand and is not built in.

## Hazards and Guardrails
To be completed when the Open Questions are settled.

## Terms
- **Waits for:** what an open Task needs next: its author, its owner, the Operator, or other Tasks 
  (D9).
- **Held:** a Task Dispatch will not start until the Operator releases it (D9, D10).
- **Task family:** a Task and every Task created from it, directly or not (D10).
- **Operator act:** a change to a Task made by, or recorded for, an Operator (D11).

## Prototypes
- None run. A firewall prototype needs Docker and root, which a devcontainer session has neither of; 
  the Intent already requires a live check of it by the Operator.

## Open Questions
- **Q11** [DOWNSTREAM] How does Enoch lay out a step's Tasks? Recommended: three at once: the
  Author writes the documents; each reviewer reviews them, waiting on the first; and Enoch checks
  for acceptance (D14), waiting on the reviews. If the conditions hold, Enoch creates the Author's
  closing Task; if not, a Task for what is missing. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18
  22:36)
- **Q12** [UPSTREAM] How does the Operator tell Enoch that a PR is approved? Recommended: the
  Author's closing work creates a Task for Enoch, "act on the approval of PR #<n>", that waits for
  the Operator. After approving on GitHub, the Operator answers it with one command, and Dispatch
  starts Enoch, which checks the approval (D15). (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18
  22:36)
- **Q13** [UNEXPECTED] How long may a Dispatch session run? A hung one would block all the others.
  Recommended: 4 hours, configurable; then Dispatch ends it and holds its Task. (Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:36)
- **Q14** [USE-CASE] How is `council-task` used from the host? Recommended: `scripts/council-task`
  runs it in devcontainer 0 when there is no Task database, and Enoch's and Jefferson's host
  settings let that one script run outside Claude Code's sandbox, as `make remove` does (0.3.0
  AUTO D14). (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- **Q15** [UNEXPECTED] What stops Dispatch and a terminal session from working on the same Task?
  Recommended: each session claims its Task until it ends. `make <agent> TASK=<id>` refuses a Task
  that is already claimed, and Dispatch skips one. A claim left by a crash or a restart is cleared
  and its Task held. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- **Q16** [DOWNSTREAM] What is kept of a Dispatch session's output before 0.5.0's session records?
  Recommended: one log file per session beside the Task database, whose path `council-task show`
  gives, deleted after 14 days. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- **Q17** [CLARIFY] Which Task does Dispatch start first, and what do a Task's `reviewers` do?
  Recommended: the one that has waited longest. `reviewers` is a record only; a reviewer's work is
  always a Task of its own. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- **Q18** [DOWNSTREAM] Which skills are added and removed? Recommended: add `agent-tasking` (every
  agent), `closing-a-step` (Authors), and `start-release`, `advancing-tasks`, and
  `approving-a-step` (Enoch); remove `start-step` and `commit-and-push` "Watching for Approval".
  The changed text says it applies from 0.4.0's Verification on, since Implementation closes under
  the old rules. (Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)

## Proposals

## Discussion
- Resolved by the Operator in session, as recommended: the `/etc/hosts` approach. Written into D6.
  (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: `make copy`; the terminal in use was not
  named, and the target does not depend on it. Written into D7. (Q2, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: a clone per Task. Written into D8. (Q3,
  @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: what a Task waits for, and when it moved
  forward. Written into D9. (Q4, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: 8 sessions, counted per family. Written
  into D10. (Q5, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: the actor comes from the environment, and
  Dispatch sessions cannot act as the Operator. Written into D11. (Q6, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: a persistent switch that starts off.
  Written into D12. (Q7, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: one Dispatch per Task database. Written
  into D13. (Q8, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: Enoch may signal acceptance. Written into
  D14. (Q9, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)
- Resolved by the Operator in session, as recommended: one command checks approvals. Written into
  D15. (Q10, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:36)

## Future
