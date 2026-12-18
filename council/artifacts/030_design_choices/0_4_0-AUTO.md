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
   a terminal). 0.3.0 AUTO D1, D2, D4-D8, and D10-D12.
 - **Apply in part:** 1.0.0 AUTO D3, only that Dispatch runs in the stack's devcontainer and no 
   container gets the Docker socket; the Listener comes in 0.5.0. 0.3.0 AUTO D9: 0.4.0's UAT is the 
   first to run in the staging devcontainer; the exception was 0.3.0's only.
 - **Changed here:** 1.0.0 AUTO D9 (D3), D11 (D2), D15 and D19 (D1), D22 (D8), and D29 (D13); 
   1.0.0 AUTO D7 and 0.3.0 AUTO D3, only when and how allowlisted hosts are resolved (D6); 0.3.0 
   AUTO D14, in what `make remove` removes (D1) and what host sessions may run and edit (D19, D24).
 - **Replaced by rule:** 1.0.0 AUTO D1, as in 0.2.0 and 0.3.0: 0.4.0 has this document.
 - **Do not come into play:** 1.0.0 AUTO D4-D6, D8, D16, D20, D21, D23, D26-D28, and D31-D33 (the 
   Event queue, the Listener, ticks, session records, health checks, and GitHub interaction, in 
   0.5.0 and 0.6.0). 0.3.0 AUTO D13 (0.3.0's own UAT).

## Decisions
### D1: Open Tasks live in one SQLite database behind `council-task`
- **Decision:** Open Tasks MUST be kept in one SQLite database on a Docker volume that every
  devcontainer mounts. Only `council-task`'s module MAY read or write it; Dispatch MUST use that
  module too, not SQL of its own. A Task MUST get its `<agent-code>-T<serial>` name when it is
  created. A UAT MUST use a database of its own; `make remove INDEX=99` MUST remove it and its
  session logs (D21). `council-task` and Dispatch MUST be installed in the devcontainer image, and
  sessions MUST NOT run them from a clone.
- **Options considered:** Task files moved between branches, found with `git ls-tree` (1.0.0 AUTO 
  D15, D19); a database behind one command. For the code: the image; each clone's own version.
- **Rationale:** AUTO P77: messages between agents cause no commits, and agents do not collide 
  pushing them. One module at the seam lets the store be replaced without changing how agents work. 
  Clones are on different branches, and several versions of the code on one database would conflict.
- **Consequences:** An update to either is an image rebuild. Replaces the SHA-256 identifier, the
  rename on review, and the `git ls-tree` discovery. Losing the volume loses Tasks not yet
  exported. Easy to reverse behind the module.
- **Boundaries:** refines 0.3.0 AUTO D14 (`make remove` removed only the clone volume).

### D2: With no terminal, the launcher starts nothing and says why
- **Decision:** With no terminal, the launcher MUST start nothing above 95% of plan usage, or when 
  the cache is missing, unreadable, or more than 5 hours old by its `written_at`. It MUST exit with 
  a status reserved for "not started", with the reason and when it can next change. Dispatch MUST 
  NOT count that as a failed session. At a terminal, the launcher is unchanged.
- **Options considered:** Ask once in Slack (1.0.0 AUTO D11); start nothing and wait.
- **Rationale:** AUTO P67 and P74, and Release 0.4.0's Q1. Nothing waits on a Slack reply.
- **Consequences:** Only interactive sessions refresh the cache (0.3.0 LC6), so Dispatch can stop 
  with plenty of usage left until someone opens a session.
- **Boundaries:** AUTO no longer asks the Operator with INTR's `post` and `await` ("AUTO / INTR", 
  which names 1.0.0 AUTO D11; `BOUNDARIES.md` is updated when this document is Accepted).

### D3: A step's approval starts only Enoch
- **Decision:** The step's Author MUST do all closing work (`WIP`, the working-copy summary, the 
  Task export, commit and push) before the Operator approves the PR. After the approval, only Enoch 
  acts: it MUST check that the approval was given on the PR's current head, and create the next 
  step's branch from that commit. No session watches a PR. In Implementation, the Author's closing 
  work MUST include checking that every feature is built and recording it in the working copy, and 
  after the approval Enoch MUST create the release-candidate tag on the approved commit.
