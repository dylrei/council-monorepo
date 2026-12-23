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

These rules also govern work on any Release that includes AUTO work, and on its minor Releases: a 
gap found in any step becomes a Proposal here, not an Open Question in the step's document.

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
 - For **this project only** when intent is refined (e.g. by answering a question or rejecting a 
   proposal), don't record that in Discussion only - add a proposal to make that intention more 
   obvious in the content being reviewed.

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
     discussion on the status and next steps for the identified Task (see Agent Tasking), and the 
     session runs in that Task's clone. `LOCAL=1` with `TASK` is refused, since that clone is in a 
     devcontainer
 - The `make` targets that run `docker compose` keep Docker Desktop's hints out of their output 
   (`DOCKER_CLI_HINTS=false`), so that only the launcher's own message explains a refusal
 - A `make` target that needs `docker` first checks that it is there. When it is missing (e.g. inside 
   a devcontainer), the target says so and that the command runs on the host, and an error from 
   `docker compose ps` is shown, not reported as "not running"
 - The image includes a text editor, `vim`, so the Operator can edit files in a devcontainer shell
 - The Operator can get text copied in a devcontainer session (Claude Code's `/copy`) into the host's 
   clipboard every time: `make copy INDEX=<n>`, run on the host, puts the text `/copy` last saved in 
   the container on the host's clipboard, whatever the terminal
 - `council-task` and Dispatch are installed in the image, so every session uses one version of them
 - A devcontainer's clone has its git submodules initialized at their pinned commits, both when it 
   is first cloned and when an existing clone is reused, so agent sessions have the external 
   skills their `PROFILE.md` names
 - An allowlisted host stays reachable when its addresses change while the container runs, and 
   every other host stays blocked: a root process re-resolves the allowlist every 30 seconds, opens 
   the new addresses in the firewall, and then writes them to `/etc/hosts`. It is restarted when it 
   stops, and never closes a host's last known addresses (0.4.0 AUTO D6, which changes 0.3.0 AUTO 
   D3). Agent sessions MUST NOT run behind the changed firewall until the Operator decides it has 
   been shown to work, after a live check in a rebuilt devcontainer with no agent session running; 
   until then, they use the current one
 - Default permission grants to configure the devcontainer with that are far more permissive 
   than what would be appropriate for a user's computer
 - Devcontainers should:
   - Use their own git clone or worktree
   - Use their own credentials (GitHub App key, Slack tokens, Claude login, etc)
   - Be configured by env vars where practical
   - Start with network access limited to an allowlist, despite permissive approach to 
     devcontainer contents
 - `INDEX=0` is the default devcontainer, including for sessions Dispatch starts. More 
   devcontainers are expected (e.g. for Validation testing); their use cases will be filled in 
   later, and no other constraints are set now

### GitHub Interaction Support
There are two primary motivations for capturing questions and proposals in documents that are 
committed to the repo:
 - Good record-keeping and design history-keeping
 - Enabling operators to interact with questions and proposals via GitHub comments

Support interactions via GitHub by:
 - Watching PRs that target `agent/*` branches for new comments and approvals through the one
   Listener ("Listener and Dispatch"): a GitHub adapter turns new PR review comments and approvals
   into Events (approvals drive "Approving a Step"), as the Slack adapter does for messages.
   Devcontainers accept no inbound connections, so the adapter polls the GitHub API as the Council
   GitHub App (or receives webhooks through a relay). Dispatch starts the agent session; sessions
   started this way go through the usage check ("Usage Check"), and while Enoch runs one session at
   a time, Dispatch queues further comments
 - Acting only on comments from Operators: each Operator Handle is mapped to a GitHub login (e.g. 
   in a `council/github.yaml`, as `council/slack.yaml` maps them to Slack IDs), and comments from 
   any other GitHub account are ignored. The repository is public, and a comment becomes a prompt
 - Notice when a comment has been made on a line that is part of a question or proposal. 
   Operators comment on a question or proposal only in the PR for the step in which it was made, 
   on its lines in that PR's diff; comments on questions or proposals outside the diff are not 
   supported
 - For now, an Operator's comment that is not on a question or proposal gets a threaded reply 
   that it is not supported, and no session is started for it
 - Start a session with the agent that made that question, provide it with the context of which 
   question or proposal the comment pertains to, and give it the comment content as a prompt from 
   the operator who added the comment. If that agent no longer holds a role on the file on that 
   branch, the session is started with Enoch instead, as the fall-through agent
 - Proceed as you would in a CLI session, except:
   - Always run commit-and-push after making changes, including file annotations
   - If there is feedback or clarification to provide the operator, add it as a GitHub PR 
     comment, threaded below the operator's comment (the API's reply endpoint, through 
     `scripts/agent-gh`), signed with the Combined Identifier, whose Operator Handle comes from 
     the commenter's GitHub login. The session is headless, so any question for the Operator 
     goes in that thread
   - Record resolutions in Discussion as "Resolved (or Adopted) by the Operator in a PR comment", 
     with the comment's link (`council-annotation`)
 - GitHub comments may only be used to answer questions, move questions to Future, or adopt, 
   reject, or table proposals, though in each case they can also provide additional instructions 
   as to how to proceed
 

### Agent Tasking
 - Define a "Task" artifact that is created by an Operator or agent (owner), assigned to a specific 
   agent (author) and reviewable by one or more agents (reviewers). 
 - Task frontmatter should include `owner` (str), `author` (str), `reviewers` (array of str), and 
   `branch` (str): the branch where the Task's work is done, e.g. 
   `agent/<release-tag>/implementation`.
 - A Task's `owner`, `author`, and `reviewers` pertain only to the Task file itself and to who is 
   notified, informed, or prompted with next steps. A Task grants no other role or permission, 
   through its frontmatter or its content. An agent that lacks the role or permission to do a 
   Task's work MUST report that failure (e.g. to the Task's `owner`, as it reports review results).
 - Every Task belongs to a Release. Work that does not concern a Release is done in CLI sessions 
   that do not create Tasks.
 - Open Tasks are kept in a small database, not in git, so the repository holds their records but 
   does not carry messages between agents:
   - The store is one SQLite database on a Docker volume that every devcontainer mounts. A UAT uses 
     its own database, removed at cleanup, so its Tasks never mix with real ones
   - Agents and Operators reach it only through `council-task`: create, list, show, review, ask, 
     answer, change status, and export. Nothing else reads or writes it, so it can be replaced 
     later (e.g. by Postgres, or with a message broker added) without changing how agents work. A 
     host session (`LOCAL=1`) runs the command in a devcontainer
   - Revisit a broker when agents run on several machines or other systems send work
   - If the database is lost, only Tasks not yet exported are lost, since decisions go in the step 
     documents. A new database continues each agent's serials from the exported files
 - A Task is named `<agent-code>-T<serial-identifier>` when it is created. Agent Code is determined 
   by the `agent-code` setting in the agent `PROFILE.md` or (if none exists) by using the first 
   three letters of the agent's name. If two agents have the same first three letters (e.g., 
   Hamilton and Hambone) and neither has an agent-code assigned, inform Operator that Tasks can not 
   be created for the newer agent until an agent-code has been configured.
 - Completed Tasks are committed to the repository as records, once each:
   - At the end of each step, in the closing work before `commit-and-push`, the step's Author runs 
     `council-task export`. It writes each `COMPLETED` Task of the Release that is not yet exported 
     to `council/artifacts/000_tasks/<author-name>/<release-tag>-<agent-code>-T<serial>.md`, with 
     its questions, answers, and status history. A Task still open is left for a later export
   - At the end of the Release, before `make complete-release`, Enoch exports and commits the rest, 
     and stops and tells the Operator if any Task of the Release is still open. No Task is made for 
     the completion itself, whose record is the `rc` PR
 - Dispatch runs one agent session at a time, from Release 0.4.0 ("Listener and Dispatch"). The 
   Operator can also start one at a terminal (`make <agent> TASK=<id>`), beside one Dispatch runs
 - `council-task` also shows the Tasks Dispatch is holding, and why Dispatch is not starting anything
 - Every open Task waits for exactly one of: its author, its owner, the Operator, or other named 
   Tasks to be completed. `council-task` refuses a wait that would make Tasks wait for each other in 
   a circle
 - A Task family is a Task and every Task created from it, directly or not
 - `council-task` records who acted: the agent the session was started for or, where no agent is 
   named, the Operator. An agent in a terminal session MAY record the Operator's words for them 
   (`--operator @<handle>`). In a session Dispatch started, every Operator act is refused
 - A session claims its Task until it ends, so no second session starts on it. A claim left by a 
   crash or a restart is cleared, and the Task is held
 - `reviewers` is a record only: a reviewer's work is always a Task of its own
 - Task serial identifiers are not repeated for a given agent, but the name numbers MAY be used 
   for different agents, e.g.: HAM-T10 and ENO-T10 are fine
 - Task artifacts follow a DRAFT -> REVIEW -> WIP -> COMPLETED workflow as follows:
   - Owner (Operator or Agent) creates a Task with status DRAFT
   - Author discovers (or is instructed to look at) new DRAFT Task, sets its status to REVIEW and 
     reviews the document, adding annotations as normal. When review is completed, it notifies 
     the owner:
     - When owner is an agent, the Open Questions and Proposals are added to the Task itself, which 
       then waits for its owner. If the owner started the author's session, results may be reported 
       directly back
     - When owner is an operator, notification is made by sending operator a message. In the 
       future, we will define multiple ways to notify operators. For now, assume that operator 
       notification is made by Slack message, from Release 0.5.0. In Release 0.4.0 no message is 
       sent: the Operator finds the Tasks waiting for them with `council-task`
   - (Session C0[, C1, C2, ...]) Owner (agent or operator) views Open Questions and Proposals 
     and answers them on the Task, which then waits for its Author. Author agent reviews the 
     answers and asks new questions as-needed, notifying owner of new questions/proposals as before.
   - When Author is able to proceed on a Task, its status is set to WIP and work begins. 
   - When Author has completed the work described by a Task and there are no Open Questions or 
     Proposals, author sets Task `status` COMPLETED.
   - Once a Task has been set to COMPLETED, no agent may modify it.
 - First test case: `council/repos/council/METHODOLOGY.md` still names a major release's minor 
   Releases X.Y.0 ("Plans and Schedules", "Release"), where "Major Release Decomposition" now says 
   (X-1).Y.0. Enoch, as `owner`, creates a Task for Jefferson (`author`), who holds the Author 
   Role on `METHODOLOGY.md`, to make that change. Its `branch` is the `implementation` branch of 
   the minor Release that builds Agent Tasking, which already exists, so Jefferson commits and 
   pushes without creating a branch. The Task exercises creating a Task in the database, 
   Dispatch starting its author, a question and its answer, the DRAFT -> REVIEW -> WIP -> COMPLETED 
   workflow, the export to the repository, and an author who has no step role and relies on a 
   standing grant (a Task grants none). Until then, `METHODOLOGY.md` and AUTO disagree on 
   minor-Release numbering; Release 1.0.0 tolerates this, and AUTO applies

