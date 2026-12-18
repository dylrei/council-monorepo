---
name: 0_3_0-AUTO
status: COMPLETED
project: AUTO
release: 0.3.0
description: >-
  Implementation for AUTO in Release 0.3.0, the second minor Release of 1.0.0
---
# Implementation for AUTO in 0.3.0

## Context
Implements the Accepted Plans `040_plans/0_3_0-AUTO.md` (`T1`-`T9`) and Requirements 
`050_requirements/0_3_0-AUTO.md` (`R1`-`R29` and live checks `LC1`-`LC8`, the binding authority): 
Validation document names, devcontainer 0 behind a checked firewall with prompt-free sessions, the 
Usage Check on the terminal path, `make remove` for the staging devcontainer, and the UAT 
procedures.

BASE: `04df871` (the Implementation step branch `agent/0.3.0/implementation` started from 
`agent/0.3.0/requirements` at this commit). At BASE, `make check` passed and `make test` gave 166 
passed, 8 skipped, 71 xfailed. The 8 skips are R22's pseudo-terminal tests, which skip in a 
sandboxed agent session (Requirements, Context).

This step's grant (`council/ROLES.md`, "Step-Specific Files") covers 
`council/artifacts/060_implementation/**` and `src/council_monorepo/**`. Every ticket changes files 
outside it; the Operator makes those changes (Q1):
 - `T1`: `council/artifacts/100_validation/.template.md`, and any rule text that names a 
   Validation file `<release-tag-with-underscores>.md` (Plans `T1`, "Boundaries")
 - `T2`: `.devcontainer/` (`Dockerfile`, `compose.template.yaml`, `entrypoint.sh`, 
   `init-firewall.sh`, `allowlist.txt`), `Makefile` (`setup`), `.gitignore`
 - `T3`: `.devcontainer/` (`gitconfig`, compose template, entrypoint), `Makefile` (`start`, 
   `exec`), `scripts/github_app_token.py` (R13)
 - `T4`: `.devcontainer/` (`managed-settings.json`, `Dockerfile`)
 - `T5`: `Makefile`
 - `T6`: `scripts/usage-cache`, `.devcontainer/managed-settings.json`, 
   `.claude/enoch-settings.json`, `Makefile`, `.gitignore`; its Python module is in the grant
 - `T7`: `scripts/launch-agent`, `Makefile`; its Python module is in the grant
 - `T8`: `Makefile`, `.claude/enoch-settings.json`
 - `T9`: `council/repos/council/agent-skills/` (`uat-setup`, `uat-cleanup`, 
   `user-acceptance-testing`) and Enoch's `PROFILE.md`

## Pre-flight
| Consumer | Producer | Produces / consumes | Found |
|---|---|---|---|
| `T3` | `T2` | the image, entrypoint, compose template, and `make setup`'s rendered file | R12's clone runs after R8's firewall check, in the same entrypoint; R10-R11 read the file R9 renders. No conflict. |
| `T4` | `T3` | a session started through `make exec` in devcontainer 0 | LC4 runs in `make exec INDEX=0` (R14). No conflict. |
| `T5` | `T3`, `T4` | "running" (Terms) and the image's managed settings | R17-R18 and R14 use the same "running" test; LC5 needs R15's prompt-free mode. No conflict. |
| `T6` | `T4` | the image's managed settings | R21's statusline is a key in R15's `managed-settings.json`. No conflict. |
| `T7` | `T6` | the cache: `{"rate_limits": {<window>: {"used_percentage", "resets_at"}}, "written_at"}` | R22 reads the `rate_limits` R20 writes as given; R22 accepts `resets_at` as epoch seconds or ISO 8601. No conflict. |
| `T7` | `T5` | `make enoch` with `LOCAL=0` and `LOCAL=1` | R17 says Enoch's session goes through the launcher (R23); R21's test runs `make enoch LOCAL=1` through a fake launcher. No conflict. |
| `T8` | `T3` | compose project `council-<n>` and volume `council-<n>-clone` | R24 uses the names R10-R11 fix. No conflict. |
| `T9` | `T8` | `make remove INDEX=99` | R27 runs the command R24-R25 define. No conflict. |