- **Options considered:** The Author sets `WIP` after the approval, then Enoch runs (1.0.0 AUTO D9); 
  the Author closes first.
- **Rationale:** "Workflow Streamlining": what is approved is what stands.
- **Consequences:** Applies to 0.4.0's own steps from Verification on, with the Intent's one 
  exception for creating the Verification branch; 0.4.0's Implementation follows today's rules, 
  release-candidate tag included. `make-release` and `METHODOLOGY.md` change to match. 0.6.0 
  automates the start of Enoch.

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
  `/etc/hosts`. Addresses no longer in use MUST expire after an hour, but only after a successful 
  re-resolve, and never a host's last known ones. Hosts stay exact, with no wildcards. The process 
  MUST be restarted when it stops, with the firewall's rules left in place, and every failure MUST 
  go to the container's log.
- **Options considered:** This; re-resolving into the firewall alone; `dnsmasq` filling the set; an 
  allowlisting proxy.
- **Rationale:** `slack.com` was seen to change to entirely different addresses within 75 seconds. 
  Re-resolving alone leaves gaps; here programs only get addresses that are already open. `dnsmasq` 
  also admits subdomains, and a proxy needs every tool configured for it. 
  Without the expiry rule, a stopped process could close every host.
- **Consequences:** Changes 0.3.0 AUTO D3's "resolved when the container starts"; its other rules
  stand. Hosts that share an address with an allowlisted one stay reachable, as today. Agent
  sessions MUST NOT run behind it until the Operator decides, after the Intent's live check, that
  it works.

### D7: `make copy` puts copied text on the host's clipboard
- **Decision:** `make copy INDEX=<n>`, run on the host, MUST put the text `/copy` last saved in that 
  devcontainer on the host's clipboard.
- **Options considered:** A `make` target; relying on the terminal's support for OSC 52.
- **Rationale:** It works in any terminal, and AUTO P79 asks for a small fix.
- **Consequences:** One command per paste. Where `/copy` saves its text is Claude Code's choice and 
  can change with its pinned version.

### D8: Each Task has its own clone
- **Decision:** Every session on a Task, started by Dispatch or by `make <agent> TASK=<id>`, MUST
  run in a local clone made for that Task, apart from the main checkout, on the Task's `branch` and
  pushing to `origin`. The clones MUST be kept on a volume. When a session ends, its clone MUST be
  removed only if it is clean and fully pushed; otherwise it MUST be kept and the Task held, with
  its path shown, and a released Task MUST continue in it. Each clone MUST get its submodules at
  their pinned commits; if that fails, Dispatch MUST start nothing and hold the Task. `make <agent>
  LOCAL=1 TASK=<id>` MUST be refused, naming the command without `LOCAL=1`.
- **Options considered:** A git worktree per session (1.0.0 AUTO D22); a clone per Task.
- **Rationale:** Git refuses a second worktree on a branch the main checkout has checked out, the 
  usual case while the Operator works on the same step. Held work is in the clone, so whoever 
  continues the Task has to work there. A session without its external skills would do the work 
  wrongly with nobody watching.
- **Consequences:** Replaces 1.0.0 AUTO D22, also for terminal sessions on a Task; those without
  one still use the main checkout. Unpushed work survives a rebuilt container. Two sessions can
  still push to one branch; the second push is rejected and reported.

### D9: An open Task waits for exactly one thing
- **Decision:** Every open Task MUST wait for exactly one of: its author, its owner, the Operator,
  or other named Tasks to be completed. A session moved its Task forward only if, when it ends, the
  Task is `COMPLETED` or waits for something other than that agent. Otherwise, or if the session
  fails, the Task MUST be held until the Operator releases it, whether Dispatch or the Operator
  started the session. `council-task` MUST refuse a wait that would make Tasks wait for each other
  in a circle.
- **Options considered:** This; counting any change to the Task as progress.
- **Rationale:** Dispatch can decide it without judging the work, and a Task still waiting for the 
  same agent would otherwise start again at once, taking over work the Operator just left.
