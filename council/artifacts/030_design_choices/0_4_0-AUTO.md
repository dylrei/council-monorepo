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
- **Boundaries:** AUTO no longer asks the Operator with INTR's `post` and `await` ("AUTO / INTR", 
  which names 1.0.0 AUTO D11; `BOUNDARIES.md` is updated when this document is Accepted).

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

### D16: Enoch creates a step's Tasks together
- **Decision:** When a step starts, Enoch MUST create a Task for the Author to write the step's 
  documents, one for each reviewer, waiting on the Author's, and one for Enoch, waiting on the 
  reviewers', to check for acceptance (D14). If the conditions hold, Enoch creates the Author's 
  closing Task; if not, a Task for what is missing. In a step with no Author, Enoch does the 
  Author's closing work.
- **Options considered:** All together, waiting on each other; one at a time, as each is completed.
- **Rationale:** The step moves between agents without an Enoch session at every turn.
- **Consequences:** Depends on Tasks that wait for Tasks (D9).

### D17: The Operator's word that a PR is approved is an answer to a Task
- **Decision:** The Author's closing work MUST create a Task for Enoch to act on the approval of the 
  step's PR, waiting for the Operator. After approving on GitHub, the Operator answers it, and 
  Dispatch starts Enoch, which MUST run the approval check (D15) before acting.
- **Options considered:** A prepared Task; the Operator writing a Task or starting Enoch each time.
- **Rationale:** One command, with the PR already named. `council-task` also shows the Operator 
  which approvals are awaited.
- **Consequences:** Telling Enoch at a terminal still works. 0.6.0 replaces the answer with an 
  Event.

### D18: A Dispatch session runs for at most 4 hours
- **Decision:** Dispatch MUST end a session after 4 hours (configurable) and hold its Task.
- **Options considered:** A time limit; none.
- **Rationale:** With one session at a time, a hung session would block every other Task.
- **Consequences:** Unpushed work stays in the Task's clone (D8).

### D19: On the host, `scripts/council-task` runs in the devcontainer
- **Decision:** Where there is no Task database, `scripts/council-task` MUST run the command in 
  running devcontainer `INDEX` (default 0), and MUST stop, naming `make start`, if it is not running. 
  `.claude/enoch-settings.json` and `.claude/jefferson-settings.json` MUST let that one script run 
  outside Claude Code's sandbox.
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

### D21: Each Dispatch session leaves one log file
- **Decision:** Dispatch MUST write each session's output to one file beside the Task database, 
  delete it after 14 days, and have `council-task show` give its path.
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
  `start-release`, `advancing-tasks`, and `approving-a-step` (Enoch). It MUST remove `start-step` and 
  `commit-and-push` "Watching for Approval". The changed rules MUST say that they apply to 0.4.0's 
  own steps from Verification on.
- **Options considered:** Replacing `start-step`; keeping it for use without Enoch.
- **Rationale:** 1.0.0 AUTO D24 (one skill per procedure), and only one way to create a branch.
- **Consequences:** Implementation closes under the old rules after their text has changed on its 
  branch, so the changed rules have to say so. The grants in `council/ROLES.md` that "Workflow 
  Streamlining" names are the Operator's to apply.

### D24: Host sessions cannot change what runs outside their sandbox
- **Decision:** `.claude/enoch-settings.json` and `.claude/jefferson-settings.json` MUST deny writing 
  to `scripts/council-task` and the `Makefile`, both for Claude Code's edit tools and for commands 
  inside its sandbox.
- **Options considered:** Denying writes to both files; relying on review alone.
- **Rationale:** D19 and 0.3.0 AUTO D14 let these files run outside the sandbox, so a session that 
  could edit them could run anything on the host.
- **Consequences:** Changes to either file are made in a devcontainer, or by the Operator, and reach 
  the host by review. Any other file these two run on the host needs the same protection, so 
  Requirements MUST identify them.
