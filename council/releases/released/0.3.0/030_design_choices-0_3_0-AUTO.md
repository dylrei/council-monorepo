---
name: 0_3_0-AUTO
status: COMPLETED
project: AUTO
release: 0.3.0
description: >-
  Design Choices for AUTO in Release 0.3.0, the second minor Release of 1.0.0
---
# Design Choices for AUTO in 0.3.0

## Context
Responds to the Accepted Intent `020_intent/0_3_0-AUTO.md`: agents work without permission prompts 
in an isolated devcontainer, `make enoch` checks plan usage before starting, and the UAT procedures 
are written and first used in 0.3.0's own Validation. Validation documents get names in the form 
`<release-tag-with-underscores>-validation`. As a canary, each gap found becomes a Proposal in 
AUTO.

Release 0.3.0 is the second minor Release of 1.0.0. This document refers to the Accepted Design 
Choices for AUTO in 1.0.0 (`030_design_choices/1_0_0-AUTO.md`), and to 0.2.0's 
(`council/releases/released/0.2.0/030_design_choices-0_2_0-AUTO.md`) where they decide something 
1.0.0's do not, for whatever does not change (`METHODOLOGY.md` "Intent"). It records below which 
of those decisions 0.3.0's scope brings into play, and where it calls for new ones.

### Evaluation of the 1.0.0 and 0.2.0 Design Choices
0.3.0's scope is the four AUTO items in its Release document's "Included Work": `T5`-`T10` of 
`040_plans/1_0_0-AUTO.md` and "Validation Document Names". The "Decisions" lines of those tickets 
name AUTO D7, D10, D12, D13, D14, D17, D24, D25, D29, and D30, plus AUTO's feature text ("Usage 
Check", "UAT Isolation").
 - **Apply as they are:** D2 (Python in this repository), D7 (a firewall inside each devcontainer 
   enforces the allowlist), D12 (headless sessions in devcontainers bypass permission prompts), 
   D13 (devcontainer files are committed; `make setup` renders local values), D14 (each 
   devcontainer has its own credentials), D17 (UAT mode comes from the branch name), D18 (Enoch 
   keeps no state of its own, for its UAT cleanup), D24 (each of Enoch's procedures is its own 
   skill), D30 (each devcontainer clones the repository into its own volume).
 - **Apply in part:** D10, only its terminal half: `make enoch` uses the launcher and other 
   `make <agent>` commands do not; Dispatch arrives in 0.5.0. D25, only its refusal of `LOCAL=1` 
   for agents other than Jefferson and Enoch; the `TASK=` prompt waits for Tasks (0.4.0, `T13`). 
   D29: no Listener or Dispatch runs in 0.3.0, so a stack is only a devcontainer; its rule that a 
   UAT runs as its own stack bears on where a UAT runs.
 - **Replaced by rule:** D1, as in 0.2.0: under AUTO P57 (`METHODOLOGY.md` "Intent"), 0.3.0 has 
   this document, which refers to the 1.0.0 document.
 - **Changed:** 0.2.0 AUTO D6's Validation `name`, by "Validation Document Names" (the Intent's 
   one departure from 1.0.0's).
 - **Do not come into play:** D3-D6, D8, D9, D11, D15, D16, D19-D23, D26-D28, D31-D33 (Dispatch, 
   the Listener, the Event queue, ticks, the Slack path of the launcher, Tasks, and GitHub 
   interaction belong to Tranches C-E), and 0.2.0 AUTO D1-D5 (completing a Release from a 
   worktree), which 0.3.0 does not change.

## Decisions
### D1: Validation documents are named `<release-tag-with-underscores>-validation`
- **Decision:** `100_validation/.template.md` MUST use `name: 
  <release-tag-with-underscores>-validation`, unquoted, and each Validation document's file name 
  MUST match its `name` (e.g. `0_3_0-validation.md`), starting with 0.3.0's own. 
  `100_validation/0_1_0.md` and 0.2.0's `0_2_0.md` MUST keep their names. 0.2.0 AUTO D6's rule for 
  the Verification template is unchanged.
- **Options considered:** the `-validation` suffix; the quoted `"<release-tag-with-underscores>"` 
  that 0.2.0 AUTO D6 set.