### Enoch
Enoch is the agent that conducts work orchestration. Enoch's primary responsibilities are:
 - Tracking the state of development for each project, release, step, etc
 - Branch creation and management, including:
   - Creating branches
   - Tagging branches (rc and release)
   - Merging PRs, once a codeowner has approved them; Enoch never pushes directly to `main`
 - Determining work capacity: Enoch is started by a launcher that checks Claude usage for the 
   current period and asks the Operator for permission when usage is above 95%
 - Creating a step's Tasks together when the step starts: one for the Author, one for each reviewer, 
   waiting for the Author's, and one for Enoch to check for acceptance, waiting for the reviewers'. 
   In Implementation, the Author gets one Task per ticket in the Plans, each waiting for those that 
   block it, then one for the final review
 - Prompting agents to do specific work (e.g., creating Tasks for Review Role agents to conduct 
   Verification on an rc) and report back directly
 - Prompting agents to advance general work - review all DRAFT / REVIEW / WIP Task artifacts 
   and advance work in each until further input or external action is needed
 - If Enoch cannot do something under the current settings or environment (e.g. merging a PR when 
   run with `LOCAL=1`, where the local settings deny merging), it identifies that inability and 
   asks the Operator how to proceed

### Usage Check
Claude Code gives plan usage only to a running session: its statusline command receives 
`rate_limits.five_hour` and `rate_limits.seven_day`, each with `used_percentage` and `resets_at`. 
No CLI command or API reports it to a script before launch. So:
 - A statusline script (`scripts/usage-cache`), set in every devcontainer's Claude settings, writes 
   the `rate_limits` object and the time to a usage cache file for that Claude login (e.g. 
   `$COUNCIL_USAGE_CACHE`), at no token cost
 - A launcher (`scripts/launch-agent <agent>`, used by `make enoch` and by Dispatch) reads the cache 
   and takes the highest `used_percentage` among windows whose `resets_at` has not passed
 - Above 95%, when there is a terminal, the launcher asks the Operator for permission there before 
   starting; a refusal means the agent does not start
 - With no terminal (a session Dispatch starts), the launcher never asks. It starts nothing, and the 
   Task or Event waits:
   - above 95%, until the window that triggered the check has reset
   - when the cache is missing or more than 5 hours old, until an interactive session refreshes it

   Release 0.4.0 builds this and shows the reason in Dispatch's output. Release 0.5.0 adds notifying 
   the Operator with one INTR `post`. Both record it as a departure from 1.0.0 AUTO D11
 - At a terminal, with no cache, or only expired windows, the launcher starts the agent: the 
   session's first response refreshes the cache, and a session that hits its limit stops with a 
   usage-limit error
 - The cache is only as fresh as the last interactive session's statusline update: headless 
   (`claude -p`) sessions do not update it (0.3.0 LC6)
 - The launcher's threshold can be tested without a running session's statusline overwriting the 
   test values: `COUNCIL_USAGE_CACHE=<path> make enoch` reads that cache for the one command, in a 
   devcontainer as it already does with `LOCAL=1`
 - From a terminal, only `make enoch` uses the launcher; other `make <agent>` commands do not. 
   Dispatch starts every session through the launcher, whatever the agent

### Listener and Dispatch
Update the "Listener" to make it robust and long-running, receiving events from Slack and 
GitHub ("GitHub Interaction Support"). 
 - Run Listener as a long-running process, not in an agent session
 - Run exactly one Listener, in its own container (or one designated container), not one per 
   devcontainer: Slack Socket Mode spreads events across open connections, so each event would 
   reach only one of several Listeners
 - Run Dispatch as a plain long-running process, not in an agent session and not as an MCP 
   service: agents call MCP servers, while Dispatch starts agents, as headless sessions 
   (`claude -p`) in a devcontainer
 - Release 0.4.0 builds a minimal Dispatch: it watches the Task database for a Task that waits for 
   an agent (a new one, or one just answered) and starts that agent through the launcher, one 
   session at a time. The Event queue, the Listener, GitHub Events, ticks, session records, and 
   health checks stay in Release 0.5.0, which extends it
 - The limit of one session at a time covers only sessions Dispatch starts. A terminal session MAY 
   run beside one
 - Every session on a Task, from Dispatch or a terminal, works in a local clone made for that Task, 
   with its submodules, apart from the main checkout (0.4.0 AUTO D8, replacing 1.0.0 AUTO D22's 
   worktrees). The clone is removed once it is clean and pushed. Otherwise it is kept, the Task is 
   held, and the work continues in it
 - A session Dispatch starts on a Task that needs the Operator present does what it can alone, 
   records its questions, and leaves the Task waiting for the Operator, who continues it at a 
   terminal. Waiting for the Operator counts as moving the Task forward
 - A Task MUST be held until the Operator releases it when a session on it, from Dispatch or a 
   terminal, fails or ends without moving the Task forward: it is neither `COMPLETED` nor waiting for 
   something other than that agent
 - Dispatch MUST hold a Task family after 8 sessions (configurable) without the Operator. Any act of 
   the Operator on one of its Tasks starts the count again
 - Dispatch starts the Task that has waited longest, ends a session after 4 hours (configurable) and 
   holds its Task, and keeps each session's output in a log file for 14 days
 - Only one Dispatch runs on a Task database. Devcontainer 0 and the staging devcontainer each run 
   one, on their own databases, and the Operator turns the real one off during a UAT
 - The Operator controls Dispatch with a switch that starts off and survives restarts, without 
   stopping the devcontainer: `make dispatch-on`, `make dispatch-off` (lets the running session 
   finish), and `make dispatch-off NOW=1` (ends it at once and holds its Task)
 - Launch Listener and Dispatch when the devcontainers are started (e.g. as services in the same 
   docker-compose file)
 - Nothing in AUTO waits on a Slack reply, so `await` reading Slack Events from the Listener (1.0.0 
   AUTO D16) is dropped unless something else still needs it. Release 0.5.0 records the departure
 - Give both a health check, and restart either if it fails, using the container runtime's 
   health check and restart policy

### Build Workflow
 - Operator creates Project document(s) in `council/projects`
 - Operator and Enoch refine Project documents
 - Enoch proposes how to add/update Release document(s)
 - Operator acts on proposals
 - Operator and Enoch refine Release documents
 - Operator finalizes Release documents, and Enoch starts the Release (`start-release`): it copies the plan 
   `council/releases/release-<tag>.md` to the working copy in `council/artifacts/010_releases/`, 
   sets each file's `description` ("plan file" / "working copy") and both statuses to WIP, and 
   creates and pushes `agent/<release-tag>/rc` and `agent/<release-tag>/intent`
 - Enoch tracks progress of methodology steps taken on Releases and creates Tasks to prompt 
   Author and Reviewer agents to take needed action for each open step