- **Consequences:** Work too large for one session is held partway, so Tasks have to be sized to one 
  session (D16).

### D10: Dispatch holds a Task family after 8 sessions without the Operator
- **Decision:** Dispatch MUST count the sessions it starts across a Task family, and hold the whole 
  family at 8 (configurable). Any Operator act on a Task in the family (creating, answering, 
  releasing, or continuing it at a terminal) MUST set the count to 0.
- **Options considered:** Counting per family; counting per Task.
- **Rationale:** Agents that keep creating Tasks for each other would never reach a per-Task limit.
- **Consequences:** Easy to change the number.

### D11: `council-task` takes the actor from the session's environment
- **Decision:** `make <agent>` and Dispatch MUST set the agent's name in the session's environment, 
  and `council-task` MUST record it as the actor. With no agent's name set, the actor is the 
  Operator, and no flag is required: the act is recorded as the one Operator listed in 
  `council/slack.yaml`. In a terminal session, an agent MAY record the Operator's words with 
  `--operator @<handle>`. In a session Dispatch started, `council-task` MUST 
  refuse every Operator act.
- **Options considered:** This; `--operator` required for every Operator act; separate users or 
  credentials for Operator acts.
- **Rationale:** Holds and limits mean nothing if an unattended session can lift them.
- **Consequences:** Guards against mistakes, not a determined agent: both run as the same user. 
  Naming the Operator this way works only while `council/slack.yaml` lists one; a second needs a new 
  choice.

### D12: Dispatch always runs, behind a switch that persists
- **Decision:** The Dispatch process MUST run whenever its devcontainer does, and start sessions
  only while its switch is on. The switch is kept in the Task database, starts off, and survives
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
- **Decision:** One command MUST check approvals, told whether it is checking a step or a
  completion, and MUST succeed only when every condition of that one holds. It then prints the
  approved commit, and otherwise says what failed.
  - **Both:** an approver's latest review approves the PR's current head.
  - **Step:** the approver is the one `council/ROLES.md` names for that step.
  - **Completion:** the approver is listed in `council/slack.yaml`, CI passed, and the approval came 
    after Enoch's comment saying what it authorizes (`release-approval`).
- **Options considered:** A command; instructions in each skill.
- **Rationale:** A wrong answer creates a branch or a tag, and a tag cannot be taken back.
- **Consequences:** The Intent's one exception, for 0.4.0's Verification branch, is checked by
  Enoch by hand and is not built in. Operator Handles are matched to GitHub logins by name until
  0.6.0 adds the login map (1.0.0 AUTO D27).

### D16: Enoch creates a step's Tasks together
- **Decision:** When a step starts, Enoch MUST create a Task for the Author to write the step's 
  documents, one for each reviewer, waiting on the Author's, and one for Enoch, waiting on the 
  reviewers', to check for acceptance (D14). If the conditions hold, Enoch creates the Author's 
  closing Task. If not, Enoch creates Tasks for what is missing, and its own Task stays open, waits 
  for them, and checks again, until they hold. In a step with no Author, Enoch does the Author's 
  closing work. In Implementation, Enoch MUST instead create one Author Task per ticket in the 
  Plans, each waiting for the tickets that block it, then one for the final review, which the 
  reviewers' Tasks wait for.
- **Options considered:** All together, waiting on each other; one at a time, as each is completed.
- **Rationale:** The step moves between agents without an Enoch session at every turn. An 
  Implementation of many tickets does not fit one session (D18).
- **Consequences:** Depends on Tasks that wait for Tasks (D9). A step's Tasks are one family, so the 
  Operator looks in on a long Implementation every 8 sessions (D10).

### D17: The Operator's word that a PR is approved is an answer to a Task
- **Decision:** The Author's closing work MUST create a Task for Enoch to act on the approval of the 
  step's PR, waiting for the Operator. After approving on GitHub, the Operator answers it, and 
  Dispatch starts Enoch, which MUST run the approval check (D15) before acting. The Operator answers 
  the same Task after requesting changes:
  - If the PR's latest review requests changes, Enoch sets the step's documents to `REVIEW` and 
    creates the step's Tasks again (D16).
  - If the check fails, Enoch says why on the Task, which waits for the Operator again.

  Validation's closing work MUST NOT create this Task. The Operator starts Enoch at a terminal for the 
  completion, and tells it there when the `rc` PR is approved.
