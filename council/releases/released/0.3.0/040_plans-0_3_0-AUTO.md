---
name: 0_3_0-AUTO
status: COMPLETED
project: AUTO
release: 0.3.0
description: >-
  Plans for AUTO in Release 0.3.0, the second minor Release of 1.0.0
---
# Plans for AUTO in 0.3.0

## Context
Responds to the Accepted Design Choices `030_design_choices/0_3_0-AUTO.md` (D1-D14), which refer 
to the Accepted Design Choices for AUTO in 1.0.0 (`030_design_choices/1_0_0-AUTO.md`), and to 
0.2.0's where they decide something 1.0.0's do not. This plan delivers the four AUTO items in 
Release 0.3.0's "Included Work": "Devcontainer", "Usage Check" on the terminal path, the 
procedures in "UAT Isolation", and "Validation Document Names". 0.3.0's Validation, the first use 
of the UAT procedures, is not a ticket here.

Release 0.3.0 is the second minor Release of 1.0.0. This document refers to the Accepted Plans for 
AUTO in 1.0.0 (`040_plans/1_0_0-AUTO.md`) for whatever does not change (`METHODOLOGY.md` 
"Intent"), and records below how 0.3.0's Design Choices change Tranche B of those Plans.

### Evaluation of the 1.0.0 Plans
0.3.0's scope is Tranche B of the 1.0.0 Plans (1.0.0 `T5`-`T10`) and "Validation Document Names". 
Tickets in this document are numbered on their own; "1.0.0 `T<n>`" names a ticket of the 1.0.0 
Plans.
 - **Split:** 1.0.0 `T5` (image and `make setup`) becomes `T2` (the image behind a checked 
   firewall) and `T4` (the image's managed settings), so that prompts are bypassed only after the 
   firewall is shown to work (the Intent's "Firewall first"). The merge deny moves out of the 
   image and stays in the per-agent settings files (D2). 1.0.0 `T10` (UAT procedures) becomes `T8` 
   (`make remove`) and `T9` (the skills), because D14 has Enoch remove the staging devcontainer 
   through a host target.
 - **Changed:** 1.0.0 `T6` (now `T3`) by D4 and D7; 1.0.0 `T7` (now `T5`) by D7, with `TASK=` 
   left to 0.4.0 (D25 in part); 1.0.0 `T8` (now `T6`) by D5 and D6; 1.0.0 `T9` (now `T7`) by D5 
   and D6, with `make enoch` using the launcher with `LOCAL=0` and `LOCAL=1`.
 - **Moved:** the firewall half of the prototype that 1.0.0 `T8` was to settle is settled by `T2`, 
   whose check at every container start (D3) shows whether the firewall works under Docker on the 
   Operator's Mac. `T6` settles only whether headless sessions update the usage cache.
 - **Added:** "Validation Document Names" (D1) becomes `T1`.
 - **Blocking edges:** 1.0.0 `T10` was blocked by 1.0.0 `T3`, which 0.2.0 delivered, so `T9` is 
   blocked only by `T8`.
 - **Not in play:** Tranches A and C-E of the 1.0.0 Plans.

## Tickets
### T1: Validation document names
- **Delivers:** `100_validation/.template.md` uses `name: <release-tag-with-underscores>-validation`, 
  unquoted, and each Validation document's file name matches its `name` (e.g. 
  `0_3_0-validation.md`), starting with 0.3.0's own. The tests that fill in the template (0.2.0 
  AUTO R2, R3) and any rule or text that names a Validation file 
  `<release-tag-with-underscores>.md` change with it. Existing Validation documents keep their 
  names. `make check` passes on a filled-in copy whose tag would read in YAML as an integer 
  without the suffix (e.g. 9.8.7).
- **Decisions:** `AUTO D1`
- **Blocked by:** None
- **Estimate:** less than 1 session
- **Boundaries:** changes 0.2.0 AUTO D6 ("How Work Leaves PARK", `council/projects/parking-lot.md`)

### T2: Devcontainer image behind a checked firewall
- **Delivers:** the Dockerfile, compose template, entrypoint, firewall script, and allowlist, 
  committed under `.devcontainer/`. The Dockerfile pins its base image, Claude Code, uv, and `gh`. 
  Every process an Operator or agent starts runs as a non-root user with no `sudo`. The entrypoint 
  applies the firewall as root from an allowlist of exact hosts (GitHub, Anthropic, Slack, the 
  Python package index), resolved at start, optionally with GitHub's published address ranges; it 
  then checks that an allowlisted host is reachable and a host off the allowlist is not, stops 
  the container if either check fails, and drops to the user. `make setup` renders a local compose 
  file from environment variables into a path git ignores. Settles which hosts Claude Code needs 
  for login and use, and whether the firewall works under Docker on the Operator's Mac. Prompts 
  are not bypassed in this ticket.
- **Decisions:** `AUTO D3`, `AUTO D8`, `AUTO D7` and `AUTO D13` (1.0.0)
- **Blocked by:** None
- **Estimate:** 2 sessions; Operator builds and runs the image under Docker