### Use Case: Incorporating Upstream Changes
 - Projects MAY (and frequently **will**) change while work is already underway
 - While work on a Release is underway, Enoch tracks the status of the Release document. If the 
   Release document changes such that the scope of work for the Release changes:
   - Enoch should limit/de-prioritize any downstream work on the Release
   - Enoch should prioritize work necessary to allow work on the new scope to "catch up" to the 
     existing state of work.
 - When an Operator decides that the new scope is new work to be integrated with existing 
   Release-related work, the Operator (or Enoch, at the Operator's request) sets the Release 
   document to a status other than WIP or TESTING (e.g. REVIEW). Enoch then sets every existing 
   step document of the Release from WIP to REVIEW: all existing Release work is no longer 
   approved
 - No special process is needed to integrate new assumptions: reviews are conducted again as the 
   most-upstream scope passes into each step, integrating with (and updating) everything that came 
   before
 - The Release and each step document return to WIP the usual way. Downstream work continues once 
   every step document upstream of it is WIP again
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

### Major Release Decomposition
When a Release document exists for a "major" release (X.0.0), we can perform Intent and Design 
Choice steps for the whole release, but Plans should decompose that work into "minor" Releases, 
tagged (X-1).Y.0 and continuing from the highest (X-1).Y.0 tag already used (e.g. 1.0.0 
decomposes into 0.2.0, 0.3.0, ...), to be built and released in sequence.
 - When the major release's Plans are approved, Enoch proposes a Release document in 
   `council/releases/` for each minor Release the Plans define, and creates them at an 
   Operator's request
 - The major release runs only Intent, Design Choices, and Plans before its minor Releases, and 
   only Verification and Validation after the last one; it has no `requirements` or 
   `implementation` branch. Between its Plans and its Verification, the next step is always a 
   minor Release's
 - Each minor Release runs every step, and MUST have its own Intent, Design Choices, and Plans 
   documents. Each document evaluates whether the minor Release's narrower scope calls for 
   different goals, choices, or plans than the major release's Accepted document, refers to that 
   document for whatever does not change, and records the evaluation and its evidence. A document 
   that finds nothing changes says so, with that evidence, and is approved by PR like any other. 
   (A narrower scope might lead to different decisions; even when it does not, the record shows 
   that this was checked. `METHODOLOGY.md` "Intent" makes this a rule for every Release and every
   step it runs.) Where a major release's documents say its minor Releases use them "as they
   are", that means the minor Release's own documents refer to them, not that the minor Release
   has none.
 - Every minor Release's `rc` branch stacks on the major release's `plans` branch, created from 
   it once the previous minor Release is completed, so it holds every earlier minor Release 
   (PARK P8)
 - A completed minor Release's Release Branch merges back into the major release's `plans` 
   branch, with a merge commit, as "Completing a Release" describes, not into `main`; the major 
   release's Intent, Design Choices, and Plans documents reach `main` only when the major release 
   is completed
 - The major release stays WIP, and is Verified, Validated, and tagged only after its last minor 
   Release is completed; its `verification` branch stacks on its `plans` branch after that

This canary project is a major release and should be decomposed accordingly.

### Release and Testing "Dogbowl" Sequencing
When decomposing this project into minor releases, consider how the sequencing of releases might 
make earlier features available to develop later features. The Plans document orders the minor 
Releases with this in mind and records the reason for the order.

### Archive a Release's Step Documents
`make complete-release TAG=<release-tag>`, after it sets the step documents to `COMPLETED` and 
before it commits and tags, moves each one with `git mv` from 
`council/artifacts/<step-folder>/<file>` to 
`council/releases/released/<release-tag>/<step-folder>-<file>` (e.g. 
`council/artifacts/020_intent/0_1_0-INFRA.md` → 
`council/releases/released/0.1.0/020_intent-0_1_0-INFRA.md`). The move is part of the one 
"Complete Release" commit and is restored with everything else if a later step fails. The Release 
working copy stays in `council/artifacts/010_releases/`, and the moved documents' content is not 
changed. Moved here from the METHOD project (`council/projects/council-methodology.md`) by 
the Operator, 2026-12-15.

### Verification and Validation Templates
Define templates for the Verification and Validation documents 
(`council/artifacts/090_verification/.template.md` and 
`council/artifacts/100_validation/.template.md`), following the existing step templates (Intent 
through Implementation):
 - `name: <release-tag-with-underscores>-<project-code>` (matching the file name, e.g. 
   `0_1_0-INFRA`), `project: <project-code>`, and `release: <release-tag>` in the frontmatter 
   (Validation, being one document per Release, without `project`, and named 
   `<release-tag-with-underscores>-validation`, e.g. `0_3_0-validation`, as "Validation Document 
   Names" sets)
 - The project and release in the title
 - The sections the `verify-design-choices` and `user-acceptance-testing` skills write, then the 
   Annotation Sections
 - Agents filling Verification and Validation documents from Tasks need these

### Validation Document Names
(Moved from PARK, `council/projects/parking-lot.md`, where it was PARK P5.) Queued for Release 
0.3.0 (P65).

Validation documents have a `name` in the form `<release-tag-with-underscores>-validation` (e.g. 
`0_3_0-validation`), and their file names match it (`0_3_0-validation.md`), as 0.2.0 AUTO D6 
requires of every step document. Today the Validation template uses `name: 
"<release-tag-with-underscores>"`, and the quotes are required: unquoted, a filled-in 
`name: 9_8_7` reads in YAML as the integer 987, and 
`test_r3_filled_in_copies_pass_the_frontmatter_validation` fails (0.2.0 AUTO Implementation, `T1` 
ruling). With the `-validation` suffix, every `name` is a string without quotes, and it reads the 
same way as the other step documents' `<release-tag-with-underscores>-<project-code>`.
 - `council/artifacts/100_validation/.template.md`: 
   `name: <release-tag-with-underscores>-validation`
 - Validation document file names: `<release-tag-with-underscores>-validation.md`
 - The tests that fill in the template (`src/council_monorepo/tests/auto/test_t1_templates.py`, 
   0.2.0 AUTO R2 and R3), and any rule or text that names a Validation file 
   `<release-tag-with-underscores>.md`
 - Existing Validation documents keep their names: `100_validation/0_1_0.md` and 0.2.0's 
   `0_2_0.md`. The completion finds step documents by their frontmatter, not their file names, so 
   both forms are archived the same way
 - 0.3.0 records the change to 0.2.0 AUTO D6 in its own Design Choices ("How Work Leaves PARK")

### Completing a Release
(Moved from the METHOD project, where it was "Process for Completing a Release".) Release 0.1.0 
built `make complete-release` and the `release-approval` skill. Enoch completes a Release end to 
end, following the "High-Level Sequence" in "Workflow Streamlining": closing work, push, one approval 
on the current head, then Enoch acts. One codeowner approval of the `rc` PR, on the completion 
commit, authorizes both the release tag and the merge; no Slack approval or typed Confirmation is 
needed:
 - The approval of the Validation PR has Enoch start the completion, since Validation has no next 
   step branch. In Release 0.4.0, the Operator starts Enoch at a terminal for this and tells it there 
   when the `rc` PR is approved. No Task is made for it, since an open Task stops the completion
 - Only after Validation is Accepted, merge each step branch into its parent with a squash merge 
   (`git merge --squash`, then one commit), from `validation` up to the Release Branch, pushing 
   each parent, without opening new PRs, since each step is already Accepted
 - Write in the working copy's "Release Approval" section that the approval is given on the `rc` PR, 
   naming it. The GitHub review is the record of the approval
 - Export and commit the Release's remaining Tasks, and stop if any is still open ("Agent Tasking")
 - Run `make complete-release`, which makes the completion commit and also archives the step 
   documents ("Archive a Release's Step Documents"), then run `make check` and `make test` on that 
   commit, and push the Release Branch, but no tag. The completion runs before the approval because 
   `main`'s ruleset dismisses approvals when commits are pushed
 - Comment on the `rc` PR, naming the commit and saying what approval authorizes: tagging that 
   commit `<release-tag>`, and merging into the named parent
 - Once the Operator approves the PR, check that CI passed, and that an approver's latest review is 
   an approval given after that comment on the PR's current head, which is the completion commit, 
   reading each review's `commit_id`, not `reviewDecision` alone. Only an Operator listed as an 
   approver counts (today `approvers` in `council/slack.yaml`), matched by GitHub login; an 
   approval by anyone else, or by an App, does not
 - Then create the tag at that commit, push it, and merge the Release Branch into its parent, with 
   a merge commit: `main`, or, for a minor Release, its major release's `plans` branch (PARK P8)
 - From Release 0.4.0, `make complete-release` makes only the commit, on any branch, so no tag exists 
   until Enoch creates it after the approval
 - On a refusal or a request for changes, nothing is tagged on `origin` or merged. Enoch reverts the 
   completion commit with a new commit, which puts the Release back to `TESTING` and its step 
   documents back to `WIP` in their step folders. After a refusal, Enoch then stops. When changes 
   are requested:
   - If they are only to the Release document or the completion, Enoch makes them and runs the 
     completion again
   - If they are to a step's work, Enoch merges the Release Branch down the stack, so every step 
     branch holds the squash merges and the revert, and sets that step's documents and those of 
     every step after it from `WIP` to `REVIEW`. Those steps run the "High-Level Sequence" again, 
     each with a new PR if its PR was closed, and the approval of Validation starts the completion 
     again
 - The Release says `RELEASED` on its Release Branch before the PR is approved, as a step's 
   documents say `WIP`; the approval is what makes it count
 - In the UAT form, the same applies, except that no tag is made or pushed
 - Slack is used only for one-way notifications; a failed post MUST NOT stop work
 - Once the Release Branch is merged, retarget every open PR whose base was that Release Branch 
   (e.g. the next Release's `rc` PR) to that parent; it stays open until its own Release is 
   completed. When the parent is `main`, merge `main` down every open Release stack, in stack order 
   from its `rc`, resolving conflicts on the completed Release's archived step documents in 
   `main`'s favor, and push each branch
 - `make complete-release` can take the path of a worktree of the Release Branch it completes (e.g. 
   `make complete-release TAG=0.1.0 WORKTREE=<path>`): it runs its checks and actions there and 
   leaves the commit on that Release Branch, and only the tool's code comes from the current 
   checkout. The worktree is the completion's repository root for every check and action, and a 
   further check requires it to be a worktree of the same repository, so the commit lands in the 
   shared refs. Without the option, it works on the current checkout. This lets a newer Release's 
   tooling complete an older Release Branch (e.g. 0.2.0's tooling completing 0.1.0) without merging 
   the newer Release's code into the older one's tag
 - The worktree sits at a git-ignored path (`.worktrees/`). Enoch creates and removes it, and runs 
   the git commands and the completion in it, where its session allows that (e.g. in a 
   devcontainer). Where it does not (a host session, whose sandbox keeps `.git/worktrees` 
   read-only), Enoch hands those commands to the Operator
 - Completing Release 0.1.0 this way would be its first use

### Approving a Step
(Moved from the METHOD project, where it was "Process for Approving a Step".) Step approval is 
codeowner approval of the step's PR, with questions and proposals answered in PR comments. The 
Listener's GitHub adapter ("GitHub Interaction Support") turns the approval into an Event, and 
Dispatch starts two sessions in order: the step's Author (or, in a step with no Author Role, such 
as Verification, the agent that opened the step's PR), which sets the step's documents to `WIP` 
and pushes; then Enoch, which creates the next step's branch and Tasks. Enoch MUST NOT start if 
the first session fails. Once the Listener's approval Events are turned on, agents MUST NOT watch 
a PR from inside a session. Approval drives the next step without the Operator starting it:
 - When a step's PR is approved, the step's Author (or, in a step with no Author Role, the agent 
   that opened the step's PR) sets the step's documents to `WIP`
 - Enoch writes a short summary of the approved step into that step's section of the Release's 
   working copy in `council/artifacts/010_releases/`: what was Accepted (documents and PR), the 
   main decisions or plan, and any AUTO Proposals the step produced. Enoch writes the summary, 
   then adds it to the working copy and commits it on the approved step's branch, before creating 
   the next step's branch
 - Enoch creates the next step's branch, and Tasks for that step's Author and reviewers, except 
   when the approved step is a major release's Plans: then Enoch creates no step branch and 
   instead proposes the minor Release documents ("Major Release Decomposition"). The 
   Author's Task includes creating the step's documents from the step's template (one per Project 
   per Release for Intent, then one per Accepted document of the previous step), with the 
   frontmatter filled in from the Project's `code` and the `<release-tag>`
 - As a change for Jefferson: in the same change that turns on the Listener's approval Events, 
   remove `commit-and-push` "Watching for Approval", including its check of the open PR at the 
   start of a session, so that only one mechanism acts on an approval. Until then, the in-session 
   watch stays

### Workflow Streamlining
(Moved from PARK, `council/projects/parking-lot.md`, where it was described.) Queued for Release 
0.4.0 (P64), which builds `T17` (Enoch's `approving-a-step`) and Tasks.

#### Core Principles
 - End-of-step work should take place **before** a PR approval, not after it
 - End-of-step work should be done by the Author of the step, not Enoch

#### High-Level Sequence
 - Core Step work completed and reviewed for all projects in step (e.g., questions asked and 
   resolved, step documents filled in)
 - Operator or Enoch (>=0.4.0) signals acceptance of work. Enoch MAY do so only when every reviewer's 
   Task is `COMPLETED`, no step document has an Open Question or Proposal, and `make check` and 
   `make test` pass. If not, it creates Tasks for what is missing and checks again after them
 - Author marks step document WIP, which signals the step is "completed" but Author takes no git 
   actions 
 - Author updates Project document with records of step activity
 - In Implementation, Author checks that every feature is built and records it in the working copy
 - From 0.4.0, except in Validation: Author creates a Task for Enoch to act on the approval of the 
   step's PR, which waits for the Operator
 - Author runs `council-task export` (>=0.4.0), so the PR carries the records of completed Tasks
 - Author runs commit-and-push
 - Codeowner approves PR
 - Until GitHub approvals become Events (Release 0.6.0), the Operator answers that Task after 
   approving the PR or requesting changes, or tells Enoch at a terminal. No session watches the PR
 - Before acting, Enoch MUST check the approval on GitHub with one command, used for steps and 
   completions, that succeeds only when every condition holds. If the check fails, Enoch says why, and the Task waits for the 
   Operator again. If changes were requested, Enoch sets the step's documents to `REVIEW` and creates 
   the step's Tasks again
 - After Implementation, Enoch creates the release-candidate tag on the approved commit
 - Enoch creates next branch needed. After Validation, which has no next branch, Enoch instead 
   starts the completion ("Completing a Release")
 - From 0.4.0: Enoch creates the next step's Tasks ("Enoch"), which start its Author

Release 0.4.0 closes its own steps this way from Verification on, once the changed rules and skills 
are Accepted with its Implementation step. Its earlier steps close under the rules before it. Enoch 
creates 0.4.0's Verification branch once Implementation is Accepted and its documents are `WIP`. For 
that branch only, since Implementation's `WIP` commit comes after its approval, Enoch accepts an 
approval that is not on the PR's current head if the only later commit is the one that sets `WIP`.

#### Changes Required
`METHODOLOGY.md`:
 - "Accepted" (line 140) stays codeowner approval of the step's PR, which now carries the commit 
   that sets `WIP`
 - Step Boundaries (lines 211-213): Enoch creates every step branch: `rc` and `intent` when a 
   Release starts (`start-release`), in place of an Operator, and each later step's branch once 
   the step above it is Accepted, in place of the step's Author with `start-step`
 - `status` workflow (line 235): the step's Author sets `WIP` once acceptance is signaled, 
   before the PR is approved; `WIP` means the step is "completed", and the step is Accepted when 
   the PR is approved. Acceptance is signaled by an Operator's statement in a CLI session (any 
   Operator), or by Enoch (>=0.4.0); the PR approval still needs the step's Approver
 - Before acceptance is signaled, the step's documents for every Project in the step have no 
   Open Questions or open Proposals, `make check` and `make test` pass, and the PR description is 
   final
 - When changes are requested on a completed step, Enoch sets its documents from `WIP` back to 
   `REVIEW`, and the step runs the sequence again from the top
 - In a step with no Author (e.g. Verification), Enoch acts as its Author in this sequence

This Project (AUTO):
 - "Approving a Step" is rewritten to this sequence: the Author's closing work (`WIP`, the 
   working-copy summary, commit and push) moves before the approval, and an approval starts only 
   Enoch, which creates the next step's branch (and, from 0.4.0, Tasks); the summary moves from 
   Enoch to the Author
 - Before creating the next step's branch, Enoch confirms that the approval was given on the 
   PR's current head commit, and creates the branch from that commit; if the approval is older 
   than the head, Enoch stops and tells the Operator. GitHub dismisses a stale approval only 
   after a lag, so Enoch does not rely on the dismissal, and no rule forbids pushing to an 
   approved step's branch
 - "Enoch" gains handling PR events: approvals, and requests for changes (resetting `WIP` to 
   `REVIEW`)

Skills (`council/repos/council/agent-skills/`):
 - A new end-of-step skill for Authors (`closing-a-step`): check the conditions above, set `WIP`, write the 
   working-copy summary, finalize the PR description, and run `commit-and-push`
 - `start-step` is removed: Enoch creates and pushes the branch (`approving-a-step`); the next Author 
   starts work on the branch Enoch created
 - New: `agent-tasking` for every agent, and `start-release` and `advancing-tasks` for Enoch
 - `make-release`: the Author's feature check moves before the approval, and Enoch creates the tag
 - `commit-and-push` "Watching for Approval" is removed: no agent watches the PR in session
 - Carry forward PARK P4: an approval counts only when given on the PR's current head, and an 
   Implementation step with a ticket blocked on an Open Question is not completed or Accepted, 
   whatever its PR's approval says

`council/ROLES.md`:
 - Allow Enoch to be able to change `status` on the current step's document from WIP to REVIEW 
   in cases where changes are requested on a step considered completed 
 - A step's Author holds the Author Role on its step's section of the Release working copy, as 
   Verification's Review Role agents do now
 - Enoch holds the Author Role for this sequence in a step with no Author (e.g. Verification)
 - "Git Access" and "Step-Specific Files": the step's Author no longer creates the step's branch; 
   Enoch does, under its existing branch grant

Enoch's `PROFILE.md`:
 - "Role and Scope of Work" adds creating step branches after approval, resetting `WIP` to 
   `REVIEW`, and acting as Author in steps with no Author; Enoch no longer writes step summaries
 - "Orchestration" drops `start-step` and names the skill that replaces it

In Release 0.4.0: its own Design Choices replace 1.0.0 AUTO D9 (an 
approval starts only Enoch) and its Plans revise `T17`.

### UAT Isolation
A UAT run in this repo is designed to be thrown away:
 - Everything that would merge to `main` merges into a branch `agent/uat/<version>/main` instead, 
   where `<version>` is the tag of the Release whose UAT it is, so merging is tested without 
   touching `main`
 - Every branch the UAT creates is named `agent/uat/<release-tag>/<name>`, the UAT form of 
   `agent/<release-tag>/<name>` (e.g. `agent/uat/998.1.0/intent`), so it can't collide with a real 
   Release's branches, and `<release-tag>` stays the Release's own tag
 - The UAT's trivial release uses a reserved tag no real Release will use: major release 
   999.0.0, decomposed into minor Releases 998.1.0, 998.2.0, ... (per "Major Release 
   Decomposition"). Its documents (e.g. `council/releases/release-998_1_0.md`, 
   `council/artifacts/020_intent/998_1_0-<code>.md`) and branches (e.g. 
   `agent/uat/998.1.0/intent`) then never share a name with a real Release's. Every UAT reuses 
   these tags, since cleanup deletes everything the previous UAT left. Its Project uses the 
   reserved code `UATX`, which no real Project will use, so its documents (e.g. 
   `998_1_0-UATX.md`) are named apart from real Projects' as well
 - A UAT that uses the trivial release reaches its first minor Release, 998.1.0, by running 
   999.0.0's Intent, Design Choices, and Plans as ordinary step runs on UAT-form branches, with 
   minimal documents, since a minor Release's `rc` stacks on its major release's `plans` branch. 
   `uat-setup` starts 999.0.0, and 998.1.0 starts once 999.0.0's Plans are Accepted
 - UAT branches are created without upstream tracking, in every clone, so deleting them leaves no 
   entries in `.git/config` to remove. If `git branch -D` still reports that it could not lock 
   `.git/config`, `uat-cleanup` checks whether the branch is gone and reports any leftover entry 
   to the Operator, not a failed deletion
 - The UAT never tags the repo. Its records note each point where a release would be tagged and 
   log the `git tag` command that would have run, without running it. In the UAT 
   form, `make complete-release` (which tags on no branch) and the `make-release` skill log it
 - Once UAT Isolation is built, every later Release runs its Validation under it. It uses a 
   trivial release only when its features need one to test, and otherwise tests them directly. 
   When it does, the Validation Author prepares the trivial Project as part of the Test Plan, and 
   the Operator approves it before the UAT starts. Each trivial Release document names a minimal 
   Validation: a one-step UAT script in which the Operator confirms the trivial feature is present
 - Every UAT PR title starts with `UAT:`. The PRs stay in GitHub history after cleanup, which can 
   delete branches but not PRs
 - Cleanup deletes `agent/uat/<version>/main` and every other `agent/uat/...` branch the UAT 
   created, and `make remove INDEX=99` removes the staging devcontainer with its clone, Task database, 
   and session logs
 - `council/ROLES.md` needs one rule, which the Operator applies: `agent/uat/<release-tag>/<name>` 
   is the UAT form of `agent/<release-tag>/<name>`, and every rule for that form applies to it, 
   except that agents MUST NOT create or push tags on it and Enoch MAY delete these branches at 
   UAT cleanup

## Features In Progress

## Features Built

## Open Questions

## Proposals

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
- Adopted. `FRAMEWORK.md` "Status" keeps the default that agents MUST NOT change a status and adds
  the Task cases: Tasks in `council/artifacts/000_tasks/` use the step-document statuses; an agent
  owner creates a Task at `DRAFT`; the `author` moves it to `REVIEW`, `ACTIVE`, and `COMPLETED`;
  and no agent changes a `COMPLETED` Task, even with the Owner Role. The frontmatter validation
  matches, with a test. (P2, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:27)
- Rejected by the Operator in session. A Task's `owner`, `author`, and `reviewers` pertain only to
  the Task file itself and to who is notified, informed, or prompted with next steps; a Task grants
  no other role or permission, in its frontmatter or its content. An agent that lacks the role or
  permission to do a Task's work reports that failure. (P3, @dylrei :: Jefferson 0.1.0 / Claude
  Opus 5.5 2026-12-15 13:31)
- Adopted. "Agent Tasking" (line 69) now says every Task belongs to a Release, and work that does
  not concern a Release is done in CLI sessions that do not create Tasks. (P10, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:36)
- Adopted. "Enoch" (line 113) now says Enoch is started by a launcher that checks Claude usage for
  the current period and asks the Operator for permission above 95%; P9 holds the mechanism. (P11,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:36)
- Adopted. "Agent Tasking" (lines 64-67) now says a Task's `owner`, `author`, and `reviewers`
  pertain only to the Task file and to who is notified or prompted, a Task grants no other role or
  permission, and an agent that lacks the role or permission for a Task's work MUST report that
  failure. (P12, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:36)
- Adopted, with the Operator's assumption that Enoch runs one agent session at a time for now.
  "Agent Tasking" adds a `branch` key; a new Task is committed to `agent/<release-tag>/rc` for
  discovery, and when its Author renames it, it moves to the branch its `branch` key names, where
  all later work on it happens. `council/ROLES.md` "Git Access" lets agents add and remove Task
  files on the Release Branch, and the frontmatter validation checks `branch`. Push races are in
  Future. (P4, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:47)
- Adopted. `council/ROLES.md` "Enoch Roles" lets Enoch create and push `agent/<release-tag>/<name>`
  branches and release-candidate and release tags, and merge pull requests a codeowner has
  approved; `commit-and-push` "Merging Branches" names Enoch as the exception to its no-merge rule.
  "Enoch" (line 123) now says merges wait for codeowner approval and Enoch never pushes directly to
  `main`. (P5, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:49)
- Adopted with the Operator's change: for Releases, `WIP` already means what "finalized" meant, so
  no new `ACTIVE` status is added. The Build Workflow (line 144) now says Release documents are
  finalized by setting `WIP`. Task uses of `ACTIVE` are Task statuses (P2) and stay. When a Release
  becomes `WIP` is P13. (P6, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:52)
- Adopted, with Enoch setting `WIP`. `METHODOLOGY.md` line 190 now says Enoch sets a Release to
  `WIP` when an Operator finalizes it, before the Intent step, and the Build Workflow (line 144)
  says the Operator finalizes Release documents and Enoch sets them to `WIP`. (P13, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:53)
- Adopted. "Slack Listener and Dispatch" (lines 132-143) now runs exactly one Listener in its own
  or a designated container, runs Dispatch as a plain long-running process that starts headless
  agent sessions in a devcontainer (not an MCP service), launches both with the devcontainers (e.g.
  as docker-compose services), and uses the container runtime's health check and restart policy.
  (P7, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:55)
- Adopted. The new "Usage Check" section (lines 131-147) describes the mechanism behind
  "Determining work capacity" (line 124): a statusline script caches plan usage, and a launcher
  used by `make enoch` and Dispatch asks the Operator for permission above 95%, at the terminal or
  in Slack. (P9, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 13:56)
- Resolved by the Operator in session: the `DRAFT` -> `REVIEW` -> `WIP` -> `COMPLETED` workflow
  applies to Tasks and other documents that memorialize steps or operations, but not to files such
  as skills that, outside canary projects, do not change during a project. Folded into P8. (Q5,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:11)
- Adopted. Step documents, archived step documents, and Tasks now use `WIP` where they used
  `ACTIVE` (`METHODOLOGY.md`, `FRAMEWORK.md`, `council-annotation`, the `start-step`,
  `commit-and-push`, and `verify-design-choices` skills, the frontmatter validation, and "Agent
  Tasking"); other Council files keep `ACTIVE`. When an Operator marks new work by setting the
  Release to a status other than WIP or TESTING, Enoch sets every existing step document of the
  Release to REVIEW, and reviews are conducted again as the most-upstream scope reaches each step
  ("Use Case: Incorporating Upstream Changes"). `make complete-release` still checks for `ACTIVE`;
  changing it is code work for a Release. (P8, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 14:17)
- Adopted. "GitHub Interaction Support" now acts only on comments from Operators, whose Handles are
  mapped to GitHub logins (e.g. a `council/github.yaml`); comments from other accounts are ignored.
  (P15, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:56)
- Rejected by the Operator in session. Operators comment on questions and proposals only in the
  context of the step in which they were made, so comments on items outside a PR's diff are not
  supported. Capturing this in the content is P20. (P16, @dylrei :: Jefferson 0.1.0 / Claude Opus
  5.5 2026-12-15 14:56)
- Adopted. "GitHub Interaction Support" now watches PRs through a GitHub adapter in the one
  Listener, polling the GitHub API as the Council GitHub App (or via a webhook relay); Dispatch
  starts the session, which goes through the usage check, and queues comments while one session
  runs at a time. (P17, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:56)
- Adopted. Resolutions through GitHub are recorded as "Resolved (or Adopted) by the Operator in a
  PR comment" with the comment's link, in "GitHub Interaction Support" and `council-annotation`.
  (P18, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:56)
- Adopted. Replies go in the Operator's comment thread through the API's reply endpoint, signed
  with the Combined Identifier, whose Operator Handle comes from the commenter's GitHub login;
  questions for the Operator go in that thread, since the session is headless. (P19, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:56)
- Resolved by the Operator in session: yes, a GitHub comment may also reject or table a proposal,
  or move a question to Future. Capturing this in the content is P21. (Q6, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 15:00)
- Resolved by the Operator in session: for now, a comment that is not on a question or proposal
  gets a reply that it is not supported. Capturing this in the content is P22. (Q7, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:00)
- Resolved by the Operator in session: Enoch is the fall-through agent. If the agent that made the
  question or proposal no longer holds a role on the file, the comment goes to Enoch. Capturing
  this in the content is P23. (Q8, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:00)
- Adopted. "GitHub Interaction Support" now says Operators comment on a question or proposal only
  in the PR for the step in which it was made, on its lines in that PR's diff. (P20, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:00)
- Adopted. GitHub comments may now answer questions, move them to Future, or adopt, reject, or
  table proposals. (P21, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:00)
- Adopted. An Operator's comment that is not on a question or proposal gets a threaded "not
  supported" reply, and no session is started for it. (P22, @dylrei :: Jefferson 0.1.0 / Claude
  Opus 5.5 2026-12-15 15:00)
- Adopted. If the agent that made a question or proposal no longer holds a role on the file on that
  branch, the session is started with Enoch, as the fall-through agent. (P23, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 15:00)
- Adopted. The Operator updated `.claude/settings.local.json`: `sandbox.excludedCommands` is now
  empty, since agents push without `-u` and `start-step` creates branches with `--no-track`, so
  pushes and branch creation stay in the sandbox; `slack.com` and `*.slack.com` were added to the
  sandbox's allowed domains for the INTR commands; the `scripts/agent-gh pr merge` deny stays
  locally, so Enoch merges only from a devcontainer; the `main` and `--force` push denies stay as a
  backstop to the `main` ruleset. (P14, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15
  15:07)
- Resolved by the Operator in session: the Operator will rename the Release Branch before adding
  the Release document that designates this project as a major release, so its tag and branches use
  the major version. (Q9, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:24)
- Resolved by the Operator in session: when Plans decomposes a major release, a new Release
  document is created in `council/releases/` for each minor release. As each minor Release passes
  through Intent and Design Choices, it incorporates the existing Intent and Design Choices as far
  as possible, creating minor-release-specific documents only where its narrower scope makes
  different choices necessary. Capturing this is P24. (Q10, @dylrei :: Jefferson 0.1.0 / Claude
  Opus 5.5 2026-12-15 15:24)
- Resolved by the Operator in session: a major release is Verified, Validated, and tagged only
  after its last minor release is completed. Capturing this is P24. (Q11, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 15:24)
- Adopted. "Major Release Decomposition" and `METHODOLOGY.md` now say: Plans decomposes a major
  release into ordered minor Releases; Enoch proposes their Release documents and creates them at
  an Operator's request; each minor Release runs every step, incorporating the major release's
  Intent and Design Choices where it can; minor `rc` branches stack in sequence from the major's
  `plans` branch; and the major release stays WIP until its last minor Release is completed, then
  is Verified, Validated, and tagged. (P24, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15
  15:26)
- Adopted. "Release and Testing 'Dogbowl' Sequencing" and `METHODOLOGY.md` "Plans and Schedules"
  now have the Plans document order the minor Releases so earlier features help build and test
  later ones, and record the reason. (P25, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15
  15:26)
- Obsolete. The Operator reverted the manual cleanup of Release 0.1.0, since archiving is already
  specified as "Archive a Release's Step Documents", which moved from the METHOD project into this
  one. A `clean-up` skill (P26), the validation and test changes for the cleanup's layout (P27),
  and the questions about that layout (Q12, Q13) and its timing relative to `make complete-release`
  (Q14) are no longer needed. (Q12-Q14, P26-P27, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 15:52)
- Moved by the Operator in session: "Archive a Release's Step Documents" (line 278) is now a
  feature of this project, not of the METHOD project. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 15:52)
- As Author, renamed "Slack Listener and Dispatch" to "Listener and Dispatch", and said in its
  first line that the Listener receives events from Slack and GitHub, since P17 made GitHub its
  second source; the reference in "GitHub Interaction Support" follows. (@dylrei :: Jefferson 0.1.0
  / Claude Opus 5.5 2026-12-15 15:54)
- Resolved by the Operator in session: for now, only Enoch is started through the usage-check
  launcher; other `make <agent>` commands are not. Capturing this is P28. (Q15, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:00)
- Resolved by the Operator in session: if Enoch cannot do something under the current settings or
  environment (e.g. merging when run with `LOCAL=1`), it identifies that inability and asks the
  Operator how to proceed. Capturing this is P29. (Q16, @dylrei :: Jefferson 0.1.0 / Claude Opus
  5.5 2026-12-15 16:00)
- Resolved by the Operator in session: `INDEX=0` is the default devcontainer. More devcontainers
  are expected, at least for Validation testing, but their use cases are not settled, so no further
  constraints are added now; they are in Future. Capturing this is P30. (Q17, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 16:00)
- Adopted. "Usage Check" now says only Enoch is started through the launcher, by `make enoch` and
  by Dispatch; other `make <agent>` commands do not use it. (P28, @dylrei :: Jefferson 0.1.0 /
  Claude Opus 5.5 2026-12-15 16:01)
- Adopted. "Enoch" now says that if Enoch cannot do something under the current settings or
  environment, it identifies that inability and asks the Operator how to proceed. (P29, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:01)
- Adopted. "Devcontainer" now says `INDEX=0` is the default devcontainer, including for Dispatch,
  and that more devcontainers are expected, with their use cases left for later. (P30, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:01)
- Adopted. The new "Verification and Validation Templates" feature describes the two templates to
  define. (P31, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:04)
- Adopted. The METHOD project's remaining features are now the "Completing a Release" and
  "Approving a Step" features here, as objectives: Enoch completes a Release end to end, and a
  step's approval drives the next step. (P32, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:04)
- As the Operator asked in session, "GitHub Interaction Support" now carries the INFRA project's
  details: the Listener watches PRs that target `agent/*` branches, and turns approvals as well as
  comments into Events, approvals driving "Approving a Step". (@dylrei :: Jefferson 0.1.0 / Claude
  Opus 5.5 2026-12-15 16:08)
- Adopted. "Build Workflow" now has Enoch start a finalized Release: copy the plan to the working
  copy, set descriptions and WIP, and create and push the `rc` and `intent` branches. (P33, @dylrei
  :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:25)
- Adopted. "Approving a Step" now has the next step's Author's Task include creating the step's
  documents from its template, with the frontmatter filled in. (P34, @dylrei :: Jefferson 0.1.0 /
  Claude Opus 5.5 2026-12-15 16:25)
- Adopted. "UAT Isolation" is now under "Features Needed": a UAT merges into `uat-<version>` 
  instead of `main`, never tags the repo but logs the `git tag` commands it would have run, and 
  deletes its branches at cleanup; the Operator applies the branch grants it needs. (P36, @dylrei 
  :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:34)
- Adopted. "Major Release Decomposition" now says a major release X.0.0 decomposes into minor 
  Releases tagged (X-1).Y.0, continuing from the highest such tag already used (e.g. 1.0.0 into 
  0.2.0, 0.3.0, ...). (P35, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:36)
- Adopted. "UAT Isolation" now says every branch a UAT creates takes a `uat-` prefix on its 
  usual name (e.g. `uat-agent/0.2.0/intent`), so it can't collide with a real Release's branches. 
  (P37, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:39)
- Resolved by the Operator in session: the UAT's merge target follows the branch form, as 
  `agent/uat/<version>/main`. Wording is P38. (Q18, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 
  2026-12-15 17:44)
- Adopted. "UAT Isolation" now uses one branch form: the merge target is 
  `agent/uat/<version>/main`, every UAT branch is `agent/uat/<release-tag>/<name>`, cleanup 
  deletes them all, and `council/ROLES.md` needs one rule (applied by the Operator) treating that 
  form like `agent/<release-tag>/<name>`, except no tags and Enoch may delete them at cleanup. 
  (P38, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:45)
- Adopted. "UAT Isolation" now reserves tag 999.0.0 for the UAT's trivial major release, with 
  minor Releases 998.1.0, 998.2.0, ..., so its documents and branches never share a name with a 
  real Release's; every UAT reuses these tags. (P39, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 17:51)
- Adopted. "Agent Tasking" now names its first test case: a Task from Enoch to Jefferson to 
  change `METHODOLOGY.md`'s minor-Release numbering to (X-1).Y.0, on the `implementation` branch 
  of the minor Release that builds Agent Tasking. `council/releases/release-1_0_0.md` now says 
  the discrepancy is tolerated during 1.0.0 and AUTO applies. (P40, @dylrei :: Enoch 0.1.0 / 
  Claude Opus 5.5 2026-12-15 17:57)
- Adopted. "Major Release Decomposition" now says a completed minor Release merges into `main`,
  bringing the major release's WIP Intent, Design Choices, and Plans documents with it. (P41,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:38)
- Adopted. "UAT Isolation" now reserves the project code `UATX` for the UAT's trivial Project.
  (P42, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:38)
- Adopted. "UAT Isolation" now says every Release built after it validates under it, using a
  trivial release (prepared by the Validation Author, approved by the Operator, with a one-step
  Validation) only when its features need one. (P43, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-15 18:44)
- Adopted. "UAT Isolation" now says every UAT PR title starts with `UAT:`, and the PRs stay in
  GitHub history after cleanup. (P44, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:44)
- Adopted. "Development 'Canary' Context" now says its rules also govern any Release that includes
  AUTO work, and its minor Releases. (P45, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15
  18:44)
- Adopted. "Completing a Release" now has Enoch retarget every open PR based on the merged Release
  Branch to `main`. (P46, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:44)
- Adopted; applied by the Operator. "Enoch Roles" in `council/ROLES.md` now gives Enoch the Author
  Role on `council/artifacts/010_releases/**`, so Enoch can make a Release's working copy as "Build
  Workflow" describes. (P47, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15 18:56)
- Adopted. The last bullet of "Usage Check" now says that from a terminal only `make enoch` uses
  the launcher, and that Dispatch starts every session through it, whatever the agent, as
  "GitHub Interaction Support" and Design Choices 1.0.0 AUTO D10 say. (P49, @dylrei :: Enoch 0.1.0
  / Claude Opus 5.5 2026-12-15 23:44)
- Superseded by P50, which revised it to cover steps with no Author Role, keep D9's rule that
  Enoch does not start if the first session fails, and remove the in-session watch in the same
  change that turns on approval Events. (P48, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-15
  23:45)
- Adopted. "Approving a Step" now says the Listener's GitHub adapter turns a PR approval into an
  Event, and Dispatch starts the step's Author (or, with no Author Role, the agent that opened the
  PR) to set `WIP`, then Enoch, which does not start if the first session fails; agents do not
  watch PRs from inside a session. A new bullet has Jefferson remove `commit-and-push` "Watching
  for Approval" in the same change that turns on approval Events. (P50, @dylrei :: Enoch 0.1.0 /
  Claude Opus 5.5 2026-12-15 23:45)