- **Options considered:** A prepared Task; the Operator writing a Task or starting Enoch each time.
- **Rationale:** One command, with the PR already named. `council-task` also shows the Operator 
  which approvals are awaited. The completion stops while any Task of the Release is open, so a Task 
  that started it would block it.
- **Consequences:** Telling Enoch at a terminal still works. 0.6.0 replaces the answer with an 
  Event.

### D18: A Dispatch session runs for at most 4 hours
- **Decision:** Dispatch MUST end a session after 4 hours (configurable) and hold its Task.
- **Options considered:** A time limit; none.
- **Rationale:** With one session at a time, a hung session would block every other Task.
- **Consequences:** Unpushed work stays in the Task's clone (D8).

### D19: On the host, `scripts/council-task` runs in the devcontainer
- **Decision:** Where there is no Task database, `scripts/council-task` MUST run the command in
  running devcontainer `INDEX` (default 0), and MUST stop, naming `make start`, if it is not
  running. `.claude/enoch-settings.json` and `.claude/jefferson-settings.json` MUST let that one
  script run outside Claude Code's sandbox.
- **Options considered:** One script allowed; no Tasks from host sessions.
- **Rationale:** Follows 0.3.0 AUTO D14: one command reaches Docker, and no other.
- **Consequences:** Whoever can change the script can run anything outside the sandbox, which D24 
  guards against.
- **Boundaries:** refines 0.3.0 AUTO D14.

### D20: A session claims its Task
- **Decision:** A session started on a Task, by Dispatch or by `make <agent> TASK=<id>`, MUST claim 
  it until the session ends. `make <agent> TASK=<id>` MUST refuse a claimed Task, and Dispatch MUST 
  skip one. A claim left by a crash or a restart MUST be cleared and its Task held.
- **Options considered:** Claims; relying on the Operator to avoid overlap.
- **Rationale:** Two sessions on one Task would do its work twice.
- **Consequences:** An agent told about a Task in a session started without `TASK=` claims nothing. 
  A terminal session that ends normally is judged as D9 says.

### D21: Each Dispatch session leaves one log file
- **Decision:** Dispatch MUST write the output of each session it starts to one file beside the
  Task database, delete it after 14 days, and have `council-task show` give its path.
- **Options considered:** A log file; nothing until 0.5.0's session records (1.0.0 AUTO D21).
- **Rationale:** The Operator has to see why a Task was held before releasing it.
- **Consequences:** 0.5.0 replaces or extends it.

### D22: The Task that has waited longest starts first
- **Decision:** Dispatch MUST start the Task that has waited longest for an agent. A Task's 
  `reviewers` is a record only and MUST NOT start a session: a reviewer's work is its own Task.
- **Options considered:** Oldest first; a priority on each Task.
- **Rationale:** Nothing waits forever, and every session has exactly one Task and one agent.
- **Consequences:** Urgent work is started at a terminal. A priority can be added later.

### D23: Skills added and removed
- **Decision:** 0.4.0 MUST add `agent-tasking` (every agent), `closing-a-step` (Authors), and
  `start-release`, `advancing-tasks`, and `approving-a-step` (Enoch). It MUST remove `start-step`
  and `commit-and-push` "Watching for Approval", and change `make-release` as D3 says. The changed
  rules MUST say that they apply to 0.4.0's own steps from Verification on.
- **Options considered:** Replacing `start-step`; keeping it for use without Enoch.
- **Rationale:** 1.0.0 AUTO D24 (one skill per procedure), and only one way to create a branch.
- **Consequences:** Implementation closes under the old rules after their text has changed on its 
  branch, so the changed rules have to say so. The grants in `council/ROLES.md` that "Workflow 
  Streamlining" names are the Operator's to apply.