### T3: `make start` and `make exec`
- **Delivers:** `make start INDEX=<n>` (default 0) starts a devcontainer that, on first start, 
  clones the repository into a named volume for that `INDEX` through the App's credential helper, 
  set in the image's system git config. The rendered compose file sets the App's ID, installation 
  ID, and key path and the bot's git identity as environment variables; the key is mounted 
  read-only, and a new environment variable puts the token cache at a writable path (without it, 
  the cache stays next to the key, as on the host). Slack tokens come from an ignored env file, and 
  the Claude login is kept in a named volume. The host's working copy is never mounted. `make exec 
  INDEX=<n>` opens a shell in it. When devcontainer `INDEX` is not running, `make exec` stops with 
  a message naming `make start INDEX=<n>` and does not start it.
- **Decisions:** `AUTO D4`, `AUTO D7`, `AUTO D14` and `AUTO D30` (1.0.0)
- **Blocked by:** `T2`
- **Estimate:** 1 session; Operator logs in to Claude once in devcontainer 0

### T4: Prompt-free sessions
- **Delivers:** the image's managed settings (`/etc/claude-code/managed-settings.json`) bypass 
  permission prompts, turn off Claude Code's own sandbox, and deny pushes to `main` and force 
  pushes. A session started through `make exec` in devcontainer 0 runs without prompts, and its 
  push to `main` or force push is refused. The usage-cache statusline is added by `T6`.
- **Decisions:** `AUTO D2`, `AUTO D12` (1.0.0)
- **Blocked by:** `T3`
- **Estimate:** less than 1 session; Operator runs a session through `make exec`

### T5: `make <agent>` in a devcontainer
- **Delivers:** `make <agent> LOCAL=0 INDEX=<n>` (defaults `LOCAL=0`, `INDEX=0`) starts the 
  agent's session in devcontainer `n`, keeping `STEP=` and passing the committed 
  `.claude/<agent>-settings.json` with `--settings`, which keeps the deny of `scripts/agent-gh pr 
  merge` for every agent but Enoch. When devcontainer `INDEX` is not running, it stops with a 
  message naming `make start INDEX=<n>`. `LOCAL=1` starts the session in the current directory 
  with the repository's current settings, and the Makefile refuses `LOCAL=1` for any agent other 
  than Jefferson and Enoch. `TASK=` waits for 0.4.0 (1.0.0 `T13`).
- **Decisions:** `AUTO D7`, `AUTO D12` and `AUTO D25` (1.0.0, in part)
- **Blocked by:** `T4`
- **Estimate:** less than 1 session; Operator starts an agent session in devcontainer 0

### T6: Usage cache
- **Delivers:** a Python module in `src/council_monorepo/` behind a thin wrapper, 
  `scripts/usage-cache`, that, run as the statusline, writes the `rate_limits` object and the time 
  to the cache named by `COUNCIL_USAGE_CACHE`, one cache per Claude login. In a devcontainer, the 
  image's managed settings set the statusline and the cache sits in that devcontainer's Claude 
  login volume; on the host, `.claude/enoch-settings.json` sets the same statusline and the cache 
  sits at a git-ignored path. Settles whether headless (`claude -p`) sessions update the cache.
- **Decisions:** `AUTO D5`, `AUTO D6`, AUTO "Usage Check"
- **Blocked by:** `T4`
- **Estimate:** 1 session; Operator runs a headless session in a devcontainer

### T7: Launcher, terminal path
- **Delivers:** a Python module in `src/council_monorepo/` behind a thin wrapper, 
  `scripts/launch-agent <agent>`, that reads the cache, takes the highest `used_percentage` among 
  windows whose `resets_at` has not passed, and above 95% asks at the terminal before starting; 
  with no cache or only expired windows it starts the agent. The launcher runs where the session 
  will run: `make enoch` with `LOCAL=0` runs it inside the devcontainer through `docker compose 
  exec -it`, and with `LOCAL=1` on the host. Other `make <agent>` commands do not use it.
- **Decisions:** `AUTO D5`, `AUTO D6`, `AUTO D10` (1.0.0, its terminal half)
- **Blocked by:** `T5`, `T6`
- **Estimate:** 1 session; Operator runs `make enoch` with `LOCAL=0` and `LOCAL=1`

### T8: `make remove` for the staging devcontainer
- **Delivers:** a host target, `make remove INDEX=<n>`, that removes that devcontainer and its 
  clone volume, keeps its Claude login volume, and refuses every index but the staging index, 99. 
  `.claude/enoch-settings.json` allows that one command and lets it run outside Claude Code's 
  sandbox (`excludedCommands`). No container gets the Docker socket.
- **Decisions:** `AUTO D11`, `AUTO D14`, `AUTO D3` (1.0.0, unchanged)
- **Blocked by:** `T3`
- **Estimate:** less than 1 session; Operator starts devcontainer 99 to test it

### T9: UAT procedures
- **Delivers:** the UAT Isolation rules written into the skills that run a UAT:
  - `uat-setup`, an Enoch skill: creates the trivial Release and Project, with the reserved tags 
    (999.0.0, 998.Y.0) and Project code `UATX`, and `agent/uat/<version>/main`;
  - `uat-cleanup`, an Enoch skill, run in a host session (`make enoch LOCAL=1`): deletes the UAT's 
    `agent/uat/...` branches and, except in 0.3.0, removes the staging devcontainer with `make 
    remove INDEX=99`, with no Operator action;
  - a "UAT Isolation" section in `user-acceptance-testing`: when the Validation Author has Enoch 
    run each skill; that the UAT runs in the staging devcontainer (`INDEX=99`), except 0.3.0's, 
    which runs in devcontainer 0 and removes none; the `UAT:` PR titles; the trivial Release's 
    one-step Validation; and that the trivial Release reaches `make-release` and `make 
    complete-release` on UAT-form branches, with the `git tag` commands they log recorded in the 
    Results, which checks 1.0.0 `T3`'s tag logging (Release 0.3.0, "Completion Criteria").
  
  Enoch's `PROFILE.md` says when each skill applies. `completing-a-release` and `make-release` 
  keep their existing "UAT Form" text.
- **Decisions:** `AUTO D9`, `AUTO D10`, `AUTO D12`, `AUTO D13`, `AUTO D14`, `AUTO D17`, 
  `AUTO D24` and `AUTO D29` (1.0.0), AUTO "UAT Isolation"
- **Blocked by:** `T8`
- **Estimate:** 1 session

## Tranches and Sequence
### Tranche A: Validation Document Names
- **Tickets:** `T1`
- **Done when:** the Validation template uses the `-validation` name, and `make check` passes on 
  a filled-in copy.
- **Why this order:** it is the smallest and depends on nothing, and 0.3.0's own Validation 
  document needs it.

### Tranche B: Devcontainer 0, firewall first
- **Tickets:** `T2`, `T3`, `T4`, `T5`
- **Done when:** an agent session runs in devcontainer 0 without permission prompts, behind the 
  allowlist, with its own clone and credentials.
- **Why this order:** "Firewall first": prompts are bypassed (`T4`) only after `T2` shows the 
  container reaches only the allowlisted hosts. Every later ticket runs in or against a 
  devcontainer.

### Tranche C: Usage Check
- **Tickets:** `T6`, `T7`
- **Done when:** `make enoch` asks before starting above 95% of plan usage, with `LOCAL=0` and 
  `LOCAL=1`.
- **Why this order:** the statusline is set in the image's managed settings (`T4`), and 
  `make enoch LOCAL=0` needs `make <agent>` in a devcontainer (`T5`).

### Tranche D: UAT procedures
- **Tickets:** `T8`, `T9`
- **Done when:** the UAT procedures are written, and `make remove` removes devcontainer 99 and 
  refuses every other index. Their first use is 0.3.0's Validation.
- **Why this order:** last, as the Intent's only priority is readiness for 0.3.0's own 
  Validation, which runs in devcontainer 0 (Tranche B) and checks the work of every earlier 
  Tranche. `T8` needs `make start` (`T3`).

## Dependencies
- Operator actions: building and running the image under Docker (`T2`); logging in to Claude once 
  per devcontainer (`T3`, and devcontainer 99 for `T8`); running sessions to show prompt-free 
  work, the headless statusline, and the launcher (`T4`-`T7`); setting the environment variables 
  `make setup` renders, including the App's settings (`T2`, `T3`).
- External services: the Council GitHub App, the Slack app configured for 0.1.0, and a Claude 
  login per devcontainer.
- `council/ROLES.md` "UAT Branches" already lets Enoch delete `agent/uat/...` branches at UAT 
  cleanup (`T9`).

## Risks
- If the firewall does not work under Docker on the Operator's Mac (`T2`), D3 and AUTO D7 need 
  another design before any prompt-free session runs, and Tranches B-D wait.
- If headless sessions do not run the statusline (`T6`), the cache is refreshed only by terminal 
  sessions. That does not block 0.3.0's terminal path, but Usage Check needs another design before 
  Dispatch (1.0.0 `T21`, 0.5.0).
- Which hosts Claude Code needs for login and use is unknown until `T2`; a missing host stops the 
  container at start.
- Validation by first use: a defect in `T9`'s procedures could weaken the Validation that checks 
  them (Intent, "Tradeoffs and Options Considered").
- As a canary, each step may find gaps that become AUTO Proposals and change later tickets.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the ticket breakdown, blocking edges, and tranches were 
  approved as proposed, with 1.0.0 `T5` split into `T2` and `T4`, 1.0.0 `T10` split into `T8` and 
  `T9`, the firewall half of 1.0.0 `T8`'s prototype settled by `T2`, and "Validation Document 
  Names" as `T1`. The check of 1.0.0 `T3`'s tag logging is part of the UAT procedures, written into 
  `T9`. (@dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 11:19)

## Future
