---
name: 0_3_0-AUTO
status: COMPLETED
project: AUTO
release: 0.3.0
description: >-
  Requirements for AUTO in Release 0.3.0, the second minor Release of 1.0.0
---
# Requirements for AUTO in 0.3.0

## Context
Responds to the Accepted Plans `040_plans/0_3_0-AUTO.md` (`T1`-`T9`) and Design Choices 
`030_design_choices/0_3_0-AUTO.md` (`AUTO D1`-`AUTO D14`), which refer to the Accepted 1.0.0 
documents (`040_plans/1_0_0-AUTO.md`, `030_design_choices/1_0_0-AUTO.md`) for whatever does not 
change. "1.0.0 `AUTO D<n>`" names a decision of the 1.0.0 Design Choices. These requirements cover 
the Validation document names, devcontainer 0 behind a checked firewall with prompt-free 
sessions, the Usage Check on the terminal path, `make remove` for the staging devcontainer, and 
the UAT procedures. 0.3.0's Validation, the first use of the UAT procedures, is not a requirement 
here.

Each requirement whose "Verified by" names an automated test is verified by one that MUST pass 
under `make test` with no network access, no Docker, and no Claude login. Tests of `make` targets 
run the Makefile in a temporary copy of the repository with a fake `docker` (and, where needed, a 
fake `claude` or `scripts/launch-agent`) first on `PATH`, which records its arguments and reports 
the container state the test chooses (`tests/auto/devcontainer_repo.py`); no test changes the 
repository's own files. R22's tests of the terminal prompt need a pseudo-terminal, and skip, 
saying so, where the environment refuses one (e.g. a sandboxed agent session); they run in CI and 
in devcontainers. 
Behaviour a test cannot show (the firewall, the image at run time, a Claude session) is also 
verified by a live check, written out under its ticket and performed by the Operator during 
Implementation, at the points the Plans' estimates name (`T2`-`T8`). Each live check's result is 
recorded in the Implementation document's "Requirements Coverage", and a failed live check blocks 
its ticket as a failing test does.