### D24: Host sessions cannot change what runs outside their sandbox
- **Decision:** `.claude/enoch-settings.json` and `.claude/jefferson-settings.json` MUST deny
  writing to `scripts/council-task` and the `Makefile`, both for Claude Code's edit tools and for
  commands inside its sandbox.
- **Options considered:** Denying writes to both files; relying on review alone.
- **Rationale:** D19 and 0.3.0 AUTO D14 let these files run outside the sandbox, so a session that 
  could edit them could run anything on the host.
- **Consequences:** Changes to either file are made in a devcontainer, or by the Operator, and reach 
  the host by review. Any other file these two run on the host needs the same protection, so 
  Requirements MUST identify them. `git switch`, `git merge`, and `git pull` fail in a host session 
  when either file differs between the commits; the session MUST stop and give the Operator the 
  command to run, as `completing-a-release` does for worktrees.
- **Boundaries:** refines 0.3.0 AUTO D14.

## Hazards and Guardrails
- *Agents start with nobody watching:* D2 (nothing starts above 95% or on old figures), D13 (one
  Dispatch, so one session at a time), D18 (a time limit), D8 (no session without its skills). A
  Task grants no role or permission.
- *Some work needs the Operator present:* D9 (waiting for the Operator is moving forward), D20 (the 
  Operator continues the Task at a terminal without a second session on it), D8 (in the clone that 
  holds its work).
- *A failing Task must not use up the plan:* D9 (held until the Operator releases it, after
  terminal sessions too), D11 (an unattended session cannot release it), D21 (its log says why).