- **Boundaries:** refines 0.3.0 AUTO D14.

## Hazards and Guardrails
- *Agents start with nobody watching:* D2 (nothing starts above 95% or on old figures), D13 (one 
  Dispatch, so one session at a time), D18 (a time limit). A Task grants no role or permission.
- *Some work needs the Operator present:* D9 (waiting for the Operator is moving forward), D20 (the 
  Operator continues the Task at a terminal without a second session on it).
- *A failing Task must not use up the plan:* D9 (held until the Operator releases it), D11 (an 
  unattended session cannot release it), D21 (its log says why).
- *Agents must not keep each other busy without end:* D10.
- *The Operator can always stop Dispatch:* D12.
- *Repairing the allowlist must not open it:* D6 (exact hosts, and rules that stay if the process 
  fails), with the Intent's live check before any agent session runs behind it.
- *An approval must be for what is there now:* D3, D15, D17.
- *A tag cannot be taken back:* D4, D15.
- *Real and test Tasks must not mix:* D1, D13.
- *All of 1.0.0's other hazards and guardrails:* unchanged. D24 keeps host sessions inside their 
  sandbox.

## Terms
- **Waits for:** what an open Task needs next: its author, its owner, the Operator, or other Tasks 
  (D9).
- **Held:** a Task Dispatch will not start until the Operator releases it (D9, D10).
- **Task family:** a Task and every Task created from it, directly or not (D10).
- **Claimed:** a Task a session is working on, which no other session may start on (D20).
- **Operator act:** a change to a Task made by, or recorded for, an Operator (D11).

## Prototypes
- None run. A firewall prototype needs Docker and root, which a devcontainer session has neither of; 
  the Intent already requires a live check of it by the Operator.

## Open Questions
- **Q20** [UPSTREAM] D1, D12: where does the code of Dispatch and `council-task` come from? If it
  runs from a clone, each session uses its own branch's version on one shared database, and a new
  devcontainer (e.g. the staging one) clones `main`, which has neither until 1.0.0 is completed.
  Recommended: both are installed in the image, so every session uses one version, agents cannot
  change the running one, and an update is a rebuild. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18
  22:48)
- **Q21** [DOWNSTREAM] D8: a new clone has no submodules, and D5 initializes them only in the
  devcontainer's main clone, so sessions Dispatch starts would lack the external skills their
  `PROFILE.md` names. Should Dispatch also initialize them in each Task's clone, and keep these
  clones on a volume, so that unpushed work survives a rebuilt container? Recommended: yes to both.
  If the submodules cannot be initialized, Dispatch starts nothing and holds the Task. (Hamilton
  0.1.0 / Claude Opus 5.5 2026-12-18 22:48)
- **Q22** [CLARIFY] D8, D18, D20: where does `make <agent> TASK=<id>` run? 1.0.0 AUTO D22 put
  terminal sessions in the main checkout, but a held Task's unpushed work is in the Task's clone.
  Recommended: in the Task's clone, made if there is none, for terminal and Dispatch sessions alike.
  A released Task continues in the clone it left. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18
  22:48)
- **Q23** [UNEXPECTED] D6: if the process stops, the firewall's rules stay, but `/etc/hosts` keeps
  naming old addresses, and the one-hour expiry could close them all. The container would then be
  worse off than today, with nothing saying why. What should happen? Recommended: it is restarted
  when it stops; addresses expire only after a successful re-resolve, and never the last known ones
  of a host; and failures are written to the container's log. (Hamilton 0.1.0 / Claude Opus 5.5
  2026-12-18 22:48)
- **Q24** [DOWNSTREAM] D14, D16: Enoch's check runs as soon as the reviewers' Tasks are completed,
  when a review's Open Questions are usually still unanswered. Enoch then creates "a Task for what
  is missing", but nothing checks again after it. Recommended: Enoch's check Task stays open and
  waits for the Tasks it created, then checks again, until the conditions hold. (Hamilton 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:48)
