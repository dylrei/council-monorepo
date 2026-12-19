---
name: 0_4_0-AUTO
status: REVIEW
project: AUTO
release: 0.4.0
description: >-
  Requirements for AUTO in Release 0.4.0, the third minor Release of 1.0.0
---
# Requirements for AUTO in 0.4.0

## Context
Responds to the Accepted Plans `040_plans/0_4_0-AUTO.md` (`T1`-`T20`) and Design Choices 
`030_design_choices/0_4_0-AUTO.md` (`D1`-`D24`). A bare `T<n>`, `D<n>`, `R<n>`, or `LC<n>` is 
0.4.0's; another Release's is named with that Release.

Automated tests MUST pass under `make test` with no network access, no Docker, and no Claude login, 
using stand-ins for `docker`, `claude`, and `gh`. They are written in this step in 
`src/council_monorepo/tests/auto/test_0_4_0_t<n>_<slug>.py`, each named after its requirement and 
marked `xfail(strict=True)` until Implementation makes it pass and removes the marker. A test of 
behaviour that already holds carries no marker. Older tests that assert behaviour this Release 
changes move to these files in this step, rewritten, so Implementation changes no tests.

Behaviour a test cannot show gets a live check, performed by the Operator during Implementation 
unless it says otherwise, and recorded in the Implementation document's "Requirements Coverage". A 
failed live check blocks its ticket, except as the Plans' "Risks" say for `T3`.

"Text test" below means an automated test of a document's text. Whether the procedure works is 
shown by 0.4.0's Validation.