## Ledger
- T6: Ruling: R20's tests run `scripts/usage-cache`, which is outside this step's grant (Q1) — the module `council_monorepo.usage_cache` is tested directly by new unmarked tests in `test_0_3_0_t6_usage_cache.py` (`test_r20_module_*`), run with `python -m`; the Requirements-step tests are unchanged and stay `xfail` — cost if wrong: once the wrapper exists, the module tests repeat what the wrapper tests show, and Rosalind may want them removed.
- T6: Ruling: R20 says only that the statusline prints one line — it prints the model's display name and each window's `used_percentage`, joined by ` | `, or `council` when the status gives neither — cost if wrong: cosmetic.
- T6: Ruling: when the cache cannot be written (e.g. its folder does not exist), nothing is written, no temporary file is left, and the statusline still prints its line and exits 0 — R20 says "in every case" — cost if wrong: none; the cache is unchanged, as R20 requires when it is not written.
- T7: Ruling: R22's tests run `scripts/launch-agent`, which is outside this step's grant (Q1) — the module `council_monorepo.launch_agent` is tested directly by new unmarked tests in `test_0_3_0_t7_launcher.py` (`test_r22_module_*`); asking at a terminal is shown only through the wrapper's pseudo-terminal tests and LC7 — cost if wrong: as for `T6`'s module tests.
- T7: Ruling: a window whose `resets_at` is missing, unreadable, or ISO 8601 without a time zone counts as not passed — R22 takes windows whose `resets_at` "has not passed", and such a window cannot be shown to have passed, so the launcher asks rather than starts — cost if wrong: an extra prompt above 95% on a malformed cache.
- T7: Ruling: a cache whose `rate_limits` is not an object counts as unreadable, and a window whose `used_percentage` is not a number is skipped — R22 starts without asking on an unreadable cache — cost if wrong: a corrupt cache starts the agent without asking, as R22 allows.
- T7: Ruling: a command line other than `<agent> -- <command...>` exits 2 with a usage line and starts nothing — R22 does not say — cost if wrong: none.
- T6: module done (`src/council_monorepo/usage_cache.py`). Not complete: the wrapper, the statusline settings, `make enoch LOCAL=1`'s cache variable, and `.gitignore` wait on Q1.
- T7: module done (`src/council_monorepo/launch_agent.py`). Not complete: the wrapper and `make enoch` wait on Q1.
- T1-T5, T8, T9: not started; every file they change is outside this step's grant (Q1).
- T1: the Operator changed the Validation template's `name` to `<release-tag-with-underscores>-validation` (Q1); no other rule text names a Validation file in the old form outside Discussion entries. Hamilton removed the `xfail` markers on R1 and R2.
- T1: complete (commits 8e521ee..this commit, tests: make test → exit 0 — 195 passed, 8 skipped, 69 xfailed)
- T2: the Operator applied the `.devcontainer/` files (`Dockerfile`, `entrypoint.sh`, `init-firewall.sh`, `allowlist.txt`, `compose.template.yaml`), the `Makefile` `setup` target, and the `.gitignore` line, drafted by Hamilton (Q1). Hamilton removed the `xfail` markers on R4, R5, and R9.
- T2: Ruling: `make setup` runs a new module, `council_monorepo.devcontainer_setup`, which fills the template with Python's `string.Template`, writing each value as a YAML double-quoted string with `$` doubled, and leaves `${COUNCIL_INDEX}` for `docker compose` — R9 fixes the variables and the output, not how it renders — cost if wrong: none to behaviour; the rendering moves to another tool.
- T2: Ruling: the compose template is written whole in `T2`, so R11's three tests (a `T3` requirement) pass now, and their `xfail` markers are removed in this commit; strict `xfail` would otherwise fail them — cost if wrong: none; R11 is a property of the rendered file, which `T2` delivers.
- T2: Ruling: the entrypoint stops the container when GitHub's published address ranges cannot be fetched, though R7 says it MAY allow them — a start that depends on DNS rotation alone could fail later at random, and a start-time failure is visible — cost if wrong: a container that could have started with resolved addresses alone does not.
- T2: Ruling: beyond R5's hosts, the allowlist has `claude.ai`, `console.anthropic.com`, `platform.claude.com`, `statsig.anthropic.com`, `wss-primary.slack.com`, and `wss-backup.slack.com` — guesses at what Claude Code's login and Slack's socket connection need, which LC3 settles — cost if wrong: a host is missing (the container stops at start, or a login fails) or one is allowed that is not needed.
- T2: Ruling: DNS is allowed only to the resolvers in the container's `/etc/resolv.conf`, only the filter table is reset (Docker's embedded DNS rules in the nat table are kept), IPv6 allows only loopback and replies, and the container runs with `no-new-privileges` and `init` — R7 asks for default-deny outbound and leaves these to the implementation — cost if wrong: LC1 or LC2 fails and the firewall script changes.
- T3: the Operator applied `.devcontainer/gitconfig`, the Dockerfile's helper and git config lines, the entrypoint's clone, the `Makefile` `start` and `exec` targets, and `COUNCIL_GITHUB_APP_TOKEN_CACHE` in `scripts/github_app_token.py`, drafted by Hamilton (Q1). Hamilton removed the remaining `xfail` markers on R10, R12, R13, and R14.
- T3: Ruling: the image keeps its own copy of `scripts/github_app_token.py` (with `pyjwt[crypto]` pinned to the locked 2.15.1) and `/etc/gitconfig` runs that copy, because R12's first clone runs before the repository's own copy exists — cost if wrong: the image's helper lags the repository's until the image is rebuilt.
- T3: Ruling: `make start` runs `docker compose up --detach --build`, so a changed Dockerfile is rebuilt on the next start — R10 does not say when the image is built — cost if wrong: a start takes longer while the build cache is checked.
- T3: not complete until LC3 passes.
- T2: Ruling: `statsig.anthropic.com` is removed from the allowlist — it does not resolve, and `init-firewall.sh` stops the container on any host that does not resolve, which the first `make start INDEX=0` showed — cost if wrong: none; Claude Code's login and use worked without it (LC3).
- LC1: passed (2026-12-17, @dylrei): in `make exec INDEX=0`, `id` gave `uid=1000` (`council`), `sudo` was not found, `iptables -L` and `iptables -F` were refused, `api.github.com` was reachable and `example.com` was not. The entrypoint's log showed the firewall applied (168 allowed networks) and both checks passed.
- LC3: passed (2026-12-17, @dylrei): `/workspace/council-monorepo` was a clone whose `git fetch` succeeded through the App; `scripts/agent-gh pr list` succeeded; the only bind mount from the host was the App's key (`/etc/council/github-app.pem`). The Operator logged in to Claude once; after `docker compose restart`, the clone (with its branch) and the login were kept, and `claude -p` answered with no login prompt. Claude Code's login and use worked with `api.anthropic.com`, `claude.ai`, `console.anthropic.com`, and `platform.claude.com` allowed; which of the last three it needs was not isolated. This settles R5's list.
- T3: Ruling: a fresh clone checks out `main`, whose `scripts/github_app_token.py` predates R13, so `scripts/agent-gh` there tries to write its token cache next to the read-only key and fails (seen in LC3); on a branch with `T3` it uses `COUNCIL_GITHUB_APP_TOKEN_CACHE` — the clone and `git` itself work, through the image's copy of the helper, and agent sessions work on step branches — cost if wrong: until `T3` reaches `main`, `agent-gh` fails in a fresh devcontainer until a step branch is checked out.
- T3: complete (commits f791c92..this commit, tests: make test → exit 0 — 213 passed, 8 skipped, 51 xfailed). LC3 passed.
- T2: Ruling: the firewall no longer allows GitHub's published address ranges; every host, GitHub's included, is allowed only at the addresses it resolves to when the container starts. The Operator applied the change to `init-firewall.sh` and the allowlist's header — the ranges include `api.github.com`'s addresses, so LC2's removal of `api.github.com` could not stop the container, and R7 makes them optional. This supersedes the earlier ruling that a failed fetch of the ranges stops the container — cost if wrong: if GitHub moves a host's addresses while a container runs, that container loses the host until its next start.
- LC2: passed (2026-12-17, @dylrei): with `api.github.com` removed from the allowlist, devcontainer 0 exited (1) with `entrypoint: firewall check failed: api.github.com is not reachable`; with `example.com` added, it exited (1) with `entrypoint: firewall check failed: example.com is reachable`. The allowlist was then restored, and devcontainer 0 started again, passed both checks, and reused its clone.
- T2: complete (commits 8e521ee..this commit, tests: make test → exit 0 — 213 passed, 8 skipped, 51 xfailed). LC1, LC2, and LC3 passed.
- T4: the Operator applied `.devcontainer/managed-settings.json` and the Dockerfile line installing it at `/etc/claude-code/managed-settings.json`, drafted by Hamilton (Q1). Hamilton removed the `xfail` markers on R15 and R16.
- T4: Ruling: besides R15's forms, the deny rules cover `<branch>:main` refspecs, and each push rule takes arguments before the ref (`git push * main`) — R15 lists the forms that MUST be denied, not the rule syntax — cost if wrong: Claude Code's rules match the command as written, so a rearranged command (e.g. `git -C . push`) is not denied; the branch protection on `main` remains the guard.
- LC4: passed (2026-12-17, @dylrei): in `make exec INDEX=0`, a `claude` session ran `ls -la` with no permission prompt, and refused `git push --dry-run origin HEAD:main` and `git push --dry-run --force origin agent/0.3.0/implementation`, each with "rule from enterprise managed settings". An ordinary `git push --dry-run origin agent/0.3.0/implementation` was not denied by those rules.
- T2: Ruling: that ordinary push then failed to connect to `github.com`: GitHub rotates the address behind it, and the firewall allowed only the one resolved at start. The firewall now also allows GitHub's published ranges, tied to the allowlist: `github.com` brings in the `web` and `git` ranges, and `api.github.com` the `api` ranges, each only while that host is listed. The Operator applied the change to `init-firewall.sh` and the allowlist's header. This supersedes the ruling that dropped the ranges; a failed fetch of the ranges stops the container again, as first drafted — R7 allows GitHub's published ranges, and rotation makes them necessary for `github.com` — cost if wrong: the `api` ranges share four broad ranges with `web` and `git`, so removing `api.github.com` from the allowlist blocks it only while it resolves outside them (today, `172.182.252.137`, in `api` alone).
- LC2: first half passed again under the tied ranges (2026-12-17, @dylrei): with `api.github.com` removed, devcontainer 0 exited with `entrypoint: firewall check failed: api.github.com is not reachable` (150 networks allowed). With the allowlist restored, it passed both checks (167 networks) and reused its clone, and a dry-run push from the clone reached GitHub and authenticated through the App (rejected only as a non-fast-forward, the clone being behind).
- T4: complete (commits b21e885..this commit, tests: make test → exit 0 — 217 passed, 8 skipped, 47 xfailed). LC4 passed.
- T5-T7: the Operator applied one patch for the three tickets, drafted by Hamilton (Q1): the `Makefile` agent targets (`LOCAL`, `INDEX`, Enoch through the launcher, Enoch's host cache), `scripts/usage-cache` and `scripts/launch-agent`, the statusline in the image's managed settings and in `.claude/enoch-settings.json`, `COUNCIL_USAGE_CACHE` in the compose template, and `.usage-cache/` in `.gitignore`. Hamilton removed the `xfail` markers on R17-R23.
- T5: Ruling: `T5`, `T6`, and `T7` went in as one patch — R17 has Enoch's devcontainer session go through the launcher (R23), and with the launcher in `make enoch`, Enoch could not start until `scripts/launch-agent` existed — cost if wrong: none to behaviour; three tickets share a commit.
- T6: Ruling: `scripts/usage-cache` and `scripts/launch-agent` run their modules with `uv run --quiet --project <checkout>`, which keeps the caller's working directory — the modules need Python 3.14, which a host's `python3` may not be — cost if wrong: each statusline update pays `uv run`'s start-up time.
- T6: Ruling: the module-level tests stay alongside the wrapper tests, now that the wrappers exist, for the edge cases the wrapper tests do not cover (null and non-object input, an unwritable path, a malformed command line, an expired ISO `Z` time) — cost if wrong: Rosalind may want them merged into the wrapper tests.
- T6: Ruling: `make enoch LOCAL=1` creates `.usage-cache/` before starting, so the statusline can write the cache there on first use — R21 fixes the path, and the statusline writes through a temporary file in the cache's folder — cost if wrong: none; the folder is git-ignored.
- T5: Ruling: plain `make jefferson` and `make enoch` now run in devcontainer 0, as R17 requires; running them on the host, as before, takes `LOCAL=1` — cost if wrong: an Operator used to `make enoch` on the host is told to `make start` first.
- LC5: passed (2026-12-17, @dylrei): with devcontainer 0 running, `make hamilton` started the session in devcontainer 0, which reported `/workspace/council-monorepo` and `council` and ran its shell commands with no permission prompt. With devcontainer 0 stopped, `make hamilton` printed `devcontainer 0 is not running; start it with: make start INDEX=0`, exited non-zero, and started nothing.
- LC6: recorded (2026-12-17, @dylrei): the interactive `make hamilton` session wrote the cache in devcontainer 0 (`written_at` 22:39:17 UTC, five-hour window at 11%, seven-day at 14%). A headless `claude -p` session then answered, and `written_at` did not change: headless sessions do not update the cache. As LC6 says, this becomes an AUTO Proposal: P67 in `council/projects/council-automation.md`.
- LC7: passed (2026-12-17, @dylrei): with a test cache at 96%, `make enoch` (in devcontainer 0) and `COUNCIL_USAGE_CACHE=/tmp/lc7-cache.json make enoch LOCAL=1` (on the host) each reported `Plan usage is at 96%, above 95%.` and asked; `n` printed `enoch was not started.` and exited non-zero, and `y` started Enoch.
- T5: complete (commits 7ccbee4..this commit, tests: make test → exit 0 — 254 passed, 8 skipped, 10 xfailed). LC5 passed.
- T6: complete (commits 7ccbee4..this commit, tests: make test → exit 0 — 254 passed, 8 skipped, 10 xfailed). LC6 recorded; AUTO P67.
- T7: complete (commits 7ccbee4..this commit, tests: make test → exit 0 — 254 passed, 8 skipped, 10 xfailed). LC7 passed.
- T8: the Operator applied the `Makefile` `remove` target and Enoch's allow and `sandbox.excludedCommands` entries for `make remove INDEX=99`, drafted by Hamilton (Q1). Hamilton removed the `xfail` markers on R24 and R25.
- LC8: passed (2026-12-17, @dylrei): the Operator started devcontainer 99 and logged in to Claude there. In a host session (`make enoch LOCAL=1`), Enoch ran `make remove INDEX=99` with no prompt, which removed devcontainer 99, its network, and `council-99-clone`, and kept `council-99-claude`. Asked to run `make remove INDEX=0`, it was refused by the `Makefile` (exit 2), and devcontainer 0 kept running.
- T8: Ruling: in LC8, `make remove INDEX=0` reached the `Makefile` with no permission prompt, so the refusal came from the target, not from Enoch's settings, which allow only `make remove INDEX=99` (R25); the Operator's host session evidently allows `make` commands some other way — LC8 requires only that the command be refused and devcontainer 0 keep running — cost if wrong: none while the target refuses every other index; if the target changed, the host session's own permissions would decide.
- T8: complete (commits c1e0e6d..this commit, tests: make test → exit 0 — 260 passed, 8 skipped, 4 xfailed). LC8 passed.
- T9: the Operator applied the `uat-setup` and `uat-cleanup` skills, the "UAT Isolation" section of `user-acceptance-testing`, and the `uat-setup` and `uat-cleanup` entries in Enoch's `PROFILE.md`, drafted by Hamilton (Q1). Hamilton removed the `xfail` markers on R26-R29.
- T9: Ruling: `uat-cleanup` deletes `agent/uat/<version>/main` and the branches under the trivial Release's reserved tags (999.0.0, 998.Y.0), and stops without deleting anything when any other `agent/uat/...` branch is listed — R27 says "every other `agent/uat/...` branch the UAT created, and no other branch", and the reserved tags are how a branch is known to be the UAT's without state of Enoch's own — cost if wrong: a UAT branch under another tag stops the cleanup until the Operator decides.
- T9: Ruling: `uat-setup` creates `agent/uat/<version>/main` at the commit the Validation's Environment names, with no commits of its own, and commits the trivial Release and Project documents on the trivial Release's UAT-form Release Branch, as a Release's plan and working copy are — `council/ROLES.md` "UAT Branches" forbids pushing directly to the stand-in for `main` — cost if wrong: the documents reach the stand-in only when the trivial Release Branch's PR merges.
- T9: complete (commits baa67f7..this commit, tests: make test → exit 0 — 264 passed, 8 skipped). Whether the procedures work is shown by 0.3.0's Validation (Requirements, R26-R29).
- LC1: passed again after the final review's fix to the entrypoint and firewall script (2026-12-17, @dylrei): the rebuilt devcontainer 0 applied the firewall (168 allowed networks), passed both checks, and reused its clone; as `council` (`uid=1000`), `sudo` was not found, `iptables -L` and `-F` were refused, `api.github.com` was reachable and `example.com` was not.

## Requirements Coverage
| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_validation_template_uses_the_validation_suffix` | yes | — |
| R2 | `test_r2_filled_in_copy_passes_the_frontmatter_validation` | yes | — |
| R3 | `test_r3_validation_documents_are_named_with_the_suffix` | not marked | — |
| R4 | `test_r4_the_dockerfile_pins_its_versions` | yes | — |
| R5 | `test_r5_the_allowlist_names_exact_hosts` | yes | LC3: 2026-12-17, pass, @dylrei |
| R6 | — | — | LC1: 2026-12-17, pass, @dylrei |
| R7 | — | — | LC1: 2026-12-17, pass, @dylrei |
| R8 | — | — | LC2: 2026-12-17, pass, @dylrei |
| R9 | `test_r9_make_setup_renders_the_compose_file`, `test_r9_the_rendered_compose_file_is_ignored_by_git`, `test_r9_make_setup_names_each_missing_variable_and_writes_nothing`, `test_r9_the_repository_url_defaults_to_origin_and_can_be_overridden`, `test_r9_make_setup_refuses_a_repository_url_that_is_not_https` | yes | — |
| R10 | `test_r10_make_start_brings_up_the_devcontainer`, `test_r10_make_start_without_the_compose_file_names_make_setup` | yes | — |
| R11 | `test_r11_the_rendered_compose_file_gives_the_devcontainer_its_credentials`, `test_r11_the_rendered_compose_file_has_the_clone_and_login_volumes`, `test_r11_the_rendered_compose_file_mounts_no_working_copy_and_no_docker_socket` | yes | — |
| R12 | `test_r12_the_image_sets_the_apps_credential_helper` | yes | LC3: 2026-12-17, pass, @dylrei |
| R13 | `test_r13_the_token_cache_moves_to_the_configured_path`, `test_r13_without_the_variable_the_cache_stays_next_to_the_key` | yes / not marked | — |
| R14 | `test_r14_make_exec_opens_a_shell_as_council`, `test_r14_make_exec_does_not_start_a_stopped_devcontainer` | yes | — |
| R15 | `test_r15_the_dockerfile_installs_the_managed_settings`, `test_r15_the_managed_settings_bypass_prompts_and_turn_off_the_sandbox`, `test_r15_the_managed_settings_deny_pushes_to_main_and_force_pushes` | yes | LC4: 2026-12-17, pass, @dylrei |
| R16 | `test_r16_the_merge_deny_stays_in_the_agents_settings` | yes | — |
| R17 | `test_r17_make_agent_starts_the_session_in_the_devcontainer`, `test_r17_the_step_prompt_is_kept` | yes | LC5: 2026-12-17, pass, @dylrei |
| R18 | `test_r18_make_agent_does_not_start_a_stopped_devcontainer` | yes | LC5: 2026-12-17, pass, @dylrei |
| R19 | `test_r19_make_jefferson_local_runs_in_the_current_directory`, `test_r19_local_is_refused_for_other_agents` | not marked / yes | — |
| R20 | `test_r20_the_statusline_writes_the_rate_limits`, `test_r20_without_rate_limits_the_cache_is_unchanged`, `test_r20_without_a_cache_path_the_statusline_still_prints`, `test_r20_the_statusline_is_a_wrapper_around_a_python_module` | yes | — |
| R21 | `test_r21_the_statusline_is_set_in_both_places`, `test_r21_the_devcontainer_cache_sits_in_the_login_volume`, `test_r21_enochs_host_cache_is_ignored_by_git` | yes | LC6: 2026-12-17, recorded (headless sessions do not update the cache), @dylrei |
| R22 | `test_r22_at_or_below_95_the_agent_starts_without_asking`, `test_r22_with_no_readable_cache_the_agent_starts`, `test_r22_above_95_it_asks_at_the_terminal`, `test_r22_above_95_with_no_terminal_it_does_not_start`, `test_r22_the_launcher_is_a_wrapper_around_a_python_module` | yes | LC7: 2026-12-17, pass, @dylrei |
| R23 | `test_r23_make_enoch_uses_the_launcher_in_the_devcontainer`, `test_r23_make_enoch_local_uses_the_launcher_on_the_host`, `test_r23_other_agents_do_not_use_the_launcher` | yes | LC7: 2026-12-17, pass, @dylrei |
| R24 | `test_r24_make_remove_removes_the_staging_devcontainer_and_its_clone`, `test_r24_make_remove_refuses_every_other_index` | yes | LC8: 2026-12-17, pass, @dylrei |
| R25 | `test_r25_enochs_settings_allow_only_the_staging_removal` | yes | LC8: 2026-12-17, pass, @dylrei |
| R26 | `test_r26_uat_setup_creates_the_trivial_release_and_branch` | yes | — |
| R27 | `test_r27_uat_cleanup_deletes_only_uat_branches_and_the_staging_devcontainer` | yes | — |
| R28 | `test_r28_user_acceptance_testing_has_a_uat_isolation_section` | yes | — |
| R29 | `test_r29_enochs_profile_names_the_uat_skills`, `test_r29_the_uat_form_text_is_kept` | yes / not marked | — |

## Final Review
Fresh reviewer (Claude Opus, general-purpose subagent, read-only) on the whole branch, `04df871..5d4d07b`, against the Requirements, Plans, Design Choices, and the ledger's Ruling lines. Verdict "With fixes": 1 Critical, 2 Important, 13 Minor, and 6 behaviours declined to judge. It judged every ruling sound except `T8`'s cost-if-wrong (fixed below). Hamilton checked, with the App's credentials, that `main`'s ruleset `protect-main` is active (PR required, no force push, no deletion) and that the App can never bypass it, as the `T4` ruling assumes. The Operator applied the fixes outside this step's grant (Q1). This review does not replace the Review Role.
- Final: fixed: root's entrypoint and firewall script ran commands by bare name with `council`'s writable `~/.local/bin` first on the image's `PATH`, and the firewall script's `python3` ran with the clone (writable by `council`) as its working directory, so a session could plant code that root runs before the firewall exists (Critical, R6) — both scripts now set a system-only `PATH` and `cd /`, and `python3` runs with `-I` — `test_root_scripts_use_only_root_owned_commands_and_no_writable_directory` RED→GREEN, suite 292/292 (8 skipped).
- Final: fixed: `make remove INDEX=0 STAGING_INDEX=0` removed devcontainer 0's clone, and `COMPOSE=` could change what it ran (Important, R24) — the recipe uses literal commands, and a guard read before anything else requires `INDEX` to be exactly `99` (read unexpanded), and refuses a command-line `SHELL` and any `$` in `LOCAL`, `STEP`, or `GITHUB_BASE_REF`, which make expands while reading the file — `test_make_remove_refuses_variables_that_change_what_it_runs`, `test_make_remove_runs_literal_commands` RED→GREEN, suite 292/292 (8 skipped).
- Final: fixed: the deny rules missed `git push origin HEAD:refs/heads/main` and `git push -uf ...`, and `main`'s ruleset does not guard step branches against force pushes (Important, R15) — three rules added — `test_pushes_to_main_and_force_pushes_are_denied` RED→GREEN, suite 292/292 (8 skipped).
- Final: Ruling: `make` flags (e.g. `-f`, `--eval`) and variables the Makefile does not read while reading itself can still follow `make remove INDEX=99` on a command line; a Makefile cannot refuse them — Enoch's settings allow exactly `make remove INDEX=99`, and the guard covers every variable that can change what `remove` runs — cost if wrong: if Claude Code matches `sandbox.excludedCommands` by prefix, such a command line runs outside the sandbox when the session's permissions let it through.
- Final: Ruling: exfiltration through allowlisted services (gists, Slack, PyPI uploads) (reviewer: declined to judge) — GitHub, Slack, and PyPI are allowed by design (D3, 1.0.0 AUTO D7) — cost if wrong: a session can send data to those services.
- Final: Ruling: allowlisted CDN-fronted hosts rotating their addresses while a container runs (reviewer: declined to judge) — D3 accepts it, and a restart resolves them again; GitHub's rotation, which broke pushes, is covered by its published ranges — cost if wrong: a Slack or PyPI connection fails until the next start.
- Final: Ruling: the App's private key is readable by `council` in the container (reviewer: declined to judge) — 1.0.0 AUTO D14 and D4 mount it read-only into the container so sessions can act as the App — cost if wrong: a session can mint App tokens, within the App's permissions and `main`'s ruleset.
- Final: Ruling: headless sessions do not refresh the usage cache (reviewer: declined to judge) — LC6 recorded it, and it is AUTO P67 — cost if wrong: Dispatch's usage check reads a stale cache until P67 is settled.
- Final: Ruling: whether the UAT procedures work end to end (reviewer: declined to judge) — the Requirements leave it to 0.3.0's Validation (R26-R29) — cost if wrong: a defect in `uat-setup` or `uat-cleanup` shows up during Validation.
- Final: Ruling: `scripts/github_app_token.py` writes the token cache before setting mode `600` (reviewer: declined to judge) — the habit predates this branch, and in a devcontainer `council` is the only user — cost if wrong: on a shared host, a token is briefly readable by others.
- Final: minor (deferred): `init-firewall.sh` leaves IPv6 open, with no warning, when `ip6tables -L` fails while the container still has IPv6.
- Final: minor (deferred): DNS to Docker's resolver forwards any name upstream (a tunnelling route), and allowed addresses are open on every port, not only 443.
- Final: minor (deferred): the `gh` tarball has no checksum check, and Claude Code's `install.sh` is fetched unpinned (the version is pinned, R4).
- Final: minor (deferred): no `.dockerignore`, so every build uploads the whole working copy (including `.agent-auth/` and `.env*`) to the Docker daemon, though nothing secret is copied into the image.
- Final: minor (deferred): the image is built from the host's working copy, uncommitted changes included, under one tag shared by every index.
- Final: minor (deferred): the entrypoint echoes `COUNCIL_REPO_URL` into the logs, and `make setup` accepts an `https` URL with embedded credentials.
- Final: minor (deferred): a non-empty clone volume without `.git` (e.g. after an interrupted clone) fails every start with a generic clone error.
- Final: minor (deferred): Enoch's host cache path, `.usage-cache/usage.json`, is relative; the statusline resolves it against its own working directory, and LC7 used an absolute path.
- Final: minor (deferred): the "not running" check hides `docker compose ps` errors, so a stopped Docker daemon or a missing compose file reads as "not running; make start".
- Final: minor (deferred): `make setup` does not check that the key and Slack env file exist, and leaves its `.tmp` file if a write fails.
- Final: minor (deferred): `uat-cleanup` deletes local `agent/uat/*` branches only in the host checkout, not in devcontainer 0's clone, and its final check does not cover them.
- Final: minor (deferred): R23 names `docker compose exec -it`; the Makefile relies on compose's equivalent defaults.
- Final: minor (deferred): an over-long comment line in `entrypoint.sh`.

### Rulings I made
- T6: Ruling: R20's tests run `scripts/usage-cache`, which is outside this step's grant (Q1) — the module `council_monorepo.usage_cache` is tested directly by new unmarked tests in `test_0_3_0_t6_usage_cache.py` (`test_r20_module_*`), run with `python -m`; the Requirements-step tests are unchanged and stay `xfail` — cost if wrong: once the wrapper exists, the module tests repeat what the wrapper tests show, and Rosalind may want them removed.
- T6: Ruling: R20 says only that the statusline prints one line — it prints the model's display name and each window's `used_percentage`, joined by ` | `, or `council` when the status gives neither — cost if wrong: cosmetic.
- T6: Ruling: when the cache cannot be written (e.g. its folder does not exist), nothing is written, no temporary file is left, and the statusline still prints its line and exits 0 — R20 says "in every case" — cost if wrong: none; the cache is unchanged, as R20 requires when it is not written.
- T7: Ruling: R22's tests run `scripts/launch-agent`, which is outside this step's grant (Q1) — the module `council_monorepo.launch_agent` is tested directly by new unmarked tests in `test_0_3_0_t7_launcher.py` (`test_r22_module_*`); asking at a terminal is shown only through the wrapper's pseudo-terminal tests and LC7 — cost if wrong: as for `T6`'s module tests.
- T7: Ruling: a window whose `resets_at` is missing, unreadable, or ISO 8601 without a time zone counts as not passed — R22 takes windows whose `resets_at` "has not passed", and such a window cannot be shown to have passed, so the launcher asks rather than starts — cost if wrong: an extra prompt above 95% on a malformed cache.
- T7: Ruling: a cache whose `rate_limits` is not an object counts as unreadable, and a window whose `used_percentage` is not a number is skipped — R22 starts without asking on an unreadable cache — cost if wrong: a corrupt cache starts the agent without asking, as R22 allows.
- T7: Ruling: a command line other than `<agent> -- <command...>` exits 2 with a usage line and starts nothing — R22 does not say — cost if wrong: none.
- T2: Ruling: `make setup` runs a new module, `council_monorepo.devcontainer_setup`, which fills the template with Python's `string.Template`, writing each value as a YAML double-quoted string with `$` doubled, and leaves `${COUNCIL_INDEX}` for `docker compose` — R9 fixes the variables and the output, not how it renders — cost if wrong: none to behaviour; the rendering moves to another tool.
- T2: Ruling: the compose template is written whole in `T2`, so R11's three tests (a `T3` requirement) pass now, and their `xfail` markers are removed in this commit; strict `xfail` would otherwise fail them — cost if wrong: none; R11 is a property of the rendered file, which `T2` delivers.
- T2: Ruling: the entrypoint stops the container when GitHub's published address ranges cannot be fetched, though R7 says it MAY allow them — a start that depends on DNS rotation alone could fail later at random, and a start-time failure is visible — cost if wrong: a container that could have started with resolved addresses alone does not.
- T2: Ruling: beyond R5's hosts, the allowlist has `claude.ai`, `console.anthropic.com`, `platform.claude.com`, `statsig.anthropic.com`, `wss-primary.slack.com`, and `wss-backup.slack.com` — guesses at what Claude Code's login and Slack's socket connection need, which LC3 settles — cost if wrong: a host is missing (the container stops at start, or a login fails) or one is allowed that is not needed.
- T2: Ruling: DNS is allowed only to the resolvers in the container's `/etc/resolv.conf`, only the filter table is reset (Docker's embedded DNS rules in the nat table are kept), IPv6 allows only loopback and replies, and the container runs with `no-new-privileges` and `init` — R7 asks for default-deny outbound and leaves these to the implementation — cost if wrong: LC1 or LC2 fails and the firewall script changes.
- T3: Ruling: the image keeps its own copy of `scripts/github_app_token.py` (with `pyjwt[crypto]` pinned to the locked 2.15.1) and `/etc/gitconfig` runs that copy, because R12's first clone runs before the repository's own copy exists — cost if wrong: the image's helper lags the repository's until the image is rebuilt.
- T3: Ruling: `make start` runs `docker compose up --detach --build`, so a changed Dockerfile is rebuilt on the next start — R10 does not say when the image is built — cost if wrong: a start takes longer while the build cache is checked.
- T2: Ruling: `statsig.anthropic.com` is removed from the allowlist — it does not resolve, and `init-firewall.sh` stops the container on any host that does not resolve, which the first `make start INDEX=0` showed — cost if wrong: none; Claude Code's login and use worked without it (LC3).
- T3: Ruling: a fresh clone checks out `main`, whose `scripts/github_app_token.py` predates R13, so `scripts/agent-gh` there tries to write its token cache next to the read-only key and fails (seen in LC3); on a branch with `T3` it uses `COUNCIL_GITHUB_APP_TOKEN_CACHE` — the clone and `git` itself work, through the image's copy of the helper, and agent sessions work on step branches — cost if wrong: until `T3` reaches `main`, `agent-gh` fails in a fresh devcontainer until a step branch is checked out.
- T2: Ruling: the firewall no longer allows GitHub's published address ranges; every host, GitHub's included, is allowed only at the addresses it resolves to when the container starts. The Operator applied the change to `init-firewall.sh` and the allowlist's header — the ranges include `api.github.com`'s addresses, so LC2's removal of `api.github.com` could not stop the container, and R7 makes them optional. This supersedes the earlier ruling that a failed fetch of the ranges stops the container — cost if wrong: if GitHub moves a host's addresses while a container runs, that container loses the host until its next start.
- T4: Ruling: besides R15's forms, the deny rules cover `<branch>:main` refspecs, and each push rule takes arguments before the ref (`git push * main`) — R15 lists the forms that MUST be denied, not the rule syntax — cost if wrong: Claude Code's rules match the command as written, so a rearranged command (e.g. `git -C . push`) is not denied; the branch protection on `main` remains the guard.
- T2: Ruling: that ordinary push then failed to connect to `github.com`: GitHub rotates the address behind it, and the firewall allowed only the one resolved at start. The firewall now also allows GitHub's published ranges, tied to the allowlist: `github.com` brings in the `web` and `git` ranges, and `api.github.com` the `api` ranges, each only while that host is listed. The Operator applied the change to `init-firewall.sh` and the allowlist's header. This supersedes the ruling that dropped the ranges; a failed fetch of the ranges stops the container again, as first drafted — R7 allows GitHub's published ranges, and rotation makes them necessary for `github.com` — cost if wrong: the `api` ranges share four broad ranges with `web` and `git`, so removing `api.github.com` from the allowlist blocks it only while it resolves outside them (today, `172.182.252.137`, in `api` alone).
- T5: Ruling: `T5`, `T6`, and `T7` went in as one patch — R17 has Enoch's devcontainer session go through the launcher (R23), and with the launcher in `make enoch`, Enoch could not start until `scripts/launch-agent` existed — cost if wrong: none to behaviour; three tickets share a commit.
- T6: Ruling: `scripts/usage-cache` and `scripts/launch-agent` run their modules with `uv run --quiet --project <checkout>`, which keeps the caller's working directory — the modules need Python 3.14, which a host's `python3` may not be — cost if wrong: each statusline update pays `uv run`'s start-up time.
- T6: Ruling: the module-level tests stay alongside the wrapper tests, now that the wrappers exist, for the edge cases the wrapper tests do not cover (null and non-object input, an unwritable path, a malformed command line, an expired ISO `Z` time) — cost if wrong: Rosalind may want them merged into the wrapper tests.
- T6: Ruling: `make enoch LOCAL=1` creates `.usage-cache/` before starting, so the statusline can write the cache there on first use — R21 fixes the path, and the statusline writes through a temporary file in the cache's folder — cost if wrong: none; the folder is git-ignored.
- T5: Ruling: plain `make jefferson` and `make enoch` now run in devcontainer 0, as R17 requires; running them on the host, as before, takes `LOCAL=1` — cost if wrong: an Operator used to `make enoch` on the host is told to `make start` first.
- T8: Ruling: in LC8, `make remove INDEX=0` reached the `Makefile` with no permission prompt, so the refusal came from the target, not from Enoch's settings, which allow only `make remove INDEX=99` (R25); the Operator's host session evidently allows `make` commands some other way — LC8 requires only that the command be refused and devcontainer 0 keep running — cost if wrong: none while the target refuses every other index; if the target changed, the host session's own permissions would decide.
- T9: Ruling: `uat-cleanup` deletes `agent/uat/<version>/main` and the branches under the trivial Release's reserved tags (999.0.0, 998.Y.0), and stops without deleting anything when any other `agent/uat/...` branch is listed — R27 says "every other `agent/uat/...` branch the UAT created, and no other branch", and the reserved tags are how a branch is known to be the UAT's without state of Enoch's own — cost if wrong: a UAT branch under another tag stops the cleanup until the Operator decides.
- T9: Ruling: `uat-setup` creates `agent/uat/<version>/main` at the commit the Validation's Environment names, with no commits of its own, and commits the trivial Release and Project documents on the trivial Release's UAT-form Release Branch, as a Release's plan and working copy are — `council/ROLES.md` "UAT Branches" forbids pushing directly to the stand-in for `main` — cost if wrong: the documents reach the stand-in only when the trivial Release Branch's PR merges.
- Final: Ruling: `make` flags (e.g. `-f`, `--eval`) and variables the Makefile does not read while reading itself can still follow `make remove INDEX=99` on a command line; a Makefile cannot refuse them — Enoch's settings allow exactly `make remove INDEX=99`, and the guard covers every variable that can change what `remove` runs — cost if wrong: if Claude Code matches `sandbox.excludedCommands` by prefix, such a command line runs outside the sandbox when the session's permissions let it through.
- Final: Ruling: exfiltration through allowlisted services (gists, Slack, PyPI uploads) (reviewer: declined to judge) — GitHub, Slack, and PyPI are allowed by design (D3, 1.0.0 AUTO D7) — cost if wrong: a session can send data to those services.
- Final: Ruling: allowlisted CDN-fronted hosts rotating their addresses while a container runs (reviewer: declined to judge) — D3 accepts it, and a restart resolves them again; GitHub's rotation, which broke pushes, is covered by its published ranges — cost if wrong: a Slack or PyPI connection fails until the next start.
- Final: Ruling: the App's private key is readable by `council` in the container (reviewer: declined to judge) — 1.0.0 AUTO D14 and D4 mount it read-only into the container so sessions can act as the App — cost if wrong: a session can mint App tokens, within the App's permissions and `main`'s ruleset.
- Final: Ruling: headless sessions do not refresh the usage cache (reviewer: declined to judge) — LC6 recorded it, and it is AUTO P67 — cost if wrong: Dispatch's usage check reads a stale cache until P67 is settled.
- Final: Ruling: whether the UAT procedures work end to end (reviewer: declined to judge) — the Requirements leave it to 0.3.0's Validation (R26-R29) — cost if wrong: a defect in `uat-setup` or `uat-cleanup` shows up during Validation.
- Final: Ruling: `scripts/github_app_token.py` writes the token cache before setting mode `600` (reviewer: declined to judge) — the habit predates this branch, and in a devcontainer `council` is the only user — cost if wrong: on a shared host, a token is briefly readable by others.

### Deferred minors
- Final: minor (deferred): `init-firewall.sh` leaves IPv6 open, with no warning, when `ip6tables -L` fails while the container still has IPv6.
- Final: minor (deferred): DNS to Docker's resolver forwards any name upstream (a tunnelling route), and allowed addresses are open on every port, not only 443.
- Final: minor (deferred): the `gh` tarball has no checksum check, and Claude Code's `install.sh` is fetched unpinned (the version is pinned, R4).
- Final: minor (deferred): no `.dockerignore`, so every build uploads the whole working copy (including `.agent-auth/` and `.env*`) to the Docker daemon, though nothing secret is copied into the image.
- Final: minor (deferred): the image is built from the host's working copy, uncommitted changes included, under one tag shared by every index.
- Final: minor (deferred): the entrypoint echoes `COUNCIL_REPO_URL` into the logs, and `make setup` accepts an `https` URL with embedded credentials.
- Final: minor (deferred): a non-empty clone volume without `.git` (e.g. after an interrupted clone) fails every start with a generic clone error.
- Final: minor (deferred): Enoch's host cache path, `.usage-cache/usage.json`, is relative; the statusline resolves it against its own working directory, and LC7 used an absolute path.
- Final: minor (deferred): the "not running" check hides `docker compose ps` errors, so a stopped Docker daemon or a missing compose file reads as "not running; make start".
- Final: minor (deferred): `make setup` does not check that the key and Slack env file exist, and leaves its `.tmp` file if a write fails.
- Final: minor (deferred): `uat-cleanup` deletes local `agent/uat/*` branches only in the host checkout, not in devcontainer 0's clone, and its final check does not cover them.
- Final: minor (deferred): R23 names `docker compose exec -it`; the Makefile relies on compose's equivalent defaults.
- Final: minor (deferred): an over-long comment line in `entrypoint.sh`.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the Operator makes the changes outside this step's grant,
  and Hamilton walks the Operator through them, one step at a time, in ticket order. Hamilton then
  removes the `xfail` markers, which are in the grant, and ledgers each ticket. (Q1, @dylrei ::
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 13:05)

## Future