- Adopted. "Approving a Step" now says agents MUST NOT watch a PR from inside a session once the
  Listener's approval Events are turned on, so the rule no longer contradicts the section's last
  bullet, which keeps the in-session watch until then. (P51, @dylrei :: Enoch 0.1.0 / Claude Opus
  5.5 2026-12-15 23:53)
- Adopted. "Completing a Release" now lets `make complete-release` take a worktree of the Release
  Branch it completes (`WORKTREE=<path>`), running its checks and actions and leaving the commit
  and tag there while the tool's code comes from the current checkout, so 0.2.0's tooling can
  complete 0.1.0 without merging 0.2.0 into 0.1.0's tag. (P52, @dylrei :: Enoch 0.1.0 / Claude Opus
  5.5 2026-12-16 00:11)
- Adopted. "Approving a Step" now has Enoch write a short summary of each approved step into that
  step's section of the Release's working copy (what was Accepted, the main decisions or plan, and
  any AUTO Proposals), committed on the approved step's branch before the next step's branch is
  created. Enoch wrote 1.0.0's Intent, Design Choices, and Plans summaries the same way. (P53,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 00:20)
- Adopted. "Approving a Step" now says that when a major release's Plans are approved, Enoch
  creates no step branch and instead proposes the minor Release documents ("Major Release
  Decomposition"). (P54, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 00:27)
- Adopted without its reference to the Release Candidate step, which has no branch of its own.
  "Major Release Decomposition" now says Enoch proposes the minor Release documents when the major
  release's Plans are approved, and that the major release runs only Intent, Design Choices, and
  Plans before its minor Releases and only Verification and Validation after the last one, with no
  `requirements` or `implementation` branch. (P55, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 00:27)
- Adopted, from Release 0.2.0 Q1. "Major Release Decomposition" now says each minor Release MUST
  have its own Intent, Design Choices, and Plans documents, each of which evaluates whether the
  narrower scope calls for changes, refers to the major release's document for what does not
  change, and records the evaluation and its evidence. (P56, @dylrei :: Enoch 0.1.0 / Claude Opus
  5.5 2026-12-16 00:43)
- Adopted, as revised at the Operator's direction. `METHODOLOGY.md` "Intent" now says every
  Release, major or minor, MUST have its own document for each Project and each step it runs,
  which MAY refer to an earlier or enclosing Release's Accepted document and be little more than
  that reference, but MUST record why the reference still holds. "Major Release Decomposition"
  now says that a major release's documents being used "as they are" means the minor Release's
  own documents refer to them, and its closing note points to the `METHODOLOGY.md` rule. (P57,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-16 01:11)
- Adopted. "Completing a Release" now says the skill creates the worktree at a git-ignored path
  and removes it after pushing, and that Enoch's sessions allow writes to `.git/worktrees`. The
  sandbox setting itself is not yet changed: Enoch holds no role on the files that set it. (P58,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 01:36)
- Adopted, for the Operator to apply: "Enoch Roles" in `council/ROLES.md` is to say Enoch MAY push
  a squash merge of an Accepted step branch into its parent without a new PR (Release 0.2.0 D3),
  and a merge of `main` into a retargeted PR's head (D4). Agents MUST NOT change grants. (P59,
  @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 01:36)