- **Q25** [CLARIFY] D3: "only Enoch acts" after an approval, but today Implementation's Author then
  runs `make-release`, which writes the "Feature Coverage" table to the working copy and tags
  `<release-tag>-rc.<serial>`. Who does this under the new way? Recommended: the Author checks and
  records the features as closing work, before the approval, and Enoch only creates the tag after
  it, on the approved commit. `make-release` and `METHODOLOGY.md` change to match. 0.4.0's own
  Implementation still follows today's rules. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)
- **Q26** [UNEXPECTED] D17: for Validation, the approval Task would have Enoch run the completion,
  which stops if any Task of the Release is open, and that Task itself is open. AUTO "Agent Tasking"
  also says the completion has no Task. Recommended: Validation's closing work creates no approval
  Task. In 0.4.0 the Operator starts Enoch at a terminal for the completion, and tells it there when
  the `rc` PR is approved. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)
- **Q27** [UNEXPECTED] D17 covers only an approval. How does Enoch learn that the Operator requested
  changes, or what happens when the approval check fails? Recommended: the Operator answers the same
  Task. If the PR's latest review requests changes, Enoch sets the step's documents to `REVIEW` and
  creates the step's Tasks again (D16). If the check fails, Enoch says why on the Task, which waits
  for the Operator again. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)
- **Q28** [DOWNSTREAM] D9, D10, D16, D18: D16 gives the Author one Task for the step, but an
  Implementation of many tickets does not fit one session of 4 hours. How is it divided?
  Recommended: Enoch creates one Author Task per Plans ticket, each waiting for the tickets that
  block it, then one for the final review, which the reviewers' Tasks wait for. They are one family,
  so at 8 sessions the Operator looks in and releases it; the limit stays 8. (Hamilton 0.1.0 /
  Claude Opus 5.5 2026-12-18 22:48)
- **Q29** [CLARIFY] D9: when the Operator ends a terminal session and its Task still waits for that
  agent, does Dispatch start it again at once, or is it held? Recommended: held, as after a Dispatch
  session, so that no unattended session takes over work the Operator just left. The Operator
  releases it when Dispatch should continue. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)
- **Q30** [USE-CASE] D11: the Operator also runs `council-task` directly, on the host or in a `make
  exec` shell, where no agent's name is set. Who is the actor then? Recommended: the Operator, named
  by `--operator @<handle>`, which must be a handle listed in `council/slack.yaml`. With neither an
  agent's name nor a handle, `council-task` refuses any change. (Hamilton 0.1.0 / Claude Opus 5.5
  2026-12-18 22:48)
- **Q31** [CLARIFY] D15: one command checks steps and completions, but their rules differ. A step's
  approver is in `council/ROLES.md`; a completion's is in `council/slack.yaml`, and
  `release-approval` also requires that CI passed and that the approval came after Enoch's comment.
  Should the command check these too? Recommended: yes, it is told which of the two it is checking
  and applies every condition of that one. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)
- **Q32** [UNEXPECTED] D24: denying writes to the `Makefile` inside the sandbox also stops `git
  switch`, `git merge`, and `git pull` in a host session whenever that file differs between the two
  commits. Is that acceptable for Enoch and Jefferson on the host? Recommended: yes. The session
  stops and gives the Operator the git command to run, as `completing-a-release` already does for
  worktrees. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)

## Proposals
- **P1** Small corrections, none of which changes a decision's direction: (1) list 1.0.0 AUTO D7
  (the firewall and its allowlist) in the evaluation, which omits it, as applying with D6's change;
  (2) D9: `council-task` MUST refuse a wait that would make Tasks wait for each other in a circle,
  since none of them would ever start; (3) D1: cleanup removes the UAT's database and session logs
  through `make remove INDEX=99`, which today removes only the clone volume, so D1 refines 0.3.0
  AUTO D14. (Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:48)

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

## Future