- **Rationale:** unquoted, a bare underscored tag such as `9_8_7` reads in YAML as an integer, so 
  D6's form needs quotes. With the suffix, every `name` is a string without quotes, as the other 
  step documents' are ("Validation Document Names").
- **Consequences:** two forms of Validation file name exist side by side. The completion finds 
  step documents by their frontmatter, so both are archived the same way. The template's tests 
  (0.2.0 AUTO R2, R3) change with it.
- **Boundaries:** changes 0.2.0 AUTO D6, as "How Work Leaves PARK" requires a minor Release to 
  record (`council/projects/parking-lot.md`).

### D2: The image's settings are Claude Code's managed settings
- **Decision:** The image's settings (AUTO D12) MUST be Claude Code's managed settings file in the 
  image (`/etc/claude-code/managed-settings.json`). It MUST bypass permission prompts, turn off 
  Claude Code's own sandbox, deny pushes to `main` and force pushes, and set the usage-cache 
  statusline (D5). The deny of `scripts/agent-gh pr merge` to every agent but Enoch MUST stay in 
  the committed `.claude/<agent>-settings.json` files, which `make <agent>` passes with 
  `--settings`.
- **Options considered:** managed settings in the image; user settings in the image; settings 
  files in the clone.
- **Rationale:** nothing in the clone, which agents can change, can override managed settings. 
  The firewall (D3) is the fence, so Claude Code's sandbox adds only prompts a headless session 
  cannot answer. The merge deny already differs by agent, in files that change by review.
- **Consequences:** the push denies match command prefixes, so they back up, and do not replace, 
  the repository's own protection of `main`. Easy to tighten by changing the file.
- **Boundaries:** refines AUTO D12.

### D3: Sessions run as a non-root user behind a firewall checked at start
- **Decision:** Sessions, `make exec` shells, and every other process an Operator or agent starts 
  in a devcontainer MUST run as a non-root user with no `sudo`. The entrypoint MUST apply the 
  firewall (AUTO D7) as root and then drop to that user. The allowlist MUST name exact hosts, with 
  no wildcards, resolved when the container starts, and MAY add GitHub's published address 
  ranges. After applying the firewall, the entrypoint MUST check that an allowlisted host is 
  reachable and that a host off the allowlist is not, and the container MUST stop if either check 
  fails.
- **Options considered:** a non-root user with the firewall applied by the entrypoint; a user 
  allowed to run only the firewall script through `sudo`; root sessions.
- **Rationale:** a session that can run `iptables` could undo its own fence. The start-time check 
  makes "Firewall first" hold every time a container starts, not only when it was first shown.