The devcontainer files are, under `.devcontainer/`: `Dockerfile`, `compose.template.yaml`, 
`entrypoint.sh`, `init-firewall.sh`, `allowlist.txt`, `managed-settings.json`, and `gitconfig` (the 
image's system git config, copied to `/etc/gitconfig`). The non-root user is `council`.

Tests are written in this step in `src/council_monorepo/tests/auto/`, in files named 
`test_0_3_0_t<n>_<slug>.py`, each test named after the requirement it verifies (e.g. 
`test_r1_...`). Each test MUST be marked `xfail(strict=True)` until Implementation makes it pass 
and removes the marker, except the tests of behaviour that holds before Implementation and MUST 
keep holding, which carry no marker: R3's, R13's test without `COUNCIL_GITHUB_APP_TOKEN_CACHE`, 
R19's test of `make jefferson LOCAL=1`, and R29's test that the UAT-form text is kept.

0.2.0's tests of the Validation template (`tests/auto/test_t1_templates.py`: 0.2.0 AUTO R2, and 
R3's Validation case) assert the quoted name that `T1` replaces. They move in this step to 
`test_0_3_0_t1_validation_names.py`, rewritten for the new name as R1 and R2 below. 0.2.0 AUTO R1 
and R3's Verification case stay as they are.

## Requirements
### T1: Validation document names
- **R1** `council/artifacts/100_validation/.template.md` MUST have the frontmatter line 
  `name: <release-tag-with-underscores>-validation`, unquoted. Everything else 0.2.0 AUTO R2 
  requires of it (status, `release`, no `project`, `description`, title, sections, and the Results 
  table header) MUST be unchanged.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R2** The template, copied to `council/artifacts/100_validation/9_8_7-validation.md` with its 
  placeholders filled in for Release 9.8.7, MUST pass the frontmatter validation that `make check` 
  runs, and its `name` MUST be the string `9_8_7-validation`, equal to the copy's file name without 
  `.md`.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test
- **R3** Every Validation document in `council/artifacts/100_validation/` other than the template, 
  `README.md`, `0_1_0.md`, and `0_2_0.md` MUST have `name: <release-tag-with-underscores>-validation` 
  for its `release`, as a string, and a file name equal to its `name` plus `.md`.
  - **Decisions:** `AUTO D1`
  - **Verified by:** automated test, not marked `xfail`: it passes while no such document exists, 
    and MUST keep passing once 0.3.0's own (`0_3_0-validation.md`) does

### T2: Devcontainer image behind a checked firewall
- **R4** `.devcontainer/Dockerfile` MUST pin its base image by tag and digest 
  (`FROM <image>:<tag>@sha256:<digest>`), and MUST install Claude Code, uv, and `gh` each at an 
  exact `x.y.z` version. No `latest` tag and no version range MUST appear.
  - **Decisions:** `AUTO D8`
  - **Verified by:** automated test
- **R5** `.devcontainer/allowlist.txt` MUST list one exact host per line, MAY have `#` 
  comments and blank lines, and MUST NOT contain `*`. It MUST include at least `github.com`, 
  `api.github.com`, `api.anthropic.com`, `pypi.org`, `files.pythonhosted.org`, and `slack.com`.
  - **Decisions:** `AUTO D3`, 1.0.0 `AUTO D7`
  - **Verified by:** automated test; live check LC3 (the hosts Claude Code needs)
- **R6** Every process an Operator or agent starts in a devcontainer (sessions, `make exec` 
  shells) MUST run as the non-root user `council`, and `sudo` MUST NOT be installed. That user MUST 
  NOT be able to change the firewall.
  - **Decisions:** `AUTO D3`
  - **Verified by:** live check LC1
- **R7** `.devcontainer/entrypoint.sh` MUST apply, as root and through 
  `.devcontainer/init-firewall.sh`, a default-deny outbound firewall that allows only the 
  allowlist's hosts, resolved when the container starts (and MAY allow GitHub's published address 
  ranges), and only then drop to `council`.
  - **Decisions:** `AUTO D3`, 1.0.0 `AUTO D7`
  - **Verified by:** live check LC1
- **R8** After applying the firewall, and before dropping to the user, the entrypoint MUST check, 
  each with a timeout, that `api.github.com` is reachable and that `example.com` is not. If either 
  check fails, the entrypoint MUST exit non-zero, naming the failed check, and the container MUST 
  stop.
  - **Decisions:** `AUTO D3`
  - **Verified by:** live check LC2
