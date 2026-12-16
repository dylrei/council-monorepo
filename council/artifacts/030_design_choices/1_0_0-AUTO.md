---
name: 1_0_0-AUTO
status: WIP
project: AUTO
release: 1.0.0
description: >-
  Design Choices for AUTO in Release 1.0.0
---
# Design Choices for AUTO in 1.0.0

## Context
Responds to the Accepted Intent `020_intent/1_0_0-AUTO.md`: an Operator takes a Release from an 
approved plan to completion while agents do the work of each step, driven by Tasks and orchestrated 
by Enoch, with the Operator answering questions, deciding proposals, and approving steps in GitHub 
and Slack. As a canary, each gap found in the Council Methodology and Framework becomes a Proposal 
in AUTO.

## Decisions
### D1: One Design Choices document for 1.0.0
- **Decision:** This document MUST cover all 15 AUTO features in 1.0.0. Each 0.Y.0 minor Release 
  MUST use it as it is, and MAY add a minor-release Design Choices document only where its 
  narrower scope makes different choices necessary ("Major Release Decomposition").
- **Options considered:** One document for the major release; one per minor Release.
- **Rationale:** Matches the Intent, which is one document used as it is by every minor Release, 
  and keeps each decision in one place.
- **Consequences:** Plans decomposes the work without reopening these decisions. Easy to reverse 
  for a single minor Release.

### D2: Python in this repository
- **Decision:** AUTO's code (the Listener, the GitHub adapter, Dispatch, the launcher, Task 
  tooling, and the `make` targets' logic) MUST be built in Python in `src/council_monorepo/`, run 
  through uv and `make`. Shell MAY be used only for scripts that stay trivial, like 
  `scripts/agent-gh`.
- **Options considered:** Python in this repo; other languages or a separate service.
- **Rationale:** Continues INFRA D1 (0.1.0). The Event, Router, and Slack adapter AUTO extends are 
  already there.
- **Consequences:** Easy to reverse while the code is small.

### D3: Dispatch runs in a devcontainer; the Listener runs in its own container
- **Decision:** The Listener MUST run in its own container. Dispatch MUST run as a long-running 
  process inside the stack's devcontainer (D29; devcontainer 0 by default, the UAT's devcontainer 
  during a UAT) and start agent sessions (`claude -p`) there. The two MUST hand 
  Events over only through the Event queue (D4), on a volume both mount. No container gets the 
  Docker socket.
- **Options considered:** (a) Listener and Dispatch in one container, with Dispatch using the 
  Docker socket to `docker exec` into the devcontainer; (b) Dispatch inside devcontainer 0, fed 
  through a shared volume.
- **Rationale:** The Docker socket would give Dispatch control of the host's Docker, undoing the 
  isolation the Intent trades for permissive containers ("Permissive containers, fenced in").
- **Consequences:** Dispatch can start sessions only in its own devcontainer. Sessions in other 
  devcontainers need another Dispatch or another design, which waits on their use cases (Future, 
  `council/projects/council-automation.md`).
- **Boundaries:** Within AUTO's "Listener and Dispatch" ("AUTO / INFRA").

### D4: Events are persisted in a durable file queue
- **Decision:** Events MUST be persisted in a file queue on the shared volume: one JSON file per 
  Event, moved through `pending/`, `running/`, and then `done/` or `failed/`. Delivery is 
  at-least-once: Dispatch MUST drop an Event whose ID it has already taken.
- **Options considered:** A file queue; a database or message broker; no persistence (INFRA D7, 
  0.1.0).
- **Rationale:** A long-running Listener and a Dispatch that runs one session at a time need a 
  queue that survives restarts. Files can be inspected by hand and need no extra service.
- **Consequences:** Suits one Operator and one Dispatch; revisit before scaling (see Future). Easy 
  to replace behind the queue's interface.
- **Boundaries:** Supersedes INFRA D7's "Events MUST NOT be persisted", as "AUTO / INFRA" allows. 
  How existing Slack Events are received and routed is unchanged.