- *Agents must not keep each other busy without end:* D10, D9 (no circles of waiting Tasks).
- *The Operator can always stop Dispatch:* D12.
- *Repairing the allowlist must not open it:* D6 (exact hosts, and rules that stay if the process
  fails, with no host's last addresses closed), with the Intent's live check before any agent
  session runs behind it.
- *An approval must be for what is there now:* D3, D15, D17.
- *A tag cannot be taken back:* D4, D15.
- *Real and test Tasks must not mix:* D1 (a UAT's database and logs go with its devcontainer), D13.
- *All of 1.0.0's other hazards and guardrails:* unchanged. D24 keeps host sessions inside their 
  sandbox.

## Terms
- **Waits for:** what an open Task needs next: its author, its owner, the Operator, or other Tasks 
  (D9).
- **Held:** a Task Dispatch will not start until the Operator releases it (D8, D9, D10, D18, 
  D20).
- **Task clone:** the clone every session on one Task works in (D8).
- **Task family:** a Task and every Task created from it, directly or not (D10).
- **Claimed:** a Task a session is working on, which no other session may start on (D20).
- **Operator act:** a change to a Task made by, or recorded for, an Operator. A change made where no 
  agent's name is set is one (D11).

## Prototypes
- None run. A firewall prototype needs Docker and root, which a devcontainer session has neither of; 
  the Intent already requires a live check of it by the Operator.

## Open Questions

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
- Resolved by the Operator in session, as recommended: Enoch creates a step's Tasks together.
  Written into D16. (Q11, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: the Operator answers a prepared Task after
  approving. Written into D17. (Q12, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: a limit of 4 hours. Written into D18. (Q13,
  @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: `scripts/council-task` reaches the
  devcontainer from the host; the risk this carries is Q19. Written into D19. (Q14, @dylrei ::
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: sessions claim their Task. Written into
  D20. (Q15, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: one log file per session, kept 14 days.
  Written into D21. (Q16, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: the longest-waiting Task first, and
  `reviewers` as a record only. Written into D22. (Q17, @dylrei :: Rosalind 0.1.0 / Claude Opus
  5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: the skills added and removed. Written into
  D23. (Q18, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 22:43)
- Resolved by the Operator in session, as recommended: host sessions are kept from changing
  `scripts/council-task` and the `Makefile`. Written into D24. (Q19, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:45)
- Resolved by the Operator in session, as recommended: Dispatch and `council-task` are installed in
  the image, so every session uses one version. Writing it into the text is P2. (Q20, @dylrei ::
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: each Task's clone gets its submodules and is
  kept on a volume; if the submodules cannot be initialized, Dispatch starts nothing and holds the
  Task. Writing it into the text is P2. (Q21, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18
  23:17)
- Resolved by the Operator in session, as recommended: `make <agent> TASK=<id>` runs in the Task's
  clone, made if there is none, and a released Task continues in the clone it left. Writing it into
  the text is P2. (Q22, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: the process that re-resolves hosts is
  restarted when it stops, addresses expire only after a successful re-resolve and never a host's
  last known ones, and failures go to the container's log. Writing it into the text is P2. (Q23,
  @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: Enoch's check Task stays open, waits for the
  Tasks it created, and checks again until the conditions hold. Writing it into the text is P2.
  (Q24, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: Implementation's Author checks and records
  the features before the approval, and Enoch only creates the release-candidate tag after it, on
  the approved commit; `make-release` and `METHODOLOGY.md` change to match, and 0.4.0's own
  Implementation follows today's rules. Writing it into the text is P2. (Q25, @dylrei :: Hamilton
  0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: Validation's closing work creates no approval
  Task; in 0.4.0 the Operator starts Enoch at a terminal for the completion, and tells it there when
  the `rc` PR is approved. Writing it into the text is P2. (Q26, @dylrei :: Hamilton 0.1.0 / Claude
  Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: the Operator answers the same Task when
  changes are requested, and Enoch sets the step's documents to `REVIEW` and creates its Tasks
  again; if the approval check fails, Enoch says why and the Task waits for the Operator again.
  Writing it into the text is P2. (Q27, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18
  23:17)
- Resolved by the Operator in session, as recommended: in Implementation, Enoch creates one Author
  Task per Plans ticket, each waiting for those that block it, then one for the final review, which
  the reviewers' Tasks wait for; the limit stays 8 sessions. Writing it into the text is P2. (Q28,
  @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: a Task that still waits for its agent when a
  terminal session ends is held until the Operator releases it. Writing it into the text is P2.
  (Q29, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: the approval command is told whether it
  checks a step or a completion, and applies every condition of that one. Writing it into the text
  is P2. (Q31, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: host sessions stop and give the Operator the
  git command when the denied files block it. Writing it into the text is P2. (Q32, @dylrei ::
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Adopted by the Operator in session: list 1.0.0 AUTO D7 in the evaluation, as applying with D6's
  change; D9, `council-task` MUST refuse a wait that would make Tasks wait for each other in a
  circle; D1, `make remove INDEX=99` also removes the UAT's database and session logs, which refines
  0.3.0 AUTO D14. Writing it into the text is P2. (P1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5
  2026-12-18 23:17)
- Resolved by the Operator in session, not as recommended: `council-task` does not require
  `--operator @<handle>` when the Operator runs it directly; with no agent's name in the
  environment, the actor is the Operator. Writing it into the text is P2. (Q30, @dylrei :: Hamilton
  0.1.0 / Claude Opus 5.5 2026-12-18 23:17)
- Resolved by the Operator in session, as recommended: `make <agent> LOCAL=1 TASK=<id>` is refused,
  naming the same command without `LOCAL=1`; a host session can still create, read, and answer Tasks
  through `scripts/council-task`. Writing it into the text is part of P2. (Q33, @dylrei :: Hamilton
  0.1.0 / Claude Opus 5.5 2026-12-18 23:19)
- Adopted by the Operator in session; not yet written into the text, which is Rosalind's to do as
  Author. The answers to Q20-Q33 and P1's corrections go into the decisions they concern, with
  "Evaluation", "Hazards and Guardrails", and "Terms" brought in line, and AUTO P84 is extended to
  match. For Q30, an Operator act without `--operator` is recorded as the one Operator in
  `council/slack.yaml`, while it lists only one. (P2, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5
  2026-12-18 23:19)
- P2 is written into the text: Q20 in D1; Q21, Q22, and Q33 in D8; Q23 in D6; Q24 and Q28 in D16; Q25
  in D3 and D23; Q26 and Q27 in D17; Q29 in D9; Q30 in D11; Q31 in D15; Q32 in D24; and P1 in
  "Evaluation", D1, and D9. "Hazards and Guardrails", "Terms", and AUTO P84 match. (P2, @dylrei ::
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 23:21)

## Future