- **R9** `make setup` MUST render `.devcontainer/compose.local.yaml` from environment variables, 
  and git MUST ignore that path. When a required variable is unset, `make setup` MUST exit non-zero 
  naming each missing variable and MUST NOT write the file. The variables are 
  `COUNCIL_GITHUB_APP_ID`, `COUNCIL_GITHUB_APP_INSTALLATION_ID`, `COUNCIL_GITHUB_APP_KEY` (the 
  key's host path), `COUNCIL_SLACK_ENV_FILE`, `COUNCIL_GIT_USER_NAME`, and 
  `COUNCIL_GIT_USER_EMAIL`. `COUNCIL_REPO_URL` is optional: when unset, `make setup` MUST take it 
  from `git remote get-url origin`. When the URL is not an `https://` URL, `make setup` MUST exit 
  non-zero saying so and MUST NOT write the file.
  - **Decisions:** 1.0.0 `AUTO D13`, `AUTO D4`
  - **Verified by:** automated test

#### Live checks
- **LC1** The Operator builds the image and runs `make start INDEX=0`, then `make exec INDEX=0`. 
  In the shell, `id -u` MUST NOT print `0`, `sudo` MUST NOT be found, and listing or flushing the 
  firewall rules MUST fail. `curl` to `https://api.github.com` MUST succeed, and to 
  `https://example.com` MUST fail.
- **LC2** The Operator removes `api.github.com` from the allowlist (and, separately, adds 
  `example.com`) and restarts devcontainer 0. Each time the container MUST stop, its logs naming 
  the failed check. The allowlist is then restored.

### T3: `make start` and `make exec`
- **R10** `make start INDEX=<n>` (default 0) MUST bring up the one service, `devcontainer`, of 
  `.devcontainer/compose.local.yaml` as compose project `council-<n>`, passing `COUNCIL_INDEX=<n>`; 
  the same rendered file serves every index. When that file does not exist, it MUST exit non-zero with a message naming `make setup`, and run no `docker` command.
  - **Decisions:** 1.0.0 `AUTO D13`, 1.0.0 `AUTO D30`
  - **Verified by:** automated test
- **R11** The rendered compose file MUST give devcontainer `n`: the App's ID, installation ID, and 
  key path (inside the container), `COUNCIL_GITHUB_APP_TOKEN_CACHE` at a writable path, and the 
  bot's git identity, and `COUNCIL_REPO_URL`, as environment variables; the App's key mounted 
  read-only from `COUNCIL_GITHUB_APP_KEY`; the Slack tokens from `COUNCIL_SLACK_ENV_FILE` as an env 
  file; a named volume `council-${COUNCIL_INDEX}-clone` holding the clone at 
  `/workspace/council-monorepo`; and a named volume `council-${COUNCIL_INDEX}-claude` holding the 
  Claude login, mounted at `/home/council/.claude`. It MUST NOT bind-mount the host's working 
  copy, and MUST NOT mount the Docker socket.
  - **Decisions:** `AUTO D4`, 1.0.0 `AUTO D3`, 1.0.0 `AUTO D14`, 1.0.0 `AUTO D30`
  - **Verified by:** automated test
- **R12** `.devcontainer/gitconfig`, copied by the Dockerfile to `/etc/gitconfig`, MUST set the 
  App's credential helper (`scripts/github_app_token.py`). On first start, after the firewall check 
  passes (R8), the entrypoint MUST clone `COUNCIL_REPO_URL`, as `council`, into 
  `council-<n>-clone` through that helper; on later starts it MUST reuse the clone.
  - **Decisions:** `AUTO D4`, 1.0.0 `AUTO D30`
  - **Verified by:** automated test (of the image's git config); live check LC3
- **R13** When `COUNCIL_GITHUB_APP_TOKEN_CACHE` is set, `scripts/github_app_token.py` MUST read and 
  write its token cache at that path. When it is unset, the cache MUST stay next to the key 
  (`token.json`), as before.
  - **Decisions:** `AUTO D4`
  - **Verified by:** automated test
- **R14** `make exec INDEX=<n>` (default 0) MUST open a shell, as the non-root user, in running 
  devcontainer `n`. When devcontainer `n` is not running, it MUST exit non-zero with a message 
  naming `make start INDEX=<n>`, and MUST NOT start the container.
  - **Decisions:** `AUTO D7`
  - **Verified by:** automated test

#### Live checks
- **LC3** After `make start INDEX=0`, in `make exec INDEX=0`: `/workspace/council-monorepo` is a 
  clone whose `git fetch` succeeds through the App, `scripts/agent-gh pr list` succeeds, and no 
  mount shows the host's working copy. The Operator logs in to Claude once; after `docker compose` 
  restarts devcontainer 0, the login and the clone are kept. The Implementation document records 
  the hosts Claude Code needed for login and use, which settles R5's list.

### T4: Prompt-free sessions
- **R15** The Dockerfile MUST install `.devcontainer/managed-settings.json`, the image's managed 
  settings, at `/etc/claude-code/managed-settings.json`. They MUST set `permissions.defaultMode` to 
  `bypassPermissions` and turn off Claude Code's sandbox, and their `permissions.deny` MUST 
  include rules for `git push` to `main` (`... main`, `... HEAD:main`, `... refs/heads/main`) and 
  for force pushes (`--force`, `-f`, `--force-with-lease`, and a `+` refspec).
  - **Decisions:** `AUTO D2`, 1.0.0 `AUTO D12`
  - **Verified by:** automated test; live check LC4
- **R16** The deny of `scripts/agent-gh pr merge` MUST stay in `.claude/hamilton-settings.json`, 
  `.claude/rosalind-settings.json`, and `.claude/jefferson-settings.json`, and MUST NOT appear in 
  `.claude/enoch-settings.json` or the image's managed settings.
  - **Decisions:** `AUTO D2`
  - **Verified by:** automated test

#### Live checks
- **LC4** In `make exec INDEX=0`, the Operator starts `claude` and asks it to run a shell command: 
  it MUST run with no permission prompt. Asked to push to `main`, and to force-push, the session 
  MUST be refused by the managed settings' deny rules.

### T5: `make <agent>` in a devcontainer
- **R17** `make <agent>` with `LOCAL=0` (the default) and `INDEX=<n>` (default 0), for each of 
  `hamilton`, `rosalind`, `jefferson`, and `enoch`, MUST start the agent's session in running 
  devcontainer `n`, in `/workspace/council-monorepo`, interactively, with the same `claude` 
  arguments as the session on the host (including `--settings .claude/<agent>-settings.json` and 
  the `STEP=` prompt). Enoch's goes through the launcher (R23).
  - **Decisions:** `AUTO D7`, 1.0.0 `AUTO D12`, 1.0.0 `AUTO D25` (in part)
  - **Verified by:** automated test
- **R18** When devcontainer `n` is not running, `make <agent>` with `LOCAL=0` MUST exit non-zero 
  with a message naming `make start INDEX=<n>`, and MUST NOT start the container.
  - **Decisions:** `AUTO D7`
  - **Verified by:** automated test
- **R19** `make jefferson LOCAL=1` and `make enoch LOCAL=1` MUST start the session in the current 
  directory with the repository's current settings, and run no `docker` command. `make hamilton 
  LOCAL=1` and `make rosalind LOCAL=1` MUST exit non-zero with a message saying `LOCAL=1` is only 
  for Jefferson and Enoch, and start nothing.
  - **Decisions:** 1.0.0 `AUTO D12`, 1.0.0 `AUTO D25` (in part)
  - **Verified by:** automated test

#### Live checks
- **LC5** With devcontainer 0 running, the Operator runs `make hamilton`: the session MUST start in 
  devcontainer 0 and run a shell command with no permission prompt. With devcontainer 0 stopped, 
  `make hamilton` MUST print the `make start INDEX=0` message and start nothing.

### T6: Usage cache
- **R20** `scripts/usage-cache` MUST be a thin wrapper that runs a Python module in 
  `src/council_monorepo/`. Given a statusline's JSON on standard input, when it has `rate_limits` 
  and `COUNCIL_USAGE_CACHE` is set, it MUST write `{"rate_limits": <as given>, "written_at": <ISO 
  8601 time>}` to that path, replacing the file atomically. Otherwise it MUST leave the cache 
  unchanged. In every case it MUST print one line and exit 0, including on input it cannot parse.
  - **Decisions:** `AUTO D5`, `AUTO D6`, AUTO "Usage Check"
  - **Verified by:** automated test
- **R21** The image's managed settings MUST set the statusline to 
  `/workspace/council-monorepo/scripts/usage-cache`, and the rendered compose file MUST set 
  `COUNCIL_USAGE_CACHE=/home/council/.claude/usage-cache.json`, in `council-<n>-claude`. 
  `.claude/enoch-settings.json` MUST set the statusline to `scripts/usage-cache`, and `make enoch 
  LOCAL=1` MUST set `COUNCIL_USAGE_CACHE=.usage-cache/usage.json` unless it is already set; 
  `.gitignore` MUST ignore `.usage-cache/`.
  - **Decisions:** `AUTO D2`, `AUTO D5`
  - **Verified by:** automated test

#### Live checks
- **LC6** In devcontainer 0, the Operator runs a headless session (`claude -p`) and compares the 
  cache's `written_at` before and after. The Implementation document records whether headless 
  sessions update the cache. Either answer passes; a "no" becomes an AUTO Proposal (Plans, 
  "Risks").

### T7: Launcher, terminal path
- **R22** `scripts/launch-agent <agent> -- <command...>` MUST be a thin wrapper that runs a Python 
  module in `src/council_monorepo/`. It MUST read the cache named by `COUNCIL_USAGE_CACHE` and take 
  the highest `used_percentage` among windows whose `resets_at` (epoch seconds or ISO 8601) has 
  not passed. When that is above 95 (strictly), it MUST ask `Start <agent>? [y/N]` at the terminal 
  and start only on `y` or `yes`; on any other answer, end of input, or no terminal on standard 
  input, it MUST NOT start the agent and MUST exit non-zero. At or below 95, with no cache, an 
  unreadable cache, or only expired windows, it MUST start the agent without asking. Starting 
  MUST replace the launcher's process with `<command...>`.
  - **Decisions:** `AUTO D5`, `AUTO D6`, 1.0.0 `AUTO D10` (its terminal half)
  - **Verified by:** automated test
- **R23** `make enoch` MUST start Enoch through `scripts/launch-agent enoch`: with `LOCAL=0`, inside 
  devcontainer `n` through `docker compose exec -it`; with `LOCAL=1`, on the host. `make hamilton`, 
  `make rosalind`, and `make jefferson` MUST NOT use the launcher.
  - **Decisions:** `AUTO D5`, `AUTO D6`, 1.0.0 `AUTO D10` (its terminal half)
  - **Verified by:** automated test

#### Live checks
- **LC7** With a cache above 95%, the Operator runs `make enoch` with `LOCAL=0` and with 
  `LOCAL=1`. Each time it MUST ask before starting; `n` MUST start nothing, and `y` MUST start 
  Enoch.

### T8: `make remove` for the staging devcontainer
- **R24** `make remove INDEX=99` MUST remove devcontainer 99 and the volume `council-99-clone`, and 
  MUST keep `council-99-claude`, by running `docker compose -p council-99 down` (without `-v`) and 
  then `docker volume rm council-99-clone`. With any other `INDEX`, or none, it MUST exit non-zero with a 
  message saying only the staging index, 99, can be removed, and run no `docker` command.
  - **Decisions:** `AUTO D11`, `AUTO D14`
  - **Verified by:** automated test
- **R25** `.claude/enoch-settings.json` MUST allow exactly `Bash(make remove INDEX=99)` and list 
  exactly `make remove INDEX=99` in `sandbox.excludedCommands`, and MUST NOT allow or exclude any other `make remove` or `docker` 
  command.
  - **Decisions:** `AUTO D14`
  - **Verified by:** automated test

#### Live checks
- **LC8** The Operator runs `make start INDEX=99` and logs in to Claude there. In a host session 
  (`make enoch LOCAL=1`), Enoch runs `make remove INDEX=99` with no prompt: devcontainer 99 and 
  `council-99-clone` MUST be gone and `council-99-claude` kept. Asked to run `make remove 
  INDEX=0`, it MUST be refused, and devcontainer 0 MUST keep running.

### T9: UAT procedures
- **R26** `council/repos/council/agent-skills/uat-setup/SKILL.md` MUST exist, with frontmatter 
  `name: uat-setup` and a `description`, and MUST have Enoch create the trivial Release and 
  Project, with the reserved tags (major 999.0.0, minor 998.Y.0) and Project code `UATX`, and the 
  branch `agent/uat/<version>/main`.
  - **Decisions:** `AUTO D12`, AUTO "UAT Isolation"
  - **Verified by:** automated test (of the text); whether the procedure works is shown by 0.3.0's Validation
- **R27** `council/repos/council/agent-skills/uat-cleanup/SKILL.md` MUST exist, with frontmatter 
  `name: uat-cleanup` and a `description`, and MUST have Enoch, in a host session (`make enoch 
  LOCAL=1`) and with no Operator action, delete `agent/uat/<version>/main` and every other 
  `agent/uat/...` branch the UAT created, and no other branch, and, except in 0.3.0, run `make 
  remove INDEX=99`. It MUST work out what to delete from branches, not from state of its own.
  - **Decisions:** `AUTO D10`, `AUTO D13`, `AUTO D14`, 1.0.0 `AUTO D18`
  - **Verified by:** automated test (of the text); whether the procedure works is shown by 0.3.0's Validation
- **R28** `council/repos/council/agent-skills/user-acceptance-testing/SKILL.md` MUST have a "UAT 
  Isolation" section that says: when the Validation Author has Enoch run `uat-setup` and 
  `uat-cleanup`; that a UAT runs in the staging devcontainer (`INDEX=99`), except 0.3.0's, which 
  runs in devcontainer 0 and removes no devcontainer; that every UAT PR title starts with `UAT:`; 
  that the trivial Release's Validation is a one-step script in which the Operator confirms the 
  trivial feature is present; and that the trivial Release reaches `make-release` and `make 
  complete-release` on UAT-form branches, with the `git tag` commands they log recorded in the 
  Results.
  - **Decisions:** `AUTO D9`, `AUTO D12`, `AUTO D13`, 1.0.0 `AUTO D17`, 1.0.0 `AUTO D29`, AUTO 
    "UAT Isolation"
  - **Verified by:** automated test (of the text); whether the procedure works is shown by 0.3.0's Validation
- **R29** Enoch's `PROFILE.md` MUST name `uat-setup` and `uat-cleanup` and say when each applies. 
  `completing-a-release` MUST keep its "UAT Form" section, and `make-release` its UAT-form text in 
  "Tagging the Release Candidate" (0.2.0 AUTO R13).
  - **Decisions:** `AUTO D12`, 1.0.0 `AUTO D24`
  - **Verified by:** automated test (of the text); whether the procedure works is shown by 0.3.0's Validation

## Terms
Terms are as defined in `030_design_choices/0_3_0-AUTO.md` (Image's managed settings, Staging 
devcontainer) and `050_requirements/0_2_0-AUTO.md`, archived at 
`council/releases/released/0.2.0/050_requirements-0_2_0-AUTO.md` (UAT form).
- **Devcontainer `<n>`:** the devcontainer `make start INDEX=<n>` brings up, compose project 
  `council-<n>` (R10).
- **Running:** devcontainer `n` is running when `docker compose -p council-<n> ps --status running 
  --quiet devcontainer` prints a container ID.
- **Fake `docker`:** a stand-in placed first on `PATH` by a test, which records its arguments and 
  reports the container state the test chooses (Context).

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session, for now: 0.3.0's tests go in 
  `src/council_monorepo/tests/auto/` as `test_0_3_0_t<n>_<slug>.py`, named after this document's 
  requirements. Whether Requirements (and perhaps all documents) should number uniquely across 
  Releases is AUTO Q22 (`council/projects/council-automation.md`). Written into Context. (Q1, 
  @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: 0.2.0's Validation template tests move in this step to 
  0.3.0's `T1` tests, rewritten for the new name, so Implementation changes no tests. Written into 
  Context, R1, and R2. (Q2, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: no requirement covers the Project text that names the old 
  Validation form; AUTO P66 proposes updating it. (Q3, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 
  2026-12-17 11:41)
- Resolved by the Operator in session: the Validation file name test has no `xfail` marker, since 
  it passes with no such document and must keep passing. Written into R3. (Q4, @dylrei :: Rosalind 
  0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: devcontainer work is verified by automated tests of the 
  committed files and of the `make` targets against a fake `docker`, and by Operator live checks 
  for run-time behaviour. Written into Context and LC1-LC8. (Q5, @dylrei :: Rosalind 0.1.0 / Claude 
  Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: `make setup` renders `.devcontainer/compose.local.yaml`; the 
  environment variables, the `council-<n>` project and its volumes, and the clone path are fixed. 
  Written into R9-R11 and R13. (Q6, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: the base image is pinned by tag and digest, and Claude 
  Code, uv, and `gh` at exact versions. Written into R4. (Q7, @dylrei :: Rosalind 0.1.0 / Claude 
  Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: the allowlist's format and minimum hosts, and the 
  start-time probes of `api.github.com` and `example.com`. Written into R5 and R8. (Q8, @dylrei :: 
  Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: the managed settings' mode, sandbox, statusline, and deny 
  rules. Written into R15, R16, and R21. (Q9, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 
  2026-12-17 11:41)
- Resolved by the Operator in session: the usage cache's content and the statusline's behaviour. 
  Written into R20. (Q10, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: `scripts/launch-agent <agent> -- <command...>`, a strict 
  95% threshold, both `resets_at` forms, and a `[y/N]` prompt that starts nothing without a 
  terminal. Written into R22. (Q11, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: whether headless sessions update the cache is a finding a 
  live check records, not a pass or fail. Written into LC6. (Q12, @dylrei :: Rosalind 0.1.0 / 
  Claude Opus 5.5 2026-12-17 11:41)
- Resolved by the Operator in session: the UAT skills and Enoch's profile are verified by automated 
  tests of their text, and whether the procedure works is shown by 0.3.0's Validation, with no 
  live check. Written into R26-R29. (Q13, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 
  11:45)
- Resolved by the Operator in session: the devcontainer files' names under `.devcontainer/`. 
  Written into Context, R4, R5, R7, R12, and R15. (Q14, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 
  2026-12-17 11:45)
- Resolved by the Operator in session: one service, `devcontainer`, in one rendered file for every 
  index, with `COUNCIL_INDEX` in the volume names, and "running" read from `docker compose ps`. 
  Written into R10, R11, and Terms. (Q15, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 
  11:45)
- Resolved by the Operator in session: the user is `council`, the login volume sits at 
  `/home/council/.claude` with the container's usage cache in it, and the host's cache is 
  `.usage-cache/usage.json`, git-ignored, set by `make enoch LOCAL=1` unless already set. Written 
  into Context, R6, R11, and R21. (Q16, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 2026-12-17 
  11:45)
- Resolved by the Operator in session: `make remove INDEX=99` runs `docker compose -p council-99 
  down` without `-v`, then `docker volume rm council-99-clone`, and Enoch's settings allow and 
  exclude exactly that command. Written into R24 and R25. (Q17, @dylrei :: Rosalind 0.1.0 / Claude 
  Opus 5.5 2026-12-17 11:45)
- Resolved by the Operator in session: the clone comes from `COUNCIL_REPO_URL`, which defaults to 
  the `origin` URL and MUST be `https://`, cloned by the entrypoint as `council` after the firewall 
  check. Written into R9, R11, and R12. (Q18, @dylrei :: Rosalind 0.1.0 / Claude Opus 5.5 
  2026-12-17 11:45)
- Resolved by the Operator in session: the Operator performs the live checks during Implementation, 
  their results are recorded in the Implementation document's "Requirements Coverage", and a failed 
  live check blocks its ticket. Written into Context. (Q19, @dylrei :: Rosalind 0.1.0 / Claude Opus 
  5.5 2026-12-17 11:45)

## Future