- Adopted. "Verification and Validation Templates" now gives `name` as the underscored release tag
  and project code, matching the file name (e.g. `0_1_0-INFRA`; `0_1_0` for Validation). The same
  change to the templates in `020_intent/` through `060_implementation/` is not yet made: Enoch
  holds no role on those folders. (P60, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 01:36)
- Adopted. "Completing a Release" now says, from Release 0.2.0's Design Choices: step branches are
  squash-merged up only after Validation is Accepted, without new PRs (D3); after retargeting,
  Enoch merges `main` into each retargeted PR's head, resolving the archived documents in
  `main`'s favor (D4); and with `WORKTREE`, the worktree is the root for every check and action
  and must belong to the same repository (D5). (P61, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 01:36)
- Applied by the Operator. "Enoch Roles" in `council/ROLES.md` now says Enoch MAY push a squash
  merge of a step branch into its parent without a new pull request once the Release's
  Validation is Accepted, and MAY merge `main` into the head of a pull request it retargeted to
  `main` and push it. P59 is fully applied. (P59, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 02:10)
- Applied by the Operator. The templates in `020_intent/` through `060_implementation/` now give
  `name` as `<release-tag-with-underscores>-<project-code>`, matching the file name. P60 is fully
  applied. (P60, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 02:14)