### Interfaces
Fixed here so that the tests can be written first. Everything else is Implementation's choice.
 - **Installed commands:** `council-task`, `council-task-session <agent> <task>`, and 
   `council-dispatch`, each the same as `python -m council_monorepo.` followed by `council_task`, 
   `task_session`, or `dispatch`. `council-dispatch --once` makes one pass, waits for the session it 
   starts, if any, and exits. All three run from inside a clone of the repository.
 - **Environment:** `COUNCIL_AGENT` (the agent's `name`), `COUNCIL_DISPATCH=1` (a session Dispatch 
   started), `COUNCIL_TASKS_DIR` (the database, `logs/`, and locks), and `COUNCIL_TASK_CLONES_DIR` 
   (clones, each named for its Task).
 - **`council-task`:** `ask <id> <text>`, `propose <id> <text>`, `answer <id> <Q-or-P-number> 
   <text>`, `status <id> <status>`, `wait <id> author|owner|operator|<task>...`, `hold <id> 
   <reason>`, `release <id>`. `create` reads the body from `--body-file` or standard input, and 
   takes `--ask-operator <text>`. `release` takes `--family`. `list` takes `--waiting-for operator`, 
   `--held`, and `--all` (completed Tasks too). `dispatch off` takes `--now`.
 - **`show --json`:** an object with `name`, `title`, `body`, `owner`, `author`, `reviewers`, 
   `branch`, `status`, `waits_for` (`author`, `owner`, `operator`, a list of Tasks, or null when 
   completed), `held` (the reason, or null), `claimed`, `family` (names, its own included), 
   `questions` (each with `id`, `text`, `answer`), `history` (each with `actor`, `time`), `logs` 
   (paths), and `clone` (a kept clone's path, or null). `list --json` is an array of objects with at 
   least `name`, `status`, `waits_for`, `held`, and `claimed`. When the owner is an Operator, waiting 
   for the owner is `operator`.
 - **`dispatch status --json`:** an object with `on`, `running` (a Task or null), `idle_reason`, 
   `max_sessions`, and `max_hours`.
 - **Dispatch's times:** `council_monorepo.dispatch` has `INTERVAL` (10) and `KILL_AFTER` (30), in 
   seconds, read when they are used, and `main()`, which reads the command line.
 - **Firewall:** `.devcontainer/keep-running.sh <name> <command...>` restarts the command within 5 
   seconds of its stopping. `.devcontainer/refresh_hosts.py` uses only the standard library and has 
   `INTERVAL`, `EXPIRY` (seconds), and `Refresher(hosts, resolve, open_address, close_address, 
   hosts_file, clock, log)`, whose `refresh()` makes one pass. `resolve(host)` returns addresses or 
   raises `OSError`.
 - **Approval check:** `council_monorepo.check_approval`, wrapped by `scripts/check-approval`, reads 
   GitHub only with `scripts/agent-gh api`, at the REST paths `pulls/<n>`, `pulls/<n>/reviews`, 
   `issues/<n>/comments`, and `commits/<sha>/check-runs`. The App is `council-agent[bot]`.

## Requirements
### T1: Submodules and `vim` in the devcontainer
- **R1** The entrypoint MUST initialize the clone's submodules at their pinned commits, as
  `council`, both after a first clone and when it reuses one. A failure MUST be reported in the
  container's log and MUST NOT stop the container.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test; live check LC1
- **R2** The image MUST include `vim`.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test; live check LC1

#### Live checks
- **LC1** The Operator rebuilds a devcontainer. `git submodule status` in its clone MUST show every
  submodule at its pinned commit, and `vim` MUST open a file.

### T2: `make` targets that explain themselves, a test cache, and `make copy`
- **R3** Every `make` target that runs `docker` MUST, when `docker` is missing, exit non-zero, say
  so, and say that the command runs on the host.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test
- **R4** When `docker compose ps` fails, a target that needs a running devcontainer MUST show its
  error and exit non-zero, and MUST NOT say that the devcontainer is not running.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test
- **R5** `COUNCIL_USAGE_CACHE=<path> make enoch` MUST pass that path into the devcontainer for that
  command only. When it is unset, the devcontainer's own value MUST apply.
  - **Decisions:** `AUTO D5`
  - **Verified by:** automated test; live check LC2
- **R6** `make copy INDEX=<n>` (default 0) MUST put the text `/copy` last saved in running
  devcontainer `n` on the host's clipboard, unchanged. When there is none, it MUST exit non-zero,
  say so, and leave the clipboard alone. Without `pbcopy` (any host but macOS), it MUST exit
  non-zero and say that only macOS is supported.
  - **Decisions:** `AUTO D7`
  - **Verified by:** automated test; live check LC2

#### Live checks
- **LC2** On the host, the Operator uses `/copy` then `make copy`, twice in a row with different
  text, and each paste MUST be right. With a test cache above 95%, `COUNCIL_USAGE_CACHE=<path> make
  enoch` MUST ask before starting while another session runs.

### T3: Allowlisted hosts stay reachable
- **R7** The entrypoint MUST be able to keep a process running beside the container's main one: it
  restarts the process when it stops and logs that it did. This MUST be its own commit, before the
  rest of `T3`.
  - **Decisions:** `AUTO D6`, `AUTO D12`
  - **Verified by:** automated test
- **R8** A root process MUST re-resolve every allowlisted host every 30 seconds, by DNS and not
  from `/etc/hosts`. It MUST open a host's new addresses in the firewall before it writes them to
  `/etc/hosts`, and MUST keep that file's other lines.
  - **Decisions:** `AUTO D6`
  - **Verified by:** automated test; live check LC3
- **R9** An address MUST be closed only when it has been out of use for an hour, its host's latest
  re-resolve succeeded, and it is not among the host's last known addresses. The set MUST NOT use
  timeouts of its own, so that a stopped process closes nothing.
  - **Decisions:** `AUTO D6`
  - **Verified by:** automated test
- **R10** A failure for one host MUST be logged and MUST NOT stop the others from being refreshed.
  The firewall's rules MUST stay in place while the process is stopped or restarting.
  - **Decisions:** `AUTO D6`
  - **Verified by:** automated test; live check LC3
- **R11** The allowlist MUST keep exact hosts only, and the start-time checks of 0.3.0 AUTO R8 MUST
  still run.
  - **Decisions:** `AUTO D6`
  - **Verified by:** automated test, not marked `xfail`

#### Live checks
- **LC3** In a rebuilt devcontainer 99 with no agent session: requests to `https://slack.com` every
  5 seconds for 30 minutes MUST all connect; after the Operator removes its addresses as root, it
  MUST be reachable within 60 seconds; and `https://example.com` MUST stay blocked throughout,
  including while the process is killed and restarted. The Operator then decides whether agent
  sessions MAY run behind the new firewall.

### T4: Create, list, and show a Task
- **R12** `council-task` MUST be installed in the image, with its module. `council-task` MUST be
  the only way to the database: no other code MAY contain SQL for it.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R13** The compose file MUST mount the volume `council-tasks`, which holds the database, the
  session logs, and Dispatch's lock, and the volume `council-task-clones`. Every devcontainer MUST
  share them, except 99, which MUST get `council-99-tasks` and `council-99-task-clones`.
  - **Decisions:** `AUTO D1`, `AUTO D8`, `AUTO D13`
  - **Verified by:** automated test
- **R14** `council-task create` MUST take `--author`, `--branch`, `--title`, and a body from a file
  or standard input, and MAY take `--reviewers`, `--from <task>`, and `--waits-for <task>...`. It
  MUST create the Task as `DRAFT`, owned by the actor, and print its name. With `--ask-operator
  <text>`, the Task MUST be created with that text as `Q1`, waiting for the Operator, in one change.
  - **Decisions:** `AUTO D1`, `AUTO D9`
  - **Verified by:** automated test
- **R15** A Task MUST be named `<agent-code>-T<serial>` when it is created. The Agent Code is the
  profile's `agent-code` or, without one, the first three letters of the agent's name in capitals.
  When two agents' codes collide, creation MUST be refused with the reason.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R16** Serials MUST count up per agent and MUST NOT repeat, including when Tasks are created at
  the same time. A new database MUST continue from the highest exported serial on any `origin`
  branch the clone has.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R17** `list` and `show` MUST take `--json`. `list` MUST show each open Task's status, what it
  waits for, and whether it is held or claimed.
  - **Decisions:** `AUTO D1`, `AUTO D9`
  - **Verified by:** automated test
- **R18** `make <agent>` MUST set the agent's name in the session's environment, for every agent
  and with `LOCAL=1`. `council-task` MUST record it as the actor. With no name set, the actor MUST
  be the one Operator in `council/slack.yaml`; if that file does not list exactly one, the act MUST
  be refused.
  - **Decisions:** `AUTO D11`
  - **Verified by:** automated test
- **R19** `make remove INDEX=99` MUST also remove `council-99-tasks`. It MUST keep every refusal of
  0.3.0 AUTO R24.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R20** A refused `council-task` command MUST change nothing, exit non-zero, and say why.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test

#### Live checks
- **LC4** After a rebuild, a Task the Operator creates in `make exec INDEX=0` MUST be listed there
  after a restart, in devcontainer 1, and not in devcontainer 99.

### T5: A Task from `DRAFT` to `COMPLETED`
- **R21** Only a Task's author MAY change its status, and only `DRAFT` to `REVIEW`, `REVIEW` to
  `WIP`, and `WIP` to `COMPLETED`. `COMPLETED` MUST be refused while a question or proposal is
  open, and a `COMPLETED` Task MUST NOT change.
  - **Decisions:** `AUTO D9`
  - **Verified by:** automated test
- **R22** A question or proposal MUST be for the Task's owner, or for the Operator with `--of
  operator` or when the owner is also the author. A Task MUST wait for the Operator while any open
  one is for them, then for its owner while any is open, and then for its author. Only the Task's
  author, its owner, or the Operator MAY `ask` or `propose`. `answer` MUST be refused from anyone but
  the one the Task waits for or the Operator.
  - **Decisions:** `AUTO D9`
  - **Verified by:** automated test
- **R23** Every open Task MUST wait for exactly one of its author, its owner, the Operator, or
  named Tasks. When the last named Task is `COMPLETED`, it MUST wait for its author. A wait that
  would form a circle, directly or through other Tasks, MUST be refused. Only the Task's author, its
  owner, or the Operator MAY use `wait`, and it MUST be refused while a question or proposal is open.
  - **Decisions:** `AUTO D9`
  - **Verified by:** automated test
- **R24** `hold` MUST keep a Task from being started, with a reason, and only an Operator act MAY
  release it. `release <id> --family` MUST release every Task of the family that R56's limit held,
  and MUST leave those held for another reason.
  - **Decisions:** `AUTO D9`, `AUTO D11`
  - **Verified by:** automated test
- **R25** `--operator @<handle>` MUST record an act as that Operator's, for a handle in
  `council/slack.yaml`. In a session Dispatch started, every Operator act MUST be refused, with or
  without the flag and with the agent's name unset.
  - **Decisions:** `AUTO D11`
  - **Verified by:** automated test
- **R26** `list` MUST be able to show only the Tasks waiting for the Operator and only those held.
  The module MUST give a Task's family: the Task it came from, directly or not, and every Task
  created from that one.
  - **Decisions:** `AUTO D10`
  - **Verified by:** automated test
- **R27** Each change MUST be recorded with its actor and time, and `show` MUST give that history.
  - **Decisions:** `AUTO D11`
  - **Verified by:** automated test
- **R28** `reviewers` MUST be a record only: it MUST NOT make a Task wait for anyone.
  - **Decisions:** `AUTO D22`
  - **Verified by:** automated test

### T6: Export completed Tasks
- **R29** `council-task export --release <tag>` MUST write each `COMPLETED` Task of that Release to
  `council/artifacts/000_tasks/<author-name>/<release-tag>-<agent-code>-T<serial>.md`, once, with
  its body, questions, answers, and history, and MUST NOT rewrite an exported file.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R30** `export` MUST name the Release's Tasks that are still open, and exit 0. With `--final`,
  it MUST exit non-zero when there are any.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R31** Exported files MUST pass `make check`, whose validation MUST accept a Task's `branch` in
  the UAT form, `agent/uat/<release-tag>/<step>`.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test

### T7: `make <agent> TASK=<id>` in the Task's clone
- **R32** `make <agent> TASK=<id>` MUST start the agent in a devcontainer, in the Task's clone,
  with the prompt to report the Task's status and next steps and wait (1.0.0 AUTO D25). Enoch MUST
  still go through the launcher.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test; live check LC5
- **R33** The clone MUST be on the Task's `branch`, with `COUNCIL_REPO_URL` as `origin`, no
  upstream tracking, and its submodules at their pinned commits. A Task with a kept clone MUST
  continue in it.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test
- **R34** When the session ends, a clone MUST be removed if it has no uncommitted or untracked
  files (files git ignores do not count), no stashes, and no commit on any branch that `origin`
  lacks, including one that only a detached `HEAD` is on. Any other MUST be kept, its Task held, and
  its path shown.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test
- **R35** `LOCAL=1` with `TASK` MUST be refused, naming the command without `LOCAL=1`. `TASK` with
  `STEP` MUST be refused.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test
- **R36** `make <agent> TASK=<id>` MUST be refused for a `COMPLETED` Task, and for an agent that is
  neither its author nor its owner, and, with the reason, when its `branch` is not on `origin`
  (`create` MUST accept such a Task). Starting a held Task this way MUST release it, as an Operator
  act, and say so.
  - **Decisions:** `AUTO D9`, `AUTO D10`
  - **Verified by:** automated test
- **R37** `make remove INDEX=99` MUST also remove `council-99-task-clones`.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test

#### Live checks
- **LC5** The Operator runs `make <agent> TASK=<id>`: the agent MUST report on the Task and wait,
  with its external skills present. Ended with an unpushed commit, the Task MUST be held and its
  clone kept; started again, the session MUST find that commit.

### T8: A session claims its Task
- **R38** A session started on a Task MUST hold a claim on it until it ends, as a file lock on the
  shared volume. A second `make <agent> TASK=<id>` MUST be refused, from any devcontainer that
  shares the database.
  - **Decisions:** `AUTO D20`
  - **Verified by:** automated test
- **R39** A claim whose lock is gone MUST be cleared, and its Task held, by the next `council-task`
  command or Dispatch pass that finds it. No timeout MAY decide this.
  - **Decisions:** `AUTO D20`
  - **Verified by:** automated test
- **R40** When a session fails, or ends with its Task neither `COMPLETED` nor waiting for something
  other than that agent, the Task MUST be held.
  - **Decisions:** `AUTO D9`
  - **Verified by:** automated test

### T9: Tasks from a host session
- **R41** On the host, `scripts/council-task` MUST run the command in running devcontainer `INDEX`
  (default 0), passing its arguments, standard input, exit status, and the session's agent name.
  When it is not running, it MUST stop and name `make start`. It MUST refuse `export`, naming a
  devcontainer session, and `create --body-file`, naming standard input, because both use files the
  devcontainer does not share with the host. In a devcontainer, it MUST run the installed command.
  - **Decisions:** `AUTO D19`
  - **Verified by:** automated test; live check LC6
- **R42** `.claude/enoch-settings.json` and `.claude/jefferson-settings.json` MUST let
  `scripts/council-task`, and no other new command, run outside the sandbox.
  - **Decisions:** `AUTO D19`
  - **Verified by:** automated test; live check LC6
- **R43** Both settings files MUST deny writing to `scripts/council-task`, `Makefile`,
  `GNUmakefile`, `makefile`, `.devcontainer/compose.local.yaml`, `.devcontainer/.env`,
  `.claude/enoch-settings.json`, `.claude/jefferson-settings.json`, `scripts/usage-cache`, and
  `src/council_monorepo/usage_cache.py`, for the edit tools and for sandboxed commands.
  - **Decisions:** `AUTO D24`
  - **Verified by:** automated test; live check LC6
- **R44** The skills a host session uses for git (`commit-and-push`, `completing-a-release`,
  `uat-cleanup`) MUST say to stop and give the Operator the git command when a denied file blocks
  it.
  - **Decisions:** `AUTO D24`
  - **Verified by:** text test

#### Live checks
- **LC6** In `make enoch LOCAL=1` and `make jefferson LOCAL=1`: `scripts/council-task list` MUST
  run with no prompt; writing to each file R43 names MUST fail, with the edit tools and from the
  shell, including creating `GNUmakefile`; and a second command joined to `scripts/council-task`
  (e.g. with `&&`) MUST NOT run outside the sandbox.

### T10: The launcher with no terminal
- **R45** With no terminal on standard input, the launcher MUST start nothing when usage is above
  95%, or when the cache is missing, unreadable, or more than 5 hours old by `written_at`. A cache
  with no readable `written_at`, or no readable usage window, is unreadable. A recent cache whose
  windows have all reset MUST NOT stop it.
  - **Decisions:** `AUTO D2`
  - **Verified by:** automated test
- **R46** It MUST then exit 75, with the reason and when that can next change on standard error:
  the reset time of the window above 95% (the latest, when there is more than one), or an
  interactive session refreshing the cache.
  - **Decisions:** `AUTO D2`
  - **Verified by:** automated test
- **R47** At a terminal, the launcher MUST behave as 0.3.0 AUTO R22 says.
  - **Decisions:** `AUTO D2`
  - **Verified by:** automated test, not marked `xfail`

### T11: Dispatch starts a Task's agent
- **R48** Dispatch MUST be installed in the image and run, as `council`, whenever devcontainer 0 or
  99 does, and in no other. A lock beside the database MUST let only one use it.
  - **Decisions:** `AUTO D12`, `AUTO D13`
  - **Verified by:** automated test
- **R49** While its switch is on, Dispatch MUST start the unheld, unclaimed Task that has waited
  longest for an agent, one session at a time, in the Task's clone, with the agent the Task waits
  for. It MUST look for work every 10 seconds.
  - **Decisions:** `AUTO D8`, `AUTO D20`, `AUTO D22`
  - **Verified by:** automated test
- **R50** Dispatch MUST start every session through the launcher installed in the image. On exit 75
  the Task MUST keep waiting, unheld and uncounted.
  - **Decisions:** `AUTO D2`, `1.0.0 AUTO D10`
  - **Verified by:** automated test
- **R51** A session Dispatch starts MUST be marked as such in its environment, along with the
  agent's name, so that R25 applies. Its prompt MUST tell the agent to do the Task's work,
  following `agent-tasking`.
  - **Decisions:** `AUTO D11`
  - **Verified by:** automated test
- **R52** If the Task's clone or its submodules cannot be prepared, or its `branch` is not on
  `origin`, Dispatch MUST start nothing and hold the Task, with the reason.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test
- **R53** Each session's output MUST go to one log file beside the database, whose path
  `council-task show` gives. The log MUST be written while the session runs, so that a session that
  is ended leaves one (`--output-format stream-json --verbose` in Claude Code 2.1.352).
  - **Decisions:** `AUTO D21`
  - **Verified by:** automated test
- **R54** The switch MUST start off and survive restarts. `make dispatch-on` and `make
  dispatch-off`, with `INDEX` 0 (default) or 99, MUST set it. `council-task` MUST show whether
  Dispatch is on, what it is running, and why it is starting nothing.
  - **Decisions:** `AUTO D12`
  - **Verified by:** automated test

### T12: Dispatch's limits
- **R55** Dispatch MUST end a session after 4 hours and hold its Task.
  `COUNCIL_DISPATCH_MAX_HOURS`, set through `make setup`, MUST change the limit.
  - **Decisions:** `AUTO D18`
  - **Verified by:** automated test
- **R56** Dispatch MUST hold a whole Task family once it has started 8 sessions on it with no
  Operator act, keeping the reason of a Task that is already held, and any Operator act on one of
  its Tasks MUST set the count to 0.
  `COUNCIL_DISPATCH_MAX_SESSIONS`, set through `make setup`, MUST change the limit.
  - **Decisions:** `AUTO D10`
  - **Verified by:** automated test
- **R57** `make dispatch-off` MUST let the running session finish. `make dispatch-off NOW=1` MUST
  end it, with every process it started, killing what has not stopped after 30 seconds, and hold
  its Task.
  - **Decisions:** `AUTO D12`
  - **Verified by:** automated test; live check LC7
- **R58** Dispatch MUST delete session logs older than 14 days.
  - **Decisions:** `AUTO D21`
  - **Verified by:** automated test
- **R59** `uat-setup` MUST have the Operator turn devcontainer 0's Dispatch off before a UAT, and
  record whether it was on. `uat-cleanup` MUST remind them to turn it on again if it was.
  - **Decisions:** `AUTO D13`
  - **Verified by:** text test

#### Live checks
- **LC7** With a session running, the Operator turns Dispatch off both ways and on again. Each MUST
  do what R57 says, and a restarted devcontainer MUST keep the switch as it was. The log of the
  session that `NOW=1` ended MUST NOT be empty.

### T13: The `agent-tasking` skill
- **R60** The `agent-tasking` skill MUST say when to use each `council-task` command, how a Task
  goes from `DRAFT` to `COMPLETED`, that a Task grants no role, and that a session Dispatch started
  does what it can, records its questions, and leaves the Task waiting for the Operator. For a Task
  that is no longer needed, it MUST have the author, in a terminal session, record the Operator's
  decision as a question and its answer, and then move the Task to `COMPLETED`. `REQUIRED.md` MUST
  list the skill.
  - **Decisions:** `AUTO D9`, `AUTO D23`
  - **Verified by:** text test
- **R61** `FRAMEWORK.md` and `METHODOLOGY.md` MUST NOT say that Tasks do not exist yet.
  - **Decisions:** `AUTO D23`
  - **Verified by:** text test

### T14: Agent Tasking first test case
- **R62** The first test case in AUTO "Agent Tasking" MUST run end to end, with Dispatch starting
  Jefferson both times and no commit made for the Task while it is open. `METHODOLOGY.md` MUST then
  name a major Release's minor Releases (X-1).Y.0, and the Task MUST be in the repository once.
  - **Decisions:** `AUTO D1`, `AUTO D9`
  - **Verified by:** text test (of `METHODOLOGY.md`); live check LC8

#### Live checks
- **LC8** The Operator turns Dispatch on in devcontainer 0 and watches the test case run as R62
  says, answering the question when the Task waits for them. The Task asks for the `xfail` marker of
  R62's test to be removed in the same commit as the change to `METHODOLOGY.md`.

### T15: A completion that creates no tag
- **R63** `make complete-release` MUST make the completion commit and MUST NOT create a tag, on any
  branch. A failure or interruption before the commit is finished MUST restore everything, as 0.1.0
  METHOD R12 says. It MUST still refuse when the tag exists.
  - **Decisions:** `AUTO D4`
  - **Verified by:** automated test
- **R64** On a UAT-form branch, the completion MUST say that no tag is made and log the `git tag`
  command.
  - **Decisions:** `AUTO D4`
  - **Verified by:** automated test (0.2.0 AUTO R11's, kept)
- **R65** `completing-a-release` MUST have Enoch create and push the tag only after the `rc` PR is
  approved on the completion commit, and MUST NOT describe the completion making a tag or a local
  tag being deleted. It MUST export with `--final`, in a devcontainer, and stop when that fails.
  - **Decisions:** `AUTO D4`
  - **Verified by:** text test

### T16: One command checks an approval
- **R66** `scripts/check-approval step|completion <pr>` MUST exit 0 and print the approved commit
  only when every condition holds; exit 3 when the approver's latest counted review requests
  changes; and otherwise exit 1 and name each condition that failed. It MUST change nothing on
  GitHub.
  - **Decisions:** `AUTO D15`, `AUTO D17`
  - **Verified by:** automated test; live check LC9
- **R67** The approver's latest review that approves, requests changes, or was dismissed MUST be an
  approval of the PR's current head. Reviews that only comment MUST be ignored, and every page of
  reviews MUST be read.
  - **Decisions:** `AUTO D15`
  - **Verified by:** automated test
- **R68** For a step, the approver MUST be the one `council/ROLES.md` names for the step in the
  PR's head branch, also in the UAT form.
  - **Decisions:** `AUTO D15`
  - **Verified by:** automated test
- **R69** For a completion, the approver MUST be listed in `council/slack.yaml`, CI MUST have
  passed on the head, and the approval MUST come after a comment by the Council GitHub App that
  names the full commit.
  - **Decisions:** `AUTO D15`
  - **Verified by:** automated test
- **R70** `release-approval` MUST use this command in place of its own instructions for reading
  reviews.
  - **Decisions:** `AUTO D15`
  - **Verified by:** text test

#### Live checks
- **LC9** Hamilton runs the command on PRs already approved, one at its head and one with later
  commits. It MUST approve the first and refuse the second.

### T17: The `closing-a-step` skill
- **R71** The `closing-a-step` skill MUST have a step's Author, before the approval, set `WIP`,
  write the working-copy summary, export Tasks, finalize the PR description, create the Task for
  Enoch to act on the approval (except in Validation) with `--ask-operator`, so that it waits for
  the Operator from the start, and commit and push. In Implementation it
  MUST include the check that every feature is built.
  - **Decisions:** `AUTO D3`, `AUTO D17`
  - **Verified by:** text test
- **R72** `commit-and-push` MUST NOT have a "Watching for Approval" section, no skill MUST refer to
  it, and `METHODOLOGY.md` MUST say who closes a step and when.
  - **Decisions:** `AUTO D3`, `AUTO D23`
  - **Verified by:** text test
- **R73** Every rule `T17` and `T19` change MUST say that it applies to 0.4.0's own steps from
  Verification on, and that 0.4.0's Implementation closes under the versions on
  `agent/0.4.0/requirements`.
  - **Decisions:** `AUTO D23`
  - **Verified by:** text test

### T18: The `advancing-tasks` skill
- **R74** The `advancing-tasks` skill MUST have Enoch create a step's Tasks together, waiting on
  each other as D16 says, including one Author Task per ticket and one for the final review in
  Implementation.
  - **Decisions:** `AUTO D16`
  - **Verified by:** text test
- **R75** It MUST have Enoch signal acceptance only under D14's conditions, create Tasks for what
  is missing, and check again after them.
  - **Decisions:** `AUTO D14`, `AUTO D16`
  - **Verified by:** text test
- **R76** It MUST have Enoch work out each open Release's state from branches, PRs, statuses, and
  Tasks, and keep no state file.
  - **Decisions:** `1.0.0 AUTO D18`
  - **Verified by:** text test

### T19: The `approving-a-step` skill
- **R77** The `approving-a-step` skill MUST have Enoch run R66's command first, then create the
  next step's branch from the commit it prints, and that step's Tasks. After Implementation, it
  MUST first create the release-candidate tag on that commit, or log the command in the UAT form.
  - **Decisions:** `AUTO D3`, `AUTO D15`, `AUTO D16`
  - **Verified by:** text test
- **R78** It MUST cover requested changes (documents to `REVIEW`, Tasks created again), a failed
  check (the reason on the Task, which waits for the Operator), a step with no Author, a major
  Release's Plans (`start-release`), and Validation (`completing-a-release`).
  - **Decisions:** `AUTO D16`, `AUTO D17`
  - **Verified by:** text test
- **R79** `start-step` MUST be removed and no Council skill, profile, or `METHODOLOGY.md` rule MUST
  refer to it. `make-release` MUST keep only the Author's part.
  - **Decisions:** `AUTO D3`, `AUTO D23`
  - **Verified by:** text test

#### Live checks
- **LC10** Before creating 0.4.0's Verification branch, Enoch confirms that `council/ROLES.md` has
  every grant the Plans' "Dependencies" name, and stops and tells the Operator if one is missing.

### T20: The `start-release` skill
- **R80** The `start-release` skill MUST have Enoch make the working copy, set both `description`s
  and both statuses, create the `rc` branch on its base with its PR, the `intent` branch, and
  Intent's Tasks, and propose minor Release documents once a major Release's Plans are approved.
  - **Decisions:** `AUTO D23`
  - **Verified by:** text test
- **R81** `uat-setup` MUST use `start-release` for the trivial Release, and Enoch's `PROFILE.md`
  MUST say which skill applies to which request.
  - **Decisions:** `AUTO D23`, `1.0.0 AUTO D24`
  - **Verified by:** text test

## Terms
Terms are as defined in `030_design_choices/0_4_0-AUTO.md` and `050_requirements/0_3_0-AUTO.md`, 
archived at `council/releases/released/0.3.0/050_requirements-0_3_0-AUTO.md` (Devcontainer `<n>`, 
Running).

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session, as recommended: 0.3.0's testing rules apply, and older tests
  move and are rewritten in this step. Written into Context. (Q1, @dylrei :: Rosalind 0.1.0 /
  Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: the Task database and the Task clones are
  each on a volume every devcontainer shares, except 99, which has its own. Written into R13, R19,
  and R37. (Q2, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: `council-task`'s commands, `--json`, and
  refusals that change nothing. Written into `T4`-`T6`, R20, and R54. (Q3, @dylrei :: Rosalind
  0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: who a Task waits for after a question,
  proposal, or answer, and who can answer. Written into R21 and R22. (Q4, @dylrei :: Rosalind 0.1.0
  / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: starting a held Task at a terminal releases
  it, and a `COMPLETED` Task or an agent that is neither author nor owner is refused. Written into
  R36. (Q5, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: a claim is a file lock that ends with the
  session's process. Written into R38 and R39. (Q6, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5
  2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: a cache with nothing usable is unreadable,
  and "not started" is exit 75. Written into R45 and R46. (Q7, @dylrei :: Rosalind 0.1.0 / Claude
  Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: four more files are denied to host sessions,
  beside D24's two. Written into R43. (Q8, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19
  00:22)
- Resolved by the Operator in session, as recommended: reviews that only comment do not cancel an
  approval, and the command is `scripts/check-approval`. Written into R66 and R67. (Q9, @dylrei ::
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: the validation accepts the UAT form, and a
  new database continues from the highest serial on any `origin` branch. Written into R16 and R31.
  (Q10, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: what the firewall's live check has to show.
  Written into LC3. (Q11, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: text tests for skills and Methodology
  changes, and Enoch checks the `council/ROLES.md` grants. Written into Context, `T13`,
  `T17`-`T20`, and LC10. (Q12, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:22)
- Resolved by the Operator in session, as recommended: what makes a Task's clone safe to delete.
  Written into R34. (Q13, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:27)
- Resolved by the Operator in session, as recommended: Dispatch's prompt tells the agent to do the
  work, and `TASK` with `STEP` is refused. Written into R35 and R51. (Q14, @dylrei :: Rosalind
  0.1.0 / Claude Opus 5.5 2026-12-19 00:27)
- Resolved by the Operator in session, as recommended: Dispatch's interval, its two configurable
  limits, and 30 seconds for a session to stop. Written into R49 and R55-R57. (Q15, @dylrei ::
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:27)
- Resolved by the Operator in session, as recommended: a Task whose branch is not on `origin` can
  be created, but no session starts on it. Written into R36 and R52. (Q16, @dylrei :: Rosalind
  0.1.0 / Claude Opus 5.5 2026-12-19 00:27)
- Resolved by the Operator in session, as recommended: `export` exits 0 with Tasks open, and
  non-zero with `--final`. Written into R30 and R65. (Q17, @dylrei :: Rosalind 0.1.0 / Claude Opus
  5.5 2026-12-19 00:27)
- Resolved by the Operator in session, as recommended: `make copy` supports macOS only. Written
  into R6. (Q18, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:27)
- Resolved by the Operator in session, as recommended: `create` takes `--ask-operator <text>`, which
  creates the Task with that text as `Q1`, waiting for the Operator, in one change. The closing
  Author uses it for the approval Task (R71), and R14 gets a test. Writing it into the text is P2.
  (Q19, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: on the host, `scripts/council-task` refuses
  `export`, naming a devcontainer session, and `create --body-file`, naming standard input.
  `completing-a-release` says that Enoch exports in a devcontainer. Writing it into the text is P2.
  (Q20, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: `release <id> --family` releases every Task
  of the family that the family limit held, and leaves those held for another reason. Writing it
  into the text is P2. (Q21, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: a session's log is written while the session
  runs (in Claude Code 2.1.352, `--output-format stream-json`). A test checks the arguments, and LC7
  checks that the log of the session ended by `NOW=1` is not empty. Writing it into the text is P2.
  (Q22, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: only a Task's author, its owner, or the
  Operator may `ask`, `propose`, or `wait`. A Task waits for the Operator while any question is for
  them, then for its owner, then for its author. When owner and author are the same, questions go to
  the Operator. Writing it into the text is P2. (Q23, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5
  2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: no new command closes a Task that is no
  longer needed. `agent-tasking` says that the author, in a terminal session, records the Operator's
  decision on the Task as a question and its answer, and then moves it to `COMPLETED`. Writing it
  into the text is P2. (Q24, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: R43, its test, and LC6 add
  `.claude/enoch-settings.json`, `.claude/jefferson-settings.json`, `scripts/usage-cache`, and
  `src/council_monorepo/usage_cache.py`. Writing it into the text is P2. (Q25, @dylrei :: Hamilton
  0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Resolved by the Operator in session, as recommended: LC8 says that the first test case's Task asks
  for `test_r62`'s `xfail` marker to be removed in the same commit as the change to
  `METHODOLOGY.md`. Writing it into the text is P2. (Q26, @dylrei :: Hamilton 0.1.0 / Claude Opus
  5.5 2026-12-19 00:46)
- Adopted by the Operator in session: R34 also keeps a clone whose `HEAD` is detached on a commit
  that `origin` lacks; R46 gives the latest reset when more than one window is above 95%; and tests
  check R49's 10-second interval and R57's kill after 30 seconds. Writing it into the text is P2.
  (P1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-19 00:46)
- Adopted P2: the answers to Q19-Q26 and P1 are written into "Interfaces", R14, R22-R24, R34, R41,
  R43, R46, R49, R53, R56, R57, R60, R65, R71, LC6, LC7, and LC8, and into their tests. Three details
  follow from them: `wait` is refused while a question or proposal is open (Q23), since the Task
  already waits for whoever answers it; the log's arguments include `--verbose`, which Claude Code
  requires with `stream-json` in a session with no terminal (Q22); and "Interfaces" pins Dispatch's
  `INTERVAL` and `KILL_AFTER`, so that their tests need not wait 10 and 30 seconds (P1). (@dylrei ::
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-19 00:49)

## Future