### D5: The GitHub adapter polls the GitHub API
- **Decision:** The GitHub adapter MUST poll the GitHub API as the Council GitHub App every 60 
  seconds (configurable). It covers open PRs whose base is an `agent/*` branch, including 
  `agent/uat/*`, for new review comments and reviews. It keeps its high-water mark on the shared 
  volume, so a restart neither repeats nor skips them.
- **Options considered:** Polling; webhooks through a relay service.
- **Rationale:** Devcontainers accept no inbound connections, and a relay is another service with 
  its own credentials. The Intent accepts the delay ("Polling GitHub").
- **Consequences:** Up to about a minute of delay, plus API usage that grows with the number of 
  open PRs. Revisit before scaling (see Future).
- **Boundaries:** AUTO's GitHub adapter ("AUTO / INFRA").

### D6: A periodic tick starts Enoch
- **Decision:** Dispatch MUST enqueue a tick Event every 30 minutes (configurable by environment 
  variable) that starts Enoch through the Usage Check. A tick that finds no work MUST end its 
  session at once.
- **Options considered:** Start sessions on Events only; add a scheduled tick.
- **Rationale:** Without a tick, Task work advances only when an Operator acts in GitHub or 
  Slack, and the Intent wants agents to do the work of each step.
- **Consequences:** Uses some plan usage while idle. The interval is the control.

### D7: A firewall inside each devcontainer enforces the network allowlist
- **Decision:** Each devcontainer MUST start with a default-deny outbound firewall set up at 
  container start, allowing only the hosts in an allowlist kept in the repository (GitHub, 
  Anthropic, Slack, and the Python package index used by uv). The allowlist changes by review, 
  like any other file.
- **Options considered:** A firewall inside the container (as in Claude Code's reference 
  devcontainer); an outbound proxy container.
- **Rationale:** No extra service, and the limit holds however permissive the container's 
  contents are.
- **Consequences:** A host that is not on the allowlist fails until the allowlist is changed. 
  The container needs the capability to manage its own firewall rules.

### D8: Dispatch routes Events by one fixed table
- **Decision:** Dispatch MUST choose the session for each Event from one routing table, kept in 
  one module:
  - An Operator's PR comment on a question or proposal: the agent named in that entry's Agent 
    Identifier, read from the PR diff lines the comment is on. If that agent no longer holds a 
    role on the file on that branch, Enoch.
  - An Operator's PR comment that is not on a question or proposal: no session. The GitHub 
    adapter posts the "not supported" reply itself.
  - A PR approval: as D9 says.
  - A "changes requested" review: the step's Author, with the review's body and comments as the 
    Operator's prompt. It revises the step's documents, commits and pushes, and replies in the 
    review's thread; the PR then waits for a new approval.
  - A tick: Enoch, as D6 and D15 say.
  - A Slack message: no session in 1.0.0. Slack replies are received only by `await` in a 
    running session.
  
  An Event that matches no row MUST be moved to `failed/` with the reason.
- **Options considered:** A fixed table in one module; letting Enoch choose the agent for every 
  Event.