- Tabled by the Operator in session for a future Release: P62 (Enoch creates and removes the
  completion worktree with `EnterWorktree` and `ExitWorktree`, backed by `WorktreeCreate` and
  `WorktreeRemove` hooks), with Q19-Q21, moved to Future. Until then, "Completing a Release" has
  Enoch prompt the Operator to create and remove the worktree, since Enoch's sandbox blocks `git
  worktree add` and `git worktree remove`. (P62, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5
  2026-12-16 02:20)
- Tabled with P62 by the Operator in session. (Q19, Q20, Q21, @dylrei :: Enoch 0.1.0 / Claude
  Opus 5.5 2026-12-16 02:20)
- Closed by the Operator in session: moved to PARK (`council/projects/parking-lot.md`), where it
  is restated as PARK P1 under "Workflow Streamlining". (P63, @dylrei :: Enoch 0.1.0 / Claude Opus
  5.5 2026-12-16 09:42)
- Moved from PARK (`council/projects/parking-lot.md`) at the Operator's request in session, as
  PARK's "How Work Leaves PARK" and its adopted P2 describe: "Workflow Streamlining" now follows
  "Approving a Step", which it revises, with its principles, sequence, and changes required.
  Queuing it for Release 0.4.0 is P64. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 11:23)
- Adopted. `council/releases/release-0_4_0.md` now queues "Workflow Streamlining": "Included
  Work" adds it and says how it changes `T17`; Goal 2 no longer says "using 1.0.0's Intent and
  Design Choices as they are", which is now a baseline assumption under "Included Work", starting
  with replacing 1.0.0 AUTO D9, with `T28`'s automation staying in 0.6.0; and "Completion
  Criteria" adds closing a step before the approval and Enoch creating the next step's branch
  after it. (P64, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 11:25)
- Moved from PARK (`council/projects/parking-lot.md`) at the Operator's request in session,
  where it was PARK P5, adopted with existing Validation documents keeping their names: "Validation
  Document Names" now follows "Verification and Validation Templates". Queuing it for Release
  0.3.0 is P65. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 13:20)
- Adopted. `council/releases/release-0_3_0.md` now queues "Validation Document Names": "Included
  Work" adds it; Goal 2 no longer says "using 1.0.0's Intent and Design Choices as they are",
  which is now a baseline assumption under "Included Work" that also covers 0.2.0's documents,
  starting with the change to 0.2.0 AUTO D6; and "Completion Criteria" adds 0.3.0's Validation
  document as `0_3_0-validation.md` with an unquoted `name`. (P65, @dylrei :: Enoch 0.1.0 /
  Claude Opus 5.5 2026-12-16 13:21)
- Adopted PARK P8 (`council/projects/parking-lot.md`). "Major Release Decomposition" now stacks
  every minor Release's `rc` on the major release's `plans` branch, created once the previous
  minor Release is completed, merges it back into `plans` rather than `main`, and stacks the major
  release's `verification` on `plans` after its last minor Release. "Completing a Release" merges
  a Release Branch into its parent with a merge commit, retargets PRs to that parent, and, when the
  parent is `main`, merges `main` down every open Release stack. (@dylrei :: Enoch 0.1.0 / Claude
  Opus 5.5 2026-12-16 14:36)
- Adopted. "Verification and Validation Templates" now names the Validation document
  `<release-tag-with-underscores>-validation` (e.g. `0_3_0-validation`), as "Validation Document
  Names" sets, so the feature text matches 0.3.0 AUTO D1. (P66, @dylrei :: Enoch 0.1.0 / Claude
  Opus 5.5 2026-12-17 12:01)
- Adopted by the Operator in session, with the first of its two options. "UAT Isolation" now has a
  UAT run 999.0.0's Intent, Design Choices, and Plans as step runs, with minimal documents, before
  998.1.0 starts, as 0.3.0's UAT did. `uat-setup` still has to say so; Jefferson applies it.
  (P68, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:46)
- Adopted by the Operator in session, with branches created without upstream tracking. "UAT
  Isolation" now says so, and how a `.git/config` lock error is reported. `uat-setup` and
  `uat-cleanup` still have to say so; Jefferson applies it. (P71, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:46)
- Adopted by the Operator in session. "Devcontainer" now has the `make` targets that run `docker
  compose` set `DOCKER_CLI_HINTS=false`. The `Makefile` change is still to be applied.
  (P72, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:46)
- Adopted by the Operator in session, as revised. "Completing a Release" now has one codeowner
  approval of the `rc` PR, on the completion commit, authorize the tag and the merge, in place of
  the Slack approval and Confirmation, with Validation's approval starting the completion and the
  tag made after the approval from Release 0.4.0. "High-Level Sequence", "Usage Check", and
  "Listener and Dispatch" match it. As Process Fixes, Jefferson still has to change
  `completing-a-release`, `release-approval`, and `METHODOLOGY.md` ("Release", when `RELEASED` is
  set), and the Operator decides whether Enoch needs a grant in `council/ROLES.md` to set step
  documents to `REVIEW`. (P74, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:53)
- Adopted by the Operator in session, for Release 0.4.0. "Devcontainer" now says a clone's
  submodules are initialized at their pinned commits. They are on `github.com`, which is already on
  the allowlist. (P69, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Adopted by the Operator in session, for Release 0.4.0. "Devcontainer" now says an allowlisted host
  stays reachable when its addresses change; 0.4.0's Design Choices pick how. (P70, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Adopted by the Operator in session, for Release 0.4.0, with the first of its two options: "Usage
  Check" now has `COUNCIL_USAGE_CACHE` passed through to the devcontainer for one command.
  (P73, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Resolved by the Operator in session: step documents' numbered items (D, T, R, LC) keep their
  numbering within each Release, and a reference to another Release's item always names the Release
  (e.g. "0.3.0 AUTO R22"). Jefferson still has to add this to `METHODOLOGY.md`. (Q22, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 18:55)
- Adopted by the Operator in session, for Release 0.4.0. "Devcontainer" now has `make` targets say
  when `docker` is missing. (P75, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Adopted by the Operator in session. "Completing a Release" now has Enoch run the worktree commands
  where its session allows it. Jefferson still has to change `completing-a-release`, with P74's
  changes. (P76, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Closed as obsolete with P76: in a devcontainer, Enoch runs plain `git worktree` commands, so the
  `EnterWorktree` hooks are not needed. (P62, Q19, Q20, Q21, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Adopted by the Operator in session, for Release 0.4.0. "Agent Tasking" now keeps open Tasks in a
  SQLite database reached through `council-task`, and commits completed ones at the end of each step
  and of the Release. "High-Level Sequence" and "Completing a Release" match it. Jefferson still has
  to change the Task text in `FRAMEWORK.md` and `METHODOLOGY.md`, and the Operator the Task grants in
  `council/ROLES.md`. The Future item on push races between agents adding Tasks to the Release Branch
  is closed, since Tasks are no longer pushed there. (P77, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Decided by the Operator in session: a minimal Dispatch moves from Release 0.5.0 to 0.4.0, as
  "Listener and Dispatch" now says. (@dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:16)
- Resolved by the Operator in session, with Release 0.4.0's Q1. "Usage Check" now says that only
  interactive sessions refresh the cache, and that with no terminal nothing starts above 95%, or when
  the cache is missing or more than 5 hours old. (P67, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 19:19)
- The changes that earlier entries say were still to be applied are applied on `agent/1.0.0/plans`:
  P68, P71, P74, P76, P77, and Q22 by Jefferson in `31ba7c1` and `d52d779`; the `council/ROLES.md`
  grants for P74 and P77 by the Operator in `effd063`; and P72's `Makefile` setting by the Operator
  in `594ebe3`, whose effect on Docker Desktop's hints is still to be checked on the host. Enoch
  checked Jefferson's changes against this document. (P68, P71, P72, P74, P76, P77, Q22, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:21)
- Adopted by the Operator in session, for Release 0.4.0. The devcontainer image has no text editor, so
  the Operator could not edit a file in its shell; "Devcontainer" now has the image include `vim`.
  (P78, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:21)
- Adopted by the Operator in session, for Release 0.4.0, to be kept small. "Devcontainer" now says
  copied text reaches the host's clipboard, by an easy fix or a `make` target. On 2026-12-18 in
  devcontainer 0, `/copy` reported success but the Operator could not paste, and reports the same in
  Release 0.3.0's UAT; the cause is not known. Until then, on the host: `docker exec
  council-0-devcontainer-1 cat /tmp/claude-1000/copy.text | pbcopy`. (P79, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-18 20:24)
- Adopted by the Operator in session, for Release 0.4.0. "High-Level Sequence" now has the Operator
  tell Enoch of an approval until GitHub approvals become Events, with Enoch checking it on GitHub
  and no session watching the PR, and says 0.4.0 closes its own steps this way from Verification on.
  (P80, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:10)
- Adopted by the Operator in session. "Agent Tasking" now says Slack messages to an Operator come in
  Release 0.5.0, and that in 0.4.0 the Operator finds waiting Tasks with `council-task`.
  (P81, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:10)
- Adopted by the Operator in session, for Release 0.4.0. "Listener and Dispatch" now holds a Task
  whose session fails or makes no progress until the Operator says so, and lets the Operator stop
  Dispatch without stopping the devcontainer. (P82, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:10)
- Adopted by the Operator in session, for Release 0.4.0, with fixes from Hamilton. "Listener and
  Dispatch", "Agent Tasking", and "High-Level Sequence" now carry the answers to Q6-Q11 of 0.4.0's
  Intent. The fixes: "Devcontainer" also carries Q12 (the Operator decides when the changed firewall
  has been shown to work), and "High-Level Sequence" has a one-time exception that lets Enoch accept
  Implementation's approval when only the `WIP` commit follows it. (P83, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-18 22:21)
- Adopted by the Operator in session, once Release 0.4.0's Design Choices were Accepted (PR #45).
  "Devcontainer", "Agent Tasking", "Enoch", "Listener and Dispatch", "Build Workflow", "Completing a
  Release", "Workflow Streamlining", and "UAT Isolation" now match them (0.4.0 AUTO D1, D3, D6-D18,
  and D20-D23). (P84, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-18 23:28)
- Updated at the Operator's request in session, to match 0.4.0 AUTO `T15`. "Completing a Release" and
  "UAT Isolation" now say that `make complete-release` makes only the completion commit and no tag,
  and the text for the unpushed local tag is gone. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-21 19:55)

## Future
- Use cases for running more than one devcontainer (e.g. Validation testing), and what each needs
  (credentials, branch, which agents run there). (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:00)
