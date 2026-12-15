---
name: council-automation
code: AUTO
status: REVIEW
description: >-
  Automate work and streamline agent-operator interactions.
---
# Council Automation

## Overview
Structure Council Methodology to automate work and streamline agent-operator interactions by:
 - Establishing the conditions for allowing agents more autonomy
 - Establishing a clear process for ensuring an agent can know which tasks are "next" to do
 - Enable agents to make progress on their tasks and then:
   - Leave artifacts for other agents to process as tasks
   - Surface feedback/input needs to Operator(s)

## Development "Canary" Context
This project is a "canary" project in the sense that it is both something we want to do, but 
also a project intended to surface and address gaps in our workflow.

Because what is proposed here represents methodology changes, it is expected that many features 
and needs here will conflict with prior instructions, settings, and rules. Where such 
contradictions are identified:
 - Do not "work around" gaps and limitations, stop and identify them - they represent the work that 
   needs to be done in this project
 - When limitations are encountered, don't reason from the standpoint of "Methodology does not 
   allow" but from the standpoint of "Methodology does not yet support". For **this 
   project only**, proposals to resolve issues should assume that the Methodology needs to 
   change, not the intended action. 
 - For **this project only** skip adding items to Open Questions when contradictions with 
   existing Methodology are encountered and add a Proposal instead.
 - Where there are questions that relate to understanding or disambiguating intent, add Open 
   Questions as usual.

## Features Needed
### Devcontainer
 - `make setup` creates docker/docker-compose file(s) that defines a devcontainer for 
   working in a Council Methodology repo.  
 - `make start INDEX=<number>` starts a devcontainer, with default INDEX being 0
 - `make exec INDEX=<number>` starts a CLI session in devcontainer #X, with 0 being default
 - `make <agent> LOCAL=0 INDEX=<number> TASK=<task-identifier>` commands start an agent CLI session:
   - If LOCAL is 0 (default), session starts in devcontainer #X, with 0 being default
   - If LOCAL is 1, session starts in pwd; this option should only be permitted for Jefferson 
     and Enoch
   - If TASK is set (optional arg) then agent is loaded with an initial prompt that initiates 
     discussion on the status and next steps for the identified Task (see Agent Tasking)
 - Default permission grants to configure the devcontainer with that are far more permissive 
   than what would be appropriate for a user's computer
 - Devcontainers should:
   - Use their own git clone or worktree
   - Use their own credentials (GitHub App key, Slack tokens, Claude login, etc)
   - Be configured by env vars where practical
   - Start with network access limited to an allowlist, despite permissive approach to 
     devcontainer contents

### Agent Tasking
 - Define a "Task" artifact that is created by an Operator or agent (owner), assigned to a specific 
   agent (author) and reviewable by one or more agents (reviewers). 
 - Task frontmatter should include `owner` (str), `author` (str), and `reviewers` (array of str).
 - Task artifacts are added to `council/artifacts/000_tasks/<author-name>/`
   - The Task artifact file name is in the form: `<release-tag>-<task-identifier>`
   - When a Task is created:
     - Agent Code is determined by the `agent-code` setting in the agent `PROFILE.md` or (if 
       none exists) by using the first three letters of the agent's name. If two agents have the 
       same first three letters (e.g., Hamilton and Hambone) and neither has an agent-code 
       assigned, inform Operator that Tasks can not be created for the newer agent until an 
       agent-code has been configured.
     - Task Identifier is determined by taking the first 6 bytes (48 bits) of a SHA-256 digest of 
       the Task contents and encoding it in URL-safe Base64
   - When a Task is first reviewed by the Author agent:
     - Task Identifier is updated to `<agent-code>-T<serial-identifier>`
     - Task file name is changed accordingly
 - Task serial identifiers are not repeated for a given agent, but the name numbers MAY be used 
   for different agents, e.g.: HAM-T10 and ENO-T10 are fine
 - Task artifacts follow a DRAFT -> REVIEW -> ACTIVE -> COMPLETED workflow as follows:
   - Owner (Operator or Agent) creates a Task with status DRAFT
   - Author discovers (or is instructed to look at) new DRAFT Task, sets its status to REVIEW and 
     reviews the document, adding annotations as normal. When review is completed, it notifies 
     the owner:
     - When owner is an agent:
       - If owner has started author agent session, results may be reported directly back
       - If agent has been started standalone, notification is made by creating a Task for the 
         owning agent that notes the addition of Open Questions and/or new Proposals
     - When owner is an operator, notification is made by sending operator a message. In the 
       future, we will define multiple ways to notify operators. For now, assume that operator 
       notification is made by Slack message
   - (Session C0[, C1, C2, ...]) Owner (agent or operator) views Open Questions and Proposals 
     and instructs Author agent how to proceed. In the case of an agent owner, such instructions 
     will take the form of an additional DRAFT Task. Author agent reviews new instructions and 
     asks new questions as-needed, notifying owner of new questions/proposals as before.
   - When Author is able to proceed on a Task, its status is set to ACTIVE and work begins. 
   - When Author has completed the work described by a Task and there are no Open Questions or 
     Proposals, author sets Task `status` COMPLETED.
   - Once a Task has been set to COMPLETED, no agent may modify it.

