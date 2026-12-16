---
name: 1_0_0-AUTO
status: WIP
project: AUTO
release: 1.0.0
description: >-
  Plans for AUTO in Release 1.0.0
---
# Plans for AUTO in 1.0.0

## Context
Responds to the Accepted Design Choices `030_design_choices/1_0_0-AUTO.md` (D1-D33), which cover 
all 15 AUTO features in Release 1.0.0. 1.0.0 is a major release, so this plan decomposes the work 
into five minor Releases, 0.2.0 through 0.6.0, built and released in sequence ("Major Release 
Decomposition"). Each Tranche below is one minor Release. Each minor Release MUST use the 1.0.0 
Intent and Design Choices as they are (D1). 1.0.0's own Verification and Validation (the UAT in 
the Release's Completion Criteria) follow the last minor Release and are not tickets here.

"Release and Testing 'Dogbowl' Sequencing" is delivered by this document: "Tranches and 
Sequence" gives the order of the minor Releases and the reason for it.

## Tickets
### T1: Verification and Validation templates
- **Delivers:** `090_verification/.template.md` and `100_validation/.template.md`, following the 
  Intent-through-Implementation templates: `name`, `project` (Verification only), and `release` 
  in the frontmatter, the project and release in the title, the sections `verify-design-choices` 
  and `user-acceptance-testing` write, then the Annotation Sections. `make check` passes on 
  copies filled in for a sample Release.
- **Decisions:** AUTO "Verification and Validation Templates"
- **Blocked by:** None
- **Estimate:** less than 1 session

### T2: Archive a Release's step documents
- **Delivers:** `make complete-release` moves each step document of the Release with `git mv` to 
  `council/releases/released/<release-tag>/<step-folder>-<file>` after setting it `COMPLETED` and 
  before committing. The move is part of the one commit and is undone with everything else if a 
  later action fails. The working copy stays in `010_releases/`. Verifiable on a test repository.
- **Decisions:** AUTO "Archive a Release's Step Documents"
- **Blocked by:** None
- **Estimate:** 1 session

### T3: UAT mode for tagging
- **Delivers:** on a branch in the UAT form (`agent/uat/<release-tag>/<name>`), 
  `make complete-release` logs the `git tag` command it would have run instead of tagging, and the 
  `make-release` skill does the same for release-candidate tags. Off the UAT form, both tag as 
  usual. There is no flag or environment variable for it.
- **Decisions:** `AUTO D17`
- **Blocked by:** None
- **Estimate:** 1 session

### T4: Enoch's `completing-a-release` skill
- **Delivers:** a skill under `council/repos/council/agent-skills/` with which Enoch completes a 
  Release end to end: merges the step branches up the stack once Validation is Accepted, obtains 
  approval with `release-approval`, runs `make complete-release`, pushes the Release Branch and 
  tag, merges the Release Branch into `main` once a codeowner approves, and retargets open PRs 
  whose base was that Release Branch. Enoch's `PROFILE.md` maps the skill to its request. 
  `make complete-release TAG=<release-tag> WORKTREE=<path>` runs its checks and actions in a 
  worktree of that Release Branch, leaving the commit and tag there, so that 0.1.0 is completed 
  with 0.2.0's tooling; without `WORKTREE`, it works on the current checkout.
- **Decisions:** AUTO "Completing a Release" (with AUTO P52), `AUTO D17`, `AUTO D24`
- **Blocked by:** `T2`, `T3`
- **Estimate:** 1 session; Operator approves in Slack and approves the merge PR

### T5: Devcontainer image and `make setup`
- **Delivers:** the Dockerfile, compose template, firewall script, allowlist (GitHub, Anthropic, 
  Slack, the Python package index), and image settings committed under `.devcontainer/`. The 
  image's settings bypass permission prompts while denying `scripts/agent-gh pr merge` to every 
  agent but Enoch, pushes to `main`, and force pushes. `make setup` renders a local compose file 
  from environment variables into a path git ignores. A container built from it reaches the 
  allowlisted hosts and no others.
- **Decisions:** `AUTO D7`, `AUTO D12`, `AUTO D13`
- **Blocked by:** None
- **Estimate:** 2 sessions; Operator builds and runs the image under Docker

### T6: `make start` and `make exec`
- **Delivers:** `make start INDEX=<n>` (default 0) starts a devcontainer that clones the 
  repository into a named volume for that `INDEX` on first start, through the App's credential 
  helper, with the GitHub App key mounted read-only, Slack tokens from an ignored env file, and a 
  Claude login kept in a named volume. The host's working copy is never mounted. `make exec 
  INDEX=<n>` opens a shell in it.
- **Decisions:** `AUTO D14`, `AUTO D30`
- **Blocked by:** `T5`
- **Estimate:** 1 session; Operator logs in once per devcontainer

### T7: `make <agent>` in a devcontainer
- **Delivers:** `make <agent> LOCAL=0 INDEX=<n>` starts the agent's session in devcontainer `n` 
  (defaults `LOCAL=0`, `INDEX=0`), keeping `STEP=`. `LOCAL=1` starts it in the current directory 
  with the repository's current settings, and the Makefile refuses `LOCAL=1` for any agent other 
  than Jefferson and Enoch.
- **Decisions:** `AUTO D12`, `AUTO D25`
- **Blocked by:** `T6`
- **Estimate:** less than 1 session

### T8: Usage cache
- **Delivers:** `scripts/usage-cache`, set as the statusline in the image's settings, writes the 
  `rate_limits` object and the time to the usage cache file for that Claude login. Settles whether 
  headless (`claude -p`) sessions update the cache, and whether the firewall (D7) works under 
  Docker on the Operator's Mac (the prototype in Design Choices Future).
- **Decisions:** AUTO "Usage Check"
- **Blocked by:** `T5`
- **Estimate:** 1 session; Operator runs a headless session in a devcontainer

### T9: Launcher, terminal path
- **Delivers:** `scripts/launch-agent <agent>` reads the cache, takes the highest 
  `used_percentage` among windows whose `resets_at` has not passed, and above 95% asks at the 
  terminal before starting; with no cache or only expired windows it starts the agent. 
  `make enoch` uses it; other `make <agent>` commands do not.
- **Decisions:** `AUTO D10`
- **Blocked by:** `T8`
- **Estimate:** 1 session

### T10: UAT procedures
- **Delivers:** the UAT Isolation rules written into the skills that run a UAT: branches in the 
  UAT form, `agent/uat/<version>/main` standing in for `main`, `UAT:` PR titles, the reserved 
  tags 999.0.0 and 998.Y.0 and Project code `UATX`, the trivial Release's one-step Validation, 
  running the UAT as the only stack, and a cleanup procedure for Enoch that tears down the 
  staging devcontainer and deletes the UAT's `agent/uat/...` branches.
- **Decisions:** `AUTO D17`, `AUTO D24`, `AUTO D29`, AUTO "UAT Isolation"
- **Blocked by:** `T3`
- **Estimate:** 1 session

### T11: `council-task create`, `list`, and `show`
- **Delivers:** a Python CLI (`uv run council-task`) that creates a Task in 
  `000_tasks/<author-name>/` with `status: DRAFT`, the SHA-256 identifier and 
  `<release-tag>-<task-identifier>` file name, and commits and pushes it to the Release Branch; 
  lists Tasks found with `git ls-tree` on each open Release's `rc` branch and on the branches 
  their `branch` keys name; and shows one Task. It works out the Agent Code and refuses, with the 
  reason, when two agents' codes would collide.
- **Decisions:** `AUTO D19`
- **Blocked by:** None
- **Estimate:** 1 session

### T12: `council-task review`
- **Delivers:** when the author first reviews a Task, `council-task review` assigns the next 
  serial for that agent, renames it `<agent-code>-T<serial>`, removes it from the Release Branch, 
  adds it under the new name to the branch its `branch` key names, and sets it `REVIEW`.
- **Decisions:** `AUTO D19`
- **Blocked by:** `T11`
- **Estimate:** 1 session

### T13: `agent-tasking` skill and `make <agent> TASK=`
- **Delivers:** an `agent-tasking` skill that tells agents when to use each `council-task` 
  command and how a Task moves from `DRAFT` to `COMPLETED`, and `make <agent> TASK=<id>`, which 
  starts the session with the fixed prompt to read the Task, report its status and next steps, 
  and wait.
- **Decisions:** `AUTO D19`, `AUTO D25`
- **Blocked by:** `T7`, `T12`
- **Estimate:** 1 session

### T14: Agent Tasking first test case
- **Delivers:** Enoch creates a Task for Jefferson to change the minor-Release numbering in 
  `METHODOLOGY.md` to (X-1).Y.0, with `branch` set to this minor Release's `implementation` 
  branch. Jefferson discovers it, reviews it (rename and move), works it, and sets it 
  `COMPLETED`. The Release's numbering discrepancy note no longer applies.
- **Decisions:** AUTO "Agent Tasking" (first test case)
- **Blocked by:** `T13`
- **Estimate:** 1 session each for Enoch and Jefferson; Operator answers the Task's questions

### T15: Enoch's `start-release` skill
- **Delivers:** a skill with which Enoch starts a finalized Release: copies the plan to the 
  working copy, sets both `description`s and both statuses to `WIP`, and creates and pushes 
  `agent/<release-tag>/rc` and `agent/<release-tag>/intent`, stacking a minor Release's `rc` on 
  the major release's `plans` branch or on the previous minor Release's `rc`. For a major 
  release's Plans, Enoch proposes a Release document for each minor Release. Enoch's 
  `PROFILE.md` maps it to its request.
- **Decisions:** AUTO "Build Workflow", AUTO "Major Release Decomposition", `AUTO D18`, `AUTO D24`
- **Blocked by:** None
- **Estimate:** 1 session

### T16: Enoch's tick skill
- **Delivers:** a skill with which Enoch works out each open Release's state from branches, PRs, 
  statuses, Tasks, and the working copy, keeping no state file, and creates or advances Tasks 
  for the Authors and reviewers of each open step until input or external action is needed. 
  Enoch's `PROFILE.md` says which skill applies to which Event or request.
- **Decisions:** `AUTO D18`, `AUTO D24`
- **Blocked by:** `T12`
- **Estimate:** 1 session

### T17: Enoch's `approving-a-step` skill
- **Delivers:** a skill with which Enoch, after a step's documents are `WIP`, creates the next 
  step's branch and Tasks for its Author and reviewers; the Author's Task includes creating the 
  step's documents from the template with the frontmatter filled in. Until `T28`, Enoch runs it 
  when asked.
- **Decisions:** AUTO "Approving a Step", `AUTO D24`
- **Blocked by:** `T12`
- **Estimate:** 1 session

### T18: Event queue
- **Delivers:** a file queue on the shared volume, one JSON file per Event moving through 
  `pending/`, `running/`, and `done/` or `failed/`, with an Event whose ID was already taken 
  dropped. `done/` Events older than 14 days (configurable) are deleted at start and daily; 
  `failed/` Events are kept.
- **Decisions:** `AUTO D4`, `AUTO D23`
- **Blocked by:** None
- **Estimate:** 1 session
- **Boundaries:** "AUTO / INFRA": supersedes INFRA D7's "Events MUST NOT be persisted"

### T19: Listener service
- **Delivers:** the Listener as a long-running process in its own container, started with the 
  stack, receiving Slack Events as today and appending each to a Slack log on the shared volume, 
  apart from the queue. No container gets the Docker socket. `make start` refuses to start a 
  stack while another stack's Listener is running.
- **Decisions:** `AUTO D3`, `AUTO D16`, `AUTO D29`
- **Blocked by:** `T6`, `T18`
- **Estimate:** 1 session
- **Boundaries:** "AUTO / INFRA": how existing Slack Events are received and routed is unchanged

### T20: `await` reads the Listener's log
- **Delivers:** INTR's `await` reads Slack Events from the Listener's log instead of its own 
  Socket Mode connection, with its interface and filters unchanged.
- **Decisions:** `AUTO D16`
- **Blocked by:** `T19`
- **Estimate:** less than 1 session
- **Boundaries:** "AUTO / INTR"

### T21: Dispatch
- **Delivers:** Dispatch as a long-running process in the stack's devcontainer that takes Events 
  from the queue one at a time; chooses the agent and branch for each from one routing table, 
  moving an unmatched Event to `failed/` with the reason; starts every session through the 
  launcher, in a new git worktree it removes afterwards (removing any left by a crash at start); 
  and writes a record per session, moving a failed session's Event to `failed/` and posting one 
  Slack message. Records older than 14 days are deleted with `done/` Events.
- **Decisions:** `AUTO D8`, `AUTO D10`, `AUTO D21`, `AUTO D22`, `AUTO D23`, `AUTO D31`
- **Blocked by:** `T6`, `T9`, `T18`
- **Estimate:** 2 sessions

### T22: Tick
- **Delivers:** Dispatch enqueues a tick every 30 minutes (configurable). Before starting Enoch it 
  checks without Claude for Tasks in `DRAFT`, `REVIEW`, or `WIP` or pending Events, logging and 
  skipping a tick that finds none, and forces one tick a day (configurable). A tick starts at most 
  one Enoch session, on the lowest-numbered open Release's Release Branch. A headless session 
  notifies the Operator with one Slack `post` naming the Task or PR and what is needed, without 
  `await`.
- **Decisions:** `AUTO D6`, `AUTO D15`, `AUTO D20`, `AUTO D32`
- **Blocked by:** `T11`, `T16`, `T21`
- **Estimate:** 1 session
- **Boundaries:** "AUTO / INTR": uses INTR's `post`

### T23: Launcher, Slack path
- **Delivers:** above 95% with no terminal, the launcher asks once in Slack (`post`, then 
  `await`, 30-minute timeout) while the Event stays in `running/` and the queue waits; on refusal 
  or timeout the Event returns to `pending/` and is not retried until the triggering window's 
  `resets_at`.
- **Decisions:** `AUTO D11`
- **Blocked by:** `T20`, `T21`
- **Estimate:** 1 session

### T24: Health checks
- **Delivers:** the Listener is healthy only while its Slack connection is open and its last 
  GitHub poll (once `T25` exists) succeeded within three intervals; Dispatch only while its 
  heartbeat file is under two minutes old, a running session not counting against it. The 
  container runtime restarts either when unhealthy, and a restarted Dispatch returns `running/` 
  Events to `pending/`.
- **Decisions:** `AUTO D26`
- **Blocked by:** `T19`, `T21`
- **Estimate:** 1 session

### T25: GitHub adapter
- **Delivers:** `council/github.yaml` (Operator Handle to GitHub login, maintained by Operators), 
  and a GitHub adapter in the Listener that polls every 60 seconds (configurable), as the Council 
  GitHub App, open PRs whose base is an `agent/*` branch, keeping its high-water mark on the 
  shared volume. It drops the App's own posts, edits, logins not in the map, and comment-only 
  reviews, and enqueues review comments, approvals, and change requests.
- **Decisions:** `AUTO D5`, `AUTO D27`, `AUTO D33`
- **Blocked by:** `T19`
- **Estimate:** 1 session; Operator adds the login map
- **Boundaries:** "AUTO / INFRA", "AUTO / INTR"

### T26: Answering a question or proposal in a PR comment
- **Delivers:** a comment within an Open Questions or Proposals entry at the PR's head becomes an 
  Event carrying the file, the entry's number, and its full text, and starts a session with the 
  agent named in the entry, or Enoch if that agent no longer holds a role on the file. The 
  session commits and pushes, replies in the comment's thread signed with the Combined 
  Identifier, and records the resolution "in a PR comment". Any other comment gets the "not 
  supported" reply and starts no session.
- **Decisions:** `AUTO D8`, `AUTO D28`
- **Blocked by:** `T21`, `T25`
- **Estimate:** 2 sessions; Operator comments on a test PR

### T27: Change requests
- **Delivers:** a "changes requested" review starts the step's Author with the review's body and 
  comments as the Operator's prompt; it revises, commits and pushes, and replies in the review's 
  thread.
- **Decisions:** `AUTO D8`
- **Blocked by:** `T21`, `T25`
- **Estimate:** 1 session; Operator requests changes on a test PR

### T28: Approval drives the next step
- **Delivers:** a PR approval enqueues the step's Author (or, with no Author Role, the agent that 
  opened the PR), which sets the step's documents `WIP` and pushes, then Enoch's 
  `approving-a-step`, which does not start if the first session fails. In the same change, 
  `commit-and-push` "Watching for Approval", including its check at session start, is removed.
- **Decisions:** `AUTO D9`
- **Blocked by:** `T17`, `T21`, `T25`
- **Estimate:** 1 session; Operator approves a test PR

### T29: Enoch's `incorporating-upstream-changes` skill
- **Delivers:** a skill with which Enoch, when a Release's scope changes and the Operator marks 
  it as new work, sets every existing step document of the Release back to `REVIEW`, holds 
  downstream work, and advances the most-upstream work until the boluses join.
- **Decisions:** AUTO "Use Case: Incorporating Upstream Changes", `AUTO D18`, `AUTO D24`
- **Blocked by:** `T16`
- **Estimate:** 1 session

## Tranches and Sequence
### Tranche A: Release 0.2.0, Complete 0.1.0
- **Tickets:** `T1`, `T2`, `T3`, `T4`
- **Done when:** Release 0.1.0 is completed with `completing-a-release` (its first use, and 
  0.2.0's Validation), its step documents archived.
- **Why this order:** the Release commits to completing 0.1.0 early, so 1.0.0's branches do not 
  stack on an open Release throughout, and 0.2.0 cannot reach `main` until 0.1.0 is completed. 
  The templates are needed by every minor Release's Verification and Validation, starting with 
  0.2.0's.

### Tranche B: Release 0.3.0, Devcontainer, Usage Check, and UAT Isolation
- **Tickets:** `T5`, `T6`, `T7`, `T8`, `T9`, `T10`
- **Done when:** an agent session runs in devcontainer 0 without permission prompts, behind the 
  allowlist, with its own clone and credentials; `make enoch` asks before starting above 95%; 
  the UAT procedures are written; and `T3`'s tag logging on a UAT-form branch is checked by the 
  UAT procedures.
- **Why this order:** sessions without permission prompts speed up every later minor Release, 
  each of which then validates in an isolated devcontainer under UAT Isolation. Usage Check 
  comes earlier than the Release's suggested order because D10 has Dispatch start every session 
  through the launcher, and the statusline needs the image's settings.

### Tranche C: Release 0.4.0, Tasks and Enoch
- **Tickets:** `T11`, `T12`, `T13`, `T14`, `T15`, `T16`, `T17`
- **Done when:** the first test case runs end to end, and Enoch, from a terminal, starts a 
  Release, advances its Tasks, and creates the next step's branch and Tasks after an approval.
- **Why this order:** ticks and approvals (Tranches D and E) act on Tasks and Enoch's skills, so 
  these come before the Listener, ahead of the Release's suggested order. `T14` needs this minor 
  Release's `implementation` branch, which exists by then.

### Tranche D: Release 0.5.0, Listener and Dispatch
- **Tickets:** `T18`, `T19`, `T20`, `T21`, `T22`, `T23`, `T24`
- **Done when:** with the stack running, a tick starts Enoch only when there is possibly work, 
  every session is recorded, `await` receives replies through the Listener, and killing either 
  service restarts it without losing Events.
- **Why this order:** Dispatch needs the devcontainer and launcher (Tranche B) and, for ticks, 
  Tasks and Enoch's tick skill (Tranche C). The GitHub adapter (Tranche E) runs inside the 
  Listener.

### Tranche E: Release 0.6.0, GitHub Interaction and Approving a Step
- **Tickets:** `T25`, `T26`, `T27`, `T28`, `T29`
- **Done when:** an Operator answers a question, requests changes, and approves a step in GitHub, 
  and each starts the right session with no one starting it by hand.
- **Why this order:** it builds on every earlier Tranche, and 1.0.0's UAT, which follows it, 
  exercises all of it end to end, including incorporating upstream changes.

## Dependencies
- Enoch proposes a Release document in `council/releases/` for each of 0.2.0 through 0.6.0 and 
  creates them at an Operator's request ("Major Release Decomposition"). 0.2.0's `rc` stacks on 
  `agent/1.0.0/plans`, and each later minor Release's on the previous one's.
- 0.1.0 is completed from a worktree of `agent/0.1.0/rc`, with 0.2.0's tooling (`T4`, AUTO 
  "Completing a Release").
- After 0.1.0 is completed, Enoch retargets PR #10 to `main` (Release 1.0.0, "Included Work").
- Operator actions: running Docker and logging in to Claude in each devcontainer (`T5`, `T6`, 
  `T8`); the Slack approval and codeowner approvals for completing 0.1.0 (`T4`); the GitHub login 
  map (`T25`); test comments, change requests, and approvals on PRs (`T26`-`T28`).
- External services: the Council GitHub App, the Slack app and channel configured for 0.1.0, and 
  a Claude login per devcontainer.
- `T20` changes INTR's `await` and `T18`/`T19` INFRA's Listener, as "AUTO / INFRA" and 
  "AUTO / INTR" allow.

## Risks
- If headless sessions do not run the statusline (`T8`), the usage cache is only refreshed by 
  terminal sessions, and Usage Check needs another design before `T21`.
- If the in-container firewall does not work under Docker on the Operator's Mac (`T5`, `T8`), 
  D7 needs another design before any devcontainer work proceeds.
- Completing 0.1.0 from a worktree (`T4`) is the first use of `WORKTREE`, and it commits and tags 
  a real Release Branch with no test-repository run first, as a one-time Dogbowl exception 
  (Release 0.2.0, "Validation"). A bad commit or tag would land on `agent/0.1.0/rc`, and tags are 
  not moved or deleted; `make complete-release` checks its preconditions and changes nothing if 
  any fail.
- `T21`, `T26`, and the whole of Tranche D are the largest and least certain estimates.
- As a canary, each step may find gaps that become AUTO Proposals and change later tickets.

## Open Questions

## Proposals

## Discussion

## Future