- **Rationale:** Answers to a question go straight to the agent that asked it ("GitHub 
  Interaction Support"). One table makes routing easy to read and test, and an unmatched Event 
  is never dropped silently.
- **Consequences:** A new kind of Event needs a new row. Easy to extend.

### D9: The Listener's approval Event replaces the in-session watch
- **Decision:** A PR approval Event MUST enqueue two sessions in order: (1) the step's Author 
  (or, in a step with no Author Role, such as Verification, the agent that opened the step's PR), 
  which sets the step's documents to `WIP` and pushes; then (2) Enoch, which creates the next 
  step's branch and Tasks ("Approving a Step"). They are two queue entries, and the second MUST 
  NOT start if the first fails. Agents MUST NOT watch a PR from inside a session.
- **Options considered:** Keep the step's Author watching its PR in the background 
  (`commit-and-push` "Watching for Approval"); have the Listener drive approvals.
- **Rationale:** The Listener already polls PRs (D5). A session watching in the background is 
  unattended work outside Dispatch, the queue, and the Usage Check.
- **Consequences:** AUTO "Approving a Step" says the same (P50 in 
  `council/projects/council-automation.md`). `commit-and-push` "Watching for Approval", including 
  its check of the open PR at the start of a session, MUST be removed in the same change that 
  turns on the Listener's approval Events, so only one mechanism acts on an approval. Until then, 
  the in-session watch stays.

### D10: Every session Dispatch starts goes through the Usage Check
- **Decision:** Dispatch MUST start every agent session through the launcher, whatever the agent. 
  From a terminal, only `make enoch` uses the launcher; other `make <agent>` commands do not.
- **Options considered:** The launcher for Enoch only ("Usage Check"); the launcher for every 
  Dispatch session ("GitHub Interaction Support").
- **Rationale:** The 95% guardrail exists for unattended starts, and every Dispatch start is 
  unattended.
- **Consequences:** "Usage Check" in the AUTO Project says only Enoch is started through the 
  launcher, so its wording has to change (P49 in `council/projects/council-automation.md`).

### D11: Above 95% with no terminal, the launcher asks once and holds the queue
- **Decision:** When usage is above 95% and no terminal is attached, the launcher MUST ask the 
  Operator once in Slack (`post`, then `await`), with a 30-minute timeout, while the Event stays 
  in `running/` and the rest of the queue waits. On a refusal or timeout, the Event MUST return 
  to `pending/` and MUST NOT be retried until the window that triggered the check has reset 
  (its `resets_at`).
- **Options considered:** Ask for each queued Event; ask once and hold the queue.
- **Rationale:** Asking for every queued Event would flood Slack. Since Dispatch runs one session 
  at a time, holding the queue costs nothing extra.
- **Consequences:** The whole queue waits while the question is open, or until the window resets.

### D12: Headless sessions in devcontainers bypass permission prompts
- **Decision:** Sessions in a devcontainer MUST run with Claude Code's permission prompts 
  bypassed, under a settings file built into the image that still denies 
  `scripts/agent-gh pr merge` to every agent except Enoch, pushes to `main`, and force pushes. 
  `LOCAL=1` sessions MUST keep the repository's current settings.
- **Options considered:** Bypass prompts inside devcontainers; keep prompts, which a headless 
  session cannot answer.
- **Rationale:** The Intent trades permissive containers for isolation. The firewall (D7) and 
  per-container credentials (D14) are the fence, and the denies back up the actions that are 
  hardest to undo.
- **Consequences:** Everything an agent can reach in the container, it can use without asking. 
  Easy to tighten by changing the settings file.

### D13: Devcontainer files are committed; `make setup` renders local values
- **Decision:** The Dockerfile, compose template, firewall script, allowlist, and image settings 
  MUST be committed under `.devcontainer/`. `make setup` MUST render a compose file for the local 
  machine from environment variables (key paths, tokens, the number of devcontainers) into a path 
  git ignores. Nothing secret enters the repository.
- **Options considered:** Commit the files and render local values; have `make setup` generate 
  everything.
- **Rationale:** The image's contents change by review, and each Operator's values stay on their 
  machine.
- **Consequences:** Changing a value means re-running `make setup`. Easy to reverse.

### D14: Each devcontainer has its own credentials, none in the image
- **Decision:** Each devcontainer MUST get:
  - the GitHub App key, mounted read-only from a host path named by an environment variable;
  - the Slack tokens, as environment variables from an env file git ignores;
  - its own Claude login, kept in a named volume per `INDEX`. The Operator logs in once with 
    `make exec INDEX=<n>`, then `claude login`.
- **Options considered:** Credentials built into the image; credentials supplied at run time.
- **Rationale:** "Use their own credentials" ("Devcontainer"), and an image never carries a 
  secret.
- **Consequences:** One manual login per devcontainer. Removing a volume logs it out.

### D15: Dispatch checks for work before a tick starts Enoch
- **Decision:** When the tick timer fires (D6), Dispatch MUST check, without Claude, whether 
  there is possibly work: Tasks in `DRAFT`, `REVIEW`, or `WIP` on each open Release's `rc` 
  branch and on the branches their `branch` keys name, or Events in `pending/`. If there are 
  none, Dispatch MUST log the skipped tick and start no session. At least once a day 
  (configurable), a tick MUST start Enoch whatever the check finds.
- **Options considered:** Every tick starts Enoch (D6 alone); a plain-code check first.
- **Rationale:** An idle tick otherwise costs a session. The check only ever answers "possibly 
  work", never what to do, so a wrong answer costs one short Enoch session, and the daily forced 
  tick catches work the check doesn't know about (e.g. a branch with no Task yet).
- **Consequences:** A second, simpler notion of "is there work" lives outside Enoch. If it 
  drifts, the daily tick bounds the delay to a day.

### D16: `await` reads Slack Events from the Listener
- **Decision:** The Listener MUST append every Slack Event to a log on the shared volume, kept 
  apart from Dispatch's queue. `await` MUST read its Events from that log instead of opening its 
  own Socket Mode connection, and MUST keep its current interface and filters (the request 
  thread, the approver, newer than the agent's latest message).
- **Options considered:** `await` opens its own connection (INFRA D4, 0.1.0); `await` reads what 
  the one Listener receives.
- **Rationale:** Socket Mode spreads events across open connections, so with the Listener running, 
  a connection of `await`'s own would receive only some replies.
- **Consequences:** `await` needs the Listener running and the shared volume mounted. Only where 
  its Events come from changes.
- **Boundaries:** Changes INFRA D4 and INTR's `await`, as "AUTO / INFRA" and "AUTO / INTR" allow 
  (`council/projects/BOUNDARIES.md`, Q1). How Slack Events are received and routed is unchanged.

### D17: UAT mode comes from the branch name
- **Decision:** `make complete-release` and the `make-release` skill MUST log the `git tag` 
  command instead of running it when the current branch is in the UAT form 
  (`agent/uat/<release-tag>/<name>`), and tag as usual otherwise. There MUST be no flag or 
  environment variable that turns UAT mode on or off.
- **Options considered:** The branch name; a flag or environment variable.
- **Rationale:** A branch name can't be forgotten or left set by accident, and `council/ROLES.md` 
  "UAT Branches" already defines the UAT form.
- **Consequences:** A UAT run on a non-UAT branch would tag. Branch creation in a UAT is what 
  keeps that from happening.

### D18: Enoch keeps no state of its own
- **Decision:** At the start of every session, Enoch MUST work out the state of each Release from 
  what is already recorded: branches, PRs and their reviews, frontmatter statuses, Tasks, and the 
  Release working copy. Enoch MUST NOT keep a state file.
- **Options considered:** Derive the state each session; keep a state file.
- **Rationale:** Git and GitHub are already the record, and a second copy would drift from them.
- **Consequences:** Each Enoch session spends some time reading state. Easy to add a cache later 
  if that becomes costly.

### D19: Tasks are handled through a CLI that a skill directs
- **Decision:** Creating, listing, and renaming Tasks MUST go through a Python CLI (e.g. 
  `uv run council-task create|list|review`). It computes the SHA-256 identifier, assigns the 
  serial and the `<agent-code>-T<serial>` name, moves the Task from the Release Branch to its 
  `branch`, and discovers Tasks with `git ls-tree`. An `agent-tasking` skill MUST tell agents 
  when to use it.
- **Options considered:** A CLI; agents doing the git steps by hand from a skill.
- **Rationale:** The identifier, serial, and move are fiddly, easy to get wrong by hand, and easy 
  to test in code.
- **Consequences:** A new skill and a new command. The CLI's commands become an interface that 
  agents depend on.

### D20: Headless sessions notify the Operator with one Slack post
- **Decision:** A session with no terminal and no PR thread (started by a tick or a Task) MUST 
  notify the Operator with one INTR `post` to the configured channel, naming the Task or PR and 
  what is needed (e.g. "new Open Questions in HAM-T3"). It MUST NOT `await` a reply. The Operator 
  answers the usual way, in a PR comment or by editing the Task.
- **Options considered:** Post and continue; post and `await`.
- **Rationale:** "Agent Tasking" names Slack as the way Operators are notified. A session that 
  doesn't wait never holds the queue for a reply.
- **Consequences:** Replies in the Slack thread start nothing (D8). The post has to point the 
  Operator to where the answer goes.
- **Boundaries:** Uses INTR's `post` ("AUTO / INTR").

### D21: Dispatch records every session it starts
- **Decision:** Dispatch MUST write one record per session to the shared volume: the Event, the 
  agent, the start and end times, the exit status, and the session's output. When a session 
  fails, Dispatch MUST move its Event to `failed/` and post one Slack message.
- **Options considered:** A record per session; relying on the container's logs.
- **Rationale:** Headless failures are otherwise invisible, and Verification needs evidence for 
  features the UAT doesn't exercise directly.
- **Consequences:** The volume holds output of every session; D23 limits how long it is kept.

### D22: Each Dispatch session runs in its own git worktree
- **Decision:** Dispatch MUST start each session in a new git worktree of the devcontainer's 
  clone, on the branch the session works on, and MUST remove it when the session ends. Terminal 
  sessions MUST use the main checkout.
- **Options considered:** Separate worktrees; a lock that keeps terminal and Dispatch sessions 
  apart; sharing the main checkout.
- **Rationale:** A terminal session in devcontainer 0 and a Dispatch session would otherwise 
  switch branches and commit in the same working tree. Worktrees keep them apart with nothing 
  to lock.
- **Consequences:** Two sessions can still push to the same branch; the second push fails and 
  is reported, as any rejected push is. A worktree left by a crashed session MUST be removed 
  when Dispatch starts.

### D23: Session records and finished Events are kept for 14 days
- **Decision:** When it starts and once a day after that, Dispatch MUST delete session records 
  (D21) and `done/` Events older than 14 days (configurable). `failed/` Events MUST be kept until 
  removed by hand.
- **Options considered:** Keep everything; delete by age; keep failures longer.
- **Rationale:** Two weeks covers a minor Release's Verification, and no failure disappears 
  before someone has looked at it.
- **Consequences:** Evidence older than the limit is gone unless copied into a step document.

### D24: Each of Enoch's procedures is its own skill
- **Decision:** Enoch's procedures (starting a Release, handling a tick, approving a step, 
  incorporating upstream changes, completing a Release) MUST each be a skill under 
  `council/repos/council/agent-skills/`. Enoch's `PROFILE.md` MUST say which skill applies to 
  which Event or request.
- **Options considered:** One skill per procedure; one orchestration skill.
- **Rationale:** Each can be reviewed, tested in UAT, and changed alone, and the `PROFILE.md` 
  mapping follows the routing table (D8).
- **Consequences:** Several new skills, and Enoch's `PROFILE.md` grows a mapping.

### D25: The Makefile sets the `TASK=` prompt and refuses `LOCAL=1` for other agents
- **Decision:** `make <agent> TASK=<id>` MUST start the session with a fixed prompt: read Task 
  `<id>` (`uv run council-task show <id>`), report its status and next steps, and wait. The 
  Makefile MUST refuse `LOCAL=1` for any agent other than Jefferson and Enoch.
- **Options considered:** A fixed prompt that reports and waits; a prompt that starts the work.
- **Rationale:** "Initiates discussion on the status and next steps" ("Devcontainer") means 
  reporting and waiting. A refusal in the Makefile holds before any agent is involved.
- **Consequences:** Doing the work takes one more instruction from the Operator.

### D26: Health checks for the Listener and Dispatch
- **Decision:** The Listener MUST report healthy only while its Slack connection is open and its 
  last GitHub poll succeeded within the last three polling intervals. Dispatch MUST report 
  healthy only while it has updated a heartbeat file within the last two minutes; a session 
  still running MUST NOT make it unhealthy. The container runtime restarts either when it is 
  unhealthy ("Listener and Dispatch").
- **Options considered:** Process-alive checks; checks for the failures a long-running process 
  actually has.
- **Rationale:** A dropped connection or a stuck loop leaves the process alive but useless.
- **Consequences:** A restarted Listener resumes from its high-water mark (D5); a restarted 
  Dispatch finds Events in `running/` and MUST return them to `pending/`.

### D27: Operator GitHub logins are mapped in `council/github.yaml`
- **Decision:** Operator Handles MUST be mapped to GitHub logins in `council/github.yaml`, shaped 
  like `council/slack.yaml` (`operators: {"@<handle>": <github-login>}`). It is maintained by 
  Operators, read but not edited by agents, and holds no secrets.
- **Options considered:** A separate file; adding logins to `council/slack.yaml`; one shared 
  Operator record.
- **Rationale:** Changing `slack.yaml`'s format would change INTR's code. A shared record can 
  replace both later, when the pronouns item in `COUNCIL.md` Future is decided.
- **Consequences:** Two Operator maps for now.
- **Boundaries:** AUTO owns this map ("AUTO / INTR").

### D28: A comment is on a question or proposal only within its entry
- **Decision:** The GitHub adapter MUST treat a comment as on a question or proposal only when 
  its line lies within an entry under Open Questions or Proposals at the PR's head: from the 
  entry's `- **Q<n>**` or `- **P<n>**` line through its continuation lines. Any other comment, 
  including one on a removed line or in another section, gets the "not supported" reply (D8). 
  The Event MUST carry the file, the entry's number, and its full text.
- **Options considered:** Match on the entry's lines; let the agent work out which item is meant.
- **Rationale:** The session receives exactly which item the Operator answered and never has to 
  guess.
- **Consequences:** An entry whose format is broken can't be answered by comment until it is 
  fixed.

### D29: One stack runs at a time, and a UAT runs as that stack
- **Decision:** A stack (one Listener and the devcontainer that runs Dispatch) MUST be the unit 
  `make start` brings up. `make start` MUST refuse to start a stack while another stack's Listener 
  is running. A UAT runs as its own stack, with the real stack stopped.
- **Options considered:** One stack at a time; a second Slack app for UATs; two Listeners sharing 
  one Slack app.
- **Rationale:** Two Listeners on one Slack app would split its Events (D16) and poll the same 
  PRs twice. One stack keeps "exactly one Listener" without a second Slack app.
- **Consequences:** Real work pauses during a UAT.

### D30: Each devcontainer clones the repository into its own volume
- **Decision:** `make start INDEX=<n>` MUST clone the repository from GitHub into a named volume 
  for that `INDEX` the first time it runs, through the App's credential helper. The host's working 
  copy MUST NOT be mounted into a container.
- **Options considered:** A clone per volume; mounting the host's working copy.
- **Rationale:** A mounted working copy would let a container change the Operator's checkout and 
  anything git can reach from it ("Use their own git clone or worktree").
- **Consequences:** Work in a devcontainer reaches the host only through GitHub. Removing the 
  volume discards anything not pushed.

### D31: The routing table also chooses each session's branch
- **Decision:** For each Event, the routing table (D8) MUST also give the worktree branch (D22): 
  the PR's head branch for a PR comment or approval, and the open Release's Release Branch, 
  `agent/<release-tag>/rc`, for a tick and for Enoch's session after an approval. Enoch switches 
  branches inside its worktree as its skills require.
- **Options considered:** The table chooses the branch; the agent chooses it after starting.
- **Rationale:** The session starts where its work is, decided next to the choice of agent.
- **Consequences:** With more than one open Release, a tick's branch is chosen as D32 says.

### D32: One tick starts one Enoch session
- **Decision:** A tick MUST start at most one Enoch session, on the Release Branch of the 
  lowest-numbered open Release. Enoch's skills handle every open Release from there.
- **Options considered:** One session per tick; one session per open Release, in turn.
- **Rationale:** Enoch keeps no state (D18), so it can find every open Release from any branch, 
  and the cost of a tick stays fixed.
- **Consequences:** A tick's session covers more ground when several Releases are open.

### D33: The GitHub adapter filters its input
- **Decision:** Before creating any Event, the GitHub adapter MUST drop comments and reviews 
  posted by the Council GitHub App itself, edits to existing comments, comments and reviews from 
  any login not in `council/github.yaml` (D27), and reviews that are only comments. It keeps 
  review comments, approvals, and change requests.
- **Options considered:** Filter in the adapter; pass everything to Dispatch.
- **Rationale:** Agents reply as the App, so without the first filter they would start 
  themselves. The rest keep the adapter to the Events the routing table (D8) knows, as the Slack 
  adapter does (INFRA D7, 0.1.0).
- **Consequences:** A change request becomes an Event, which starts the step's Author (D8).
- **Boundaries:** AUTO's GitHub adapter ("AUTO / INFRA").

## Hazards and Guardrails
- *The repository is public and a PR comment becomes a prompt; only mapped Operators' comments 
  are acted on:* D27 (the login map), D33 (other logins and the App's own posts are dropped), D8 
  and D28 (only comments on a question or proposal start a 
  session, with the item passed exactly).
- *Merging is hard to undo; Enoch merges only approved PRs and never pushes to `main`:* D12 (the 
  image's settings deny merging to every agent but Enoch, and deny pushes to `main` and force 
  pushes); merging itself stays under `council/ROLES.md` "Enoch Roles".
- *A UAT never tags the repo and never touches `main`:* D17 (UAT mode from the branch name), D29 
  (a UAT runs as the only stack).
- *Above 95% of plan usage, an agent does not start without the Operator's permission:* D10 
  (every Dispatch start goes through the Usage Check), D11 (asking once in Slack and holding the 
  queue).
- *A Task grants no role or permission:* D8 (the fall-through to Enoch follows the role held on 
  the file, not the Task), D19 (the Task CLI handles Task files only).
- *Agents stop and report a gap rather than work around it:* D20 (headless sessions notify the 
  Operator), D21 (failed sessions are recorded and reported).

## Terms
- **Event queue:** the files on the shared volume through which the Listener and the tick hand 
  Events to Dispatch, moving through `pending/`, `running/`, and `done/` or `failed/` (D4).
- **Tick:** an Event Dispatch enqueues on a timer to start Enoch when there is possibly work (D6, 
  D15).
- **Routing table:** the one place that gives, for each kind of Event, the agent and branch for 
  its session, or no session (D8, D31).
- **Session record:** Dispatch's record of one session it started (D21).
- **Stack:** one Listener and the devcontainer that runs Dispatch; only one runs at a time (D29).
- **UAT form:** a branch named `agent/uat/<release-tag>/<name>` (`council/ROLES.md` "UAT 
  Branches"); being on one puts release tooling in UAT mode (D17).

## Prototypes
- None run. The headless-usage and firewall prototype is in Future.

## Open Questions

## Proposals

## Discussion

## Future
- Revisit the implementation of the Event queue (D4) and GitHub polling (D5) when planning to 
  scale beyond one Operator. (@dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 23:04)
- Prototype `agent/1.0.0/prototype-headless-usage` (design-session Q27): does a headless 
  `claude -p` session run the statusline command that updates the usage cache (D10, D11, "Usage 
  Check"), and does the in-container firewall (D7) work under Docker on the Operator's Mac? 
  Deferred because the Design Choices session's sandbox blocks the Docker socket and has no 
  `claude` CLI or Claude login. (@dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-15 23:25)