### Enoch
Enoch is the agent that conducts work orchestration. Enoch's primary responsibilities are:
 - Tracking the state of development for each project, release, step, etc
 - Branch creation and management, including:
   - Creating branches
   - Tagging branches (rc and release)
   - Merging PRs
 - Determining work capacity (e.g., checking if tokens available before starting work)
 - Prompting agents to do specific work (e.g., creating Tasks for Review Role agents to conduct 
   Verification on an rc) and report back directly
 - Prompting agents to advance general work - review all DRAFT / REVIEW / ACTIVE Task artifacts 
   and advance work in each until further input or external action is needed

### Slack Listener and Dispatch
Update the Slack "Listener" to make it robust and long-running. 
 - Run Listener as a long-running process, not in an agent session
 - Run Dispatch as a long-running process (MCP service?), not in an agent session
 - Launch Listener and Dispatch with devcontainer startup
 - Implement a "health" endpoint for both and restart either if they fail 

### Build Workflow
 - Operator creates Project document(s) in `council/projects`
 - Operator and Enoch refine Project documents
 - Enoch proposes how to add/update Release document(s)
 - Operator acts on proposals
 - Operator and Enoch refine Release documents
 - Release documents are finalized (set ACTIVE)
 - Enoch tracks progress of methodology steps taken on Releases and creates Tasks to prompt 
   Author and Reviewer agents to take needed action for each open step

### Use Case: Incorporating Upstream Changes
 - Projects MAY (and frequently **will**) change while work is already underway
 - While work on a Release is underway, Enoch tracks the status of the Release document. If the 
   Release document changes such that the scope of work for the Release changes:
   - Enoch should limit/de-prioritize any downstream work on the Release
   - Enoch should prioritize work necessary to allow work on the new scope to "catch up" to the 
     existing state of work.
 - It's conceivable that there could be boluses of work underway for a given Release at several 
   different steps at once. The general process is:
   - Don't continue "downstream" work if "upstream" work is in progress
   - Continue with "upstream" work until it can be merged/committed with "downstream" work and 
     both boluses can continue together
 - Example
   - Release X.Y.0 has three boluses of work open:
     - (A) is in implementation
     - (B) is in planning
     - (C) is in intent
   - Enoch prioritizes moving (C) forward to planning while not advancing (B)
   - (C) enters planning phase, at which point there are two boluses:
     - (A) is in implementation
     - (B+C) is in planning
   - If an Operator were to include new scope in the X.Y.0 Release document, we now have three 
     boluses again:
     - (A) is in implementation
     - (B+C) is in planning
     - (D) is in intent
   - This process could continue iteratively, but assuming no further scope changes, the process 
     from here would be:
     - Move (D) forward to planning and reduce to two boluses:
       - (A) is in implementation
       - (B+C+D) is in planning
     - Move (B+C+D) forward to implementation, creating one bolus: (A+B+C+D)
     - Proceed with methodology as usual once there is only one open bolus of work on a Release

## Features In Progress

## Features Built

## Open Questions

## Proposals
- **P2** Give Tasks their own status rules: a row in `FRAMEWORK.md` "Status" for
  `council/artifacts/000_tasks/` (`DRAFT`, `REVIEW`, `ACTIVE`, `COMPLETED`, `AGENT-IGNORE`), and
  let agents set the Task statuses as lines 76-95 describe. Today agents set only the statuses
  `METHODOLOGY.md` assigns and create files at `REVIEW` (`FRAMEWORK.md` "Status"). (@dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 12:08)
- **P3** Give a Task's `author` and `reviewers` roles on the work the Task describes, not only on
  the Task file (which P1 covers): e.g. the Author Role on the files the Task names, or on its
  step's files, in `council/ROLES.md`. Roles now come only from the branch name and named grants,
  so a Task assignment gives no role on the files the work changes. (@dylrei :: Jefferson 0.1.0 /
  Claude Opus 5.5 2026-12-15 13:18)