- **Consequences:** a host whose addresses change after start is unreachable until the container 
  restarts, and a service that needs a wildcard (e.g. Slack's Socket Mode hosts) has each host 
  listed. Which hosts Claude Code needs for login and use is settled when the image is built 
  (`T5`).
- **Boundaries:** refines AUTO D7.

### D4: A devcontainer reaches GitHub as the App through environment and git config
- **Decision:** The compose file `make setup` renders (AUTO D13) MUST set the App's ID, 
  installation ID, and key path, and the bot's git identity, as environment variables. The image's 
  system git config MUST set the App's credential helper (`scripts/github_app_token.py`). A new 
  environment variable MUST let the token cache live at a writable path; without it, the cache 
  stays next to the key, as on the host.
- **Options considered:** a configurable cache path; mounting the key's folder writable; no cache.
- **Rationale:** AUTO D14 mounts the key read-only, so a cache next to it cannot be written. A 
  writable key folder would let a session change the key.
- **Consequences:** one more environment variable. The host keeps its current setup.
- **Boundaries:** refines AUTO D14 and AUTO D30.

### D5: `make enoch` checks usage on both paths
- **Decision:** `make enoch` MUST start Enoch through the launcher with `LOCAL=0` and with 
  `LOCAL=1`. The launcher MUST read the cache named by `COUNCIL_USAGE_CACHE`, one cache per Claude 
  login. In a devcontainer, the image's managed settings (D2) set the statusline, and the cache 
  MUST sit in that devcontainer's Claude login volume. On the host, `.claude/enoch-settings.json` 
  MUST set the same statusline, and the cache MUST sit at a git-ignored path.
- **Options considered:** the check on both paths; the check only in devcontainers.
- **Rationale:** the Completion Criterion says "`make enoch` asks before starting above 95%" 
  without naming `LOCAL`.
- **Consequences:** Enoch's host sessions show the usage-cache statusline in place of the 
  Operator's own.
- **Boundaries:** refines AUTO D10 and "Usage Check".

### D6: The launcher and the usage cache are Python, run where the session runs
- **Decision:** The launcher and the usage-cache script MUST be Python modules in 
  `src/council_monorepo/`, behind thin shell wrappers at `scripts/launch-agent` and 
  `scripts/usage-cache` (AUTO D2). The launcher MUST run where the session will run: for 
  `LOCAL=0`, `make enoch` runs it inside the devcontainer through `docker compose exec -it`, so it 
  reads that container's cache and asks at the Operator's terminal.
- **Options considered:** Python behind wrappers; shell scripts; running the launcher on the host 
  for every session.
- **Rationale:** the cache belongs to the Claude login of the place the session runs, and the 
  logic (windows, `resets_at`, the 95% threshold) is easy to test in Python.
- **Consequences:** the wrappers keep the names the feature text uses, so Dispatch (0.5.0) calls 
  the same command.

### D7: `make` does not start a devcontainer it needs
- **Decision:** When devcontainer `INDEX` is not running, `make <agent>` with `LOCAL=0` and 
  `make exec` MUST stop with a message naming `make start INDEX=<n>`, and MUST NOT start the 
  container.
- **Options considered:** stop with a message; start the container first.
- **Rationale:** starting a container clones, mounts credentials, and applies the firewall (D3), 
  which the Operator starts on purpose with `make start`.
- **Consequences:** one more command when the container is down.

### D8: The Dockerfile pins its versions
- **Decision:** The Dockerfile MUST pin the versions of its base image, Claude Code, uv, and `gh`.
- **Options considered:** pinned versions; latest at build time.
- **Rationale:** what agents run then changes only by review, like the allowlist (AUTO D7, D13).
- **Consequences:** upgrades are changes to the Dockerfile, reviewed like any other.

### D9: A UAT runs in a staging devcontainer, except 0.3.0's
- **Decision:** A UAT MUST run in a staging devcontainer apart from devcontainer 0, which UAT 
  cleanup tears down (`T10`). 0.3.0's Validation is the exception: its UAT MUST run in 
  devcontainer 0, and no devcontainer is torn down after it.
- **Options considered:** a staging devcontainer for every UAT; devcontainer 0 for every UAT; a 
  staging devcontainer except for 0.3.0.
- **Rationale:** running a UAT apart keeps it from the real stack (AUTO D29). For 0.3.0, running 
  devcontainer 0 is itself the proof the Completion Criteria need ("An agent session runs in 
  devcontainer 0 without permission prompts..."), so tearing it down shows nothing.
- **Consequences:** 0.3.0's Validation does not exercise the staging devcontainer's set-up or 
  teardown; the first Release that runs a UAT in a staging devcontainer does.
- **Boundaries:** refines AUTO D29 and "UAT Isolation".

### D10: Enoch does all post-Validation UAT cleanup
- **Decision:** Enoch MUST be able to do every part of a UAT's cleanup after Validation, 
  including tearing down the staging devcontainer (D9), without an Operator action, as D14 
  says.
- **Options considered:** Enoch does all of it; Enoch deletes the branches and asks the Operator 
  to remove the devcontainer, as 0.2.0 AUTO D2 has the Operator handle the completion worktree.
- **Rationale:** cleanup is one procedure, and an Operator step in the middle of it is a gap the 
  automation is meant to close.
- **Consequences:** Enoch needs a way to remove a devcontainer that AUTO D3 does not give any 
  container (D14).
- **Boundaries:** refines "UAT Isolation" and `T10`.

### D11: The staging devcontainer is `INDEX=99`
- **Decision:** Every staging devcontainer (D9) MUST use the reserved index `INDEX=99`, reused by 
  every UAT and emptied by cleanup. Devcontainers for other uses MUST take indexes below it.
- **Options considered:** one reserved index; a new index for each UAT.
- **Rationale:** a fixed index lets `make remove` (D14) refuse every other index, and every UAT 
  reuses its reserved names already ("UAT Isolation").
- **Consequences:** one UAT at a time, as AUTO D29 already requires.

### D12: The UAT procedures are two Enoch skills and a section of `user-acceptance-testing`
- **Decision:** The UAT procedures (`T10`) MUST be written as:
  - `uat-setup`, an Enoch skill (AUTO D24): creates the trivial Release and Project, with the 
    reserved tags (999.0.0, 998.Y.0) and Project code `UATX`, and `agent/uat/<version>/main`;
  - `uat-cleanup`, an Enoch skill: deletes the UAT's `agent/uat/...` branches and, except in 
    0.3.0 (D9), removes the staging devcontainer (D14);
  - a "UAT Isolation" section in `user-acceptance-testing`: when the Validation Author has Enoch 
    run each skill, the `UAT:` PR titles, and the trivial Release's one-step Validation.
  
  `completing-a-release` and `make-release` MUST keep their existing "UAT Form" text.
- **Options considered:** setup and cleanup as Enoch skills, driven from 
  `user-acceptance-testing`; one UAT skill; all of it in `user-acceptance-testing`.
- **Rationale:** creating Releases and deleting branches are Enoch's (`council/ROLES.md` "Enoch 
  Roles", "UAT Branches"), and the Validation Author runs the test.
- **Consequences:** two new skills, and Enoch's `PROFILE.md` says when each applies (AUTO D24).

### D13: 0.3.0's UAT runs the branch cleanup
- **Decision:** 0.3.0's UAT MUST end with `uat-cleanup`, which deletes the `agent/uat/...` 
  branches the UAT created in devcontainer 0 and removes no devcontainer (D9).
- **Options considered:** run the branch cleanup in 0.3.0; skip cleanup in 0.3.0.
- **Rationale:** the cleanup's first use is then part of 0.3.0's Validation, which tests the UAT 
  procedures by using them.
- **Consequences:** the devcontainer teardown is first used by a later Release's UAT.

### D14: Enoch removes the staging devcontainer from a host session, through one `make` target
- **Decision:** Enoch MUST run `uat-cleanup` in a host session (`make enoch LOCAL=1`). A host 
  target, `make remove INDEX=<n>`, MUST remove that devcontainer and its clone volume, keep its 
  Claude login volume, and refuse every index but the staging index (D11). 
  `.claude/enoch-settings.json` MUST allow that one command and let it run outside Claude Code's 
  sandbox (`excludedCommands`). AUTO D3 is unchanged: no container gets the Docker socket.
- **Options considered:** a host session with one allowed target; the Docker socket in Enoch's 
  devcontainer; the Operator removing it when asked.
- **Rationale:** the socket would let a session control the host's Docker, undoing AUTO D3. One 
  target that refuses devcontainer 0 reaches no other Docker command, and the settings change is 
  reviewed like any settings file. The Operator asked that Enoch need no Operator action (D10).
- **Consequences:** `uat-cleanup` cannot run headless in a devcontainer; Dispatch (0.5.0) cannot 
  start it there.
- **Boundaries:** keeps AUTO D3; refines "UAT Isolation".

## Hazards and Guardrails
- *Firewall first: no prompt-free session runs in a devcontainer until it reaches only the 
  allowlisted hosts:* D3 (the check at every start stops the container if it fails, and sessions 
  cannot change the firewall), D2 (prompts are bypassed only by the image's managed settings).
- *The host's working copy is never mounted into a devcontainer:* AUTO D30, unchanged.
- *A UAT never tags the repo or touches `main`:* AUTO D17, unchanged; D2 (pushes to `main` and 
  force pushes denied in every devcontainer).
- *UAT cleanup deletes only `agent/uat/...` branches:* unchanged from 1.0.0 (`council/ROLES.md` 
  "UAT Branches"); D12 (`uat-cleanup` deletes only the UAT's branches), D14 (`make remove` 
  refuses every devcontainer but the staging one, so cleanup can never remove devcontainer 0).
- *Validation by first use, where a defect in the UAT procedures could weaken the Validation that 
  checks them:* D9 (0.3.0's UAT runs in devcontainer 0, whose working is itself what the 
  Completion Criteria check).

## Terms
- **Image's managed settings:** Claude Code's managed settings file built into the devcontainer 
  image, which nothing in the clone can override (D2).
- **Staging devcontainer:** a devcontainer apart from devcontainer 0 in which a UAT runs, 
  `INDEX=99`, torn down by UAT cleanup (D9, D11).

## Prototypes
- None run. The headless-usage and firewall prototype in 1.0.0's Future is settled by `T8` 
  (`040_plans/1_0_0-AUTO.md`).

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the Validation template uses `name: 
  <release-tag-with-underscores>-validation`, unquoted, with matching file names, and existing 
  Validation documents keep their names. Written into D1. (Q1, @dylrei :: Rosalind 0.1.0 / Claude 
  Opus 5.5 2026-12-17 09:49)
- Resolved by the Operator in session: the image's settings are Claude Code's managed settings, 
  and the merge deny stays in the per-agent settings files. Written into D2. (Q2, @dylrei :: 
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:49)
- Resolved by the Operator in session: sessions run as a non-root user with no `sudo`, the 
  entrypoint applies the firewall as root, the allowlist names exact hosts, and a check at every 
  start stops the container if it fails. Written into D3. (Q3, @dylrei :: Rosalind 0.1.0 / Claude 
  Opus 5.5 2026-12-17 09:49)
- Resolved by the Operator in session: the App's settings come from the rendered compose file, 
  the credential helper from the image's git config, and a new environment variable moves the 
  token cache to a writable path. Written into D4. (Q4, @dylrei :: Rosalind 0.1.0 / Claude Opus 
  5.5 2026-12-17 09:49)
- Resolved by the Operator in session: `make enoch` checks usage with `LOCAL=0` and `LOCAL=1`, 
  with one cache per Claude login. Written into D5. (Q5, @dylrei :: Rosalind 0.1.0 / Claude Opus 
  5.5 2026-12-17 09:49)
- Resolved by the Operator in session: the launcher and usage cache are Python behind thin shell 
  wrappers, and the launcher runs where the session runs. Written into D6. (Q6, @dylrei :: 
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:49)
- Resolved by the Operator in session: `make` stops with a message when the devcontainer it needs 
  is not running. Written into D7. (Q7, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 
  09:49)
- Resolved by the Operator in session: the Dockerfile pins its versions. Written into D8. (Q8, 
  @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:49)
- Resolved by the Operator in session: in general a UAT runs in a staging devcontainer that 
  cleanup tears down (`T10`), but 0.3.0 is a special case: running devcontainer 0 is the proof 
  its Validation needs, so its UAT runs there and no teardown is needed. Written into D9. (Q9, 
  @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:49)
- Resolved by the Operator in session: Enoch does all post-Validation cleanup, including tearing 
  down a staging devcontainer, with no Operator action. Written into D10; how Enoch reaches Docker 
  is Q14. (Q10, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:53)
- Resolved by the Operator in session: every staging devcontainer uses the reserved `INDEX=99`, 
  and other devcontainers take lower indexes. Written into D11. (Q11, @dylrei :: Rosalind 0.1.0 / 
  Claude Opus 5.5 2026-12-17 09:55)
- Resolved by the Operator in session: the UAT procedures are Enoch's `uat-setup` and 
  `uat-cleanup` skills and a "UAT Isolation" section in `user-acceptance-testing`. Written into 
  D12. (Q12, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:55)
- Resolved by the Operator in session: 0.3.0's UAT ends with `uat-cleanup`, deleting its 
  `agent/uat/...` branches and removing no devcontainer. Written into D13. (Q13, @dylrei :: 
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 09:55)
- Resolved by the Operator in session: Enoch runs `uat-cleanup` in a host session, where 
  `.claude/enoch-settings.json` allows only `make remove`, which refuses every index but the 
  staging one; no container gets the Docker socket. Written into D14. (Q14, @dylrei :: Rosalind 
  0.1.0 / Claude Opus 5.5 2026-12-17 09:55)

## Future