- **P4** Keep Tasks in one place all sessions share, e.g. a dedicated `agent/tasks` branch or
  `main`, with `commit-and-push` rules for it. A Task committed on a step branch is invisible to
  sessions on other branches and devcontainers, so discovery (line 78) fails. (@dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 12:08)
- **P5** Give Enoch the Git grants its role needs (lines 100-103): creating branches and tags beyond
  the current step and release-candidate rules, and merging approved PRs, as carve-outs in
  `council/ROLES.md` "Git Access" and `commit-and-push` "Merging Branches", which now forbid agents
  from merging PRs or into parent branches. Merging to `main` still needs codeowner approval under
  the branch ruleset. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 12:08)
- **P6** Use a Release status for "finalized" (line 123). Releases have no `ACTIVE` status
  (`DRAFT`, `REVIEW`, `WIP`, `TESTING`, `RELEASED`); either add one, or define finalized as an
  existing value (e.g. Accepted `REVIEW`, before `WIP`). (@dylrei :: Jefferson 0.1.0 / Claude Opus
  5.5 2026-12-15 12:08)
- **P7** Run exactly one Listener (lines 111-114), in its own container or a designated one, not one
  per devcontainer: Slack Socket Mode spreads events across open connections, so each event reaches
  only one of several Listeners. Run Dispatch as a plain long-running process that starts headless
  agent sessions (`claude -p`) in a devcontainer, rather than an MCP service (agents call MCP
  servers; Dispatch starts agents), and use the container runtime's health check and restart policy
  for line 115. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 12:08)
- **P8** Support revising Accepted documents and naming boluses (lines 127-159). Stacked branches
  already carry new upstream work down, but a step document is `ACTIVE` once Accepted and cannot be
  revised (`METHODOLOGY.md` Q6). Define how an `ACTIVE` document is reopened (or a new document per
  bolus, e.g. a suffix), and how Enoch identifies a bolus and knows when two have merged. (@dylrei
  :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 12:08)
- **P9** Check Claude usage before starting Enoch (line 104). Claude Code gives plan usage only to
  a running session: its statusline command receives `rate_limits.five_hour` and
  `rate_limits.seven_day`, each with `used_percentage` and `resets_at`
  (code.claude.com/docs/en/statusline); no CLI command or API reports it to a script before launch.
  So:
  - A statusline script (`scripts/usage-cache`), set in every devcontainer's Claude settings,
    writes the `rate_limits` object and the time to a usage cache file for that Claude login (e.g.
    `$COUNCIL_USAGE_CACHE`), at no token cost.
  - A launcher (`scripts/launch-agent enoch`, used by `make enoch` and by Dispatch) reads the cache
    and takes the highest `used_percentage` among windows whose `resets_at` has not passed.
  - Above 95%, the launcher asks the Operator for permission before starting: at the terminal when
    there is one, otherwise in Slack with INTR's `post` and `await`. A refusal or no reply means
    Enoch does not start.
  - With no cache, or only expired windows, the launcher starts Enoch: the session's first response
    refreshes the cache, and a session that hits its limit stops with a usage-limit error anyway.
  - Limits: the data is only as fresh as the last session's statusline update, and whether headless
    (`claude -p`) sessions update it is not documented. The same launcher can guard every agent,
    not only Enoch. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:10)

## Discussion
- Resolved by the Operator in session: every Task belongs to a Release, so the `<release-tag>-`
  file name prefix (line 62) always applies. Work that does not concern a Release is done in CLI
  sessions that do not create Tasks. (Q1, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15
  13:09)
- Resolved by content update. Lines 63-75: a Task is first named by a 48-bit SHA-256 digest of its
  contents, then renamed `<agent-code>-T<serial>` when its Author first reviews it, so only the
  Author assigns serials; the agent code comes from a new `agent-code` key in `PROFILE.md`, or the
  first three letters of the name, and a collision is reported to the Operator. (Q2, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:09)
- Resolved by content update. Lines 50-55: each devcontainer uses its own clone or worktree and its
  own credentials, is configured by env vars where practical, and starts with network access
  limited to an allowlist. (Q3, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:09)
- Resolved by the Operator in session: Enoch is started by a script that first checks Claude usage
  and asks the Operator for permission when usage is above 95% for the current period. Writing this
  is P9. (Q4, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:10)
- Adopted. `owner` may now be an agent's `name` or an Operator Handle; an owned file MAY have
  `author` (Author Role) and `reviewers` (Review Role), and other agents hold only the Read Role on
  it; files without `owner` follow `council/ROLES.md`. Changed: `COUNCIL.md`, `council/ROLES.md`
  "Owned Files", `FRAMEWORK.md` "Frontmatter", `council-annotation`, and the frontmatter
  validation, with tests. (P1, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:22)

## Future
