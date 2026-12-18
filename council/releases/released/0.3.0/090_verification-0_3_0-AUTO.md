---
name: 0_3_0-AUTO
status: COMPLETED
project: AUTO
release: 0.3.0
description: >-
  Verification for AUTO in Release 0.3.0, the second minor Release of 1.0.0
---
# Verification for AUTO in 0.3.0

## Context
Verifies the Accepted Implementation `060_implementation/0_3_0-AUTO.md` (PR #28) against the 
Accepted Design Choices `030_design_choices/0_3_0-AUTO.md` (PR #25), and the Release against its 
Completion Criteria (`010_releases/release-0_3_0.md`).

The Design Choices verified are 0.3.0's D1-D14 and the 1.0.0 Design Choices that 0.3.0's document 
says apply as they are (`030_design_choices/1_0_0-AUTO.md` D2, D7, D12, D13, D14, D17, D18, D24, 
D30) or in part (D10, D25, D29), written below as "1.0.0 D<n>". 0.3.0's document records that the 
other 1.0.0 Design Choices (D3-D6, D8, D9, D11, D15, D16, D19-D23, D26-D28, D31-D33) and 0.2.0 AUTO 
D1-D5 do not come into play in 0.3.0, and that D1 (1.0.0) is replaced by AUTO P57. They are not 
reached and have no rows. 0.2.0 AUTO D6 is changed by 0.3.0 D1 and is assessed in D1's row.

Commit verified: `661740a`, the head of `agent/0.3.0/implementation`, from which 
`agent/0.3.0/verification` starts. It differs from the release candidate `0.3.0-rc.1` (`f8c77d2`) 
only in the Implementation document's status and the Release working copy. Implementation BASE: 
`04df871`. At `661740a`, in Rosalind's session, `make test` gives 272 passed with no skips (R22's 
pseudo-terminal tests ran) and no `xfail` marker under `src/council_monorepo/tests/auto/`, and 
`make check` passes. The Implementation records 292 passed and 8 skipped for the same code; the 
difference in count was not traced, and no test failed. The behaviour a test cannot show (the 
firewall, the image at run time, Claude sessions) rests on the Operator's live checks LC1-LC8, as 
recorded in the Implementation's ledger.

## Conformance
| Design Choice | Reviewer | Conforms | Evidence |
|---|---|---|---|
| D1 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `100_validation/.template.md` has `name: <release-tag-with-underscores>-validation`, unquoted; the Verification template is unchanged; no Validation document was renamed (`git diff 04df871..661740a`); `test_r1_*`, `test_r2_*`, `test_r3_*` (`test_0_3_0_t1_validation_names.py`) and 0.2.0's `test_t1_templates.py` pass. The feature text in `council-automation.md` "Validation Document Names" still describes the old quoted form as "today", which AUTO P66 covers |
| D2 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The Dockerfile copies `.devcontainer/managed-settings.json` to `/etc/claude-code/managed-settings.json`, owned by root; it sets `defaultMode: bypassPermissions`, `sandbox.enabled: false`, the `scripts/usage-cache` statusline, and denies pushes to `main` (incl. `HEAD:main`, `refs/heads/main`) and force pushes (`--force`, `-f`, `-uf`, `+<ref>`); the merge deny stays in `.claude/{hamilton,rosalind,jefferson}-settings.json`, which the Makefile's `session` passes with `--settings`; `test_r15_*`, `test_r16_*`, `test_pushes_to_main_and_force_pushes_are_denied`; LC4 |
| D3 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | No `sudo` in the image; `entrypoint.sh` runs `init-firewall.sh` as root with a system-only `PATH` from `/`, checks `api.github.com` is reachable and `example.com` is not, exits 1 if either fails, and drops to `council` (`setpriv`); `make exec` and every `make <agent>` use `exec -u council`; the allowlist names exact hosts, each resolved at start, plus GitHub's published ranges for listed GitHub hosts (`init-firewall.sh`); `test_root_scripts_use_only_root_owned_commands_and_no_writable_directory`; LC1, LC2. A bare `docker compose exec` without `-u` still gets root (the image's `USER` must be root for the entrypoint), but no `make` target or skill starts one, and agents have no Docker access |
| D4 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `compose.template.yaml` sets `COUNCIL_GITHUB_APP_ID`, `_INSTALLATION_ID`, `_KEY`, and `GIT_AUTHOR_*`/`GIT_COMMITTER_*`; `.devcontainer/gitconfig` (as `/etc/gitconfig`) sets the helper to the image's copy of `scripts/github_app_token.py` (Implementation `T3` ruling); `COUNCIL_GITHUB_APP_TOKEN_CACHE` moves the cache, else it stays next to the key; `test_r11_*`, `test_r12_*`, `test_r13_*`; LC3 |
| D5 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `make enoch` runs `scripts/launch-agent enoch -- ...` with `LOCAL=0` (in devcontainer `INDEX`) and `LOCAL=1` (on the host); the launcher reads `COUNCIL_USAGE_CACHE`; in a devcontainer it is `/home/council/.claude/usage-cache.json`, in the Claude login volume, with the statusline from the managed settings; on the host, `.claude/enoch-settings.json` sets `scripts/usage-cache` and the cache defaults to `.usage-cache/usage.json`, which `.gitignore` lists; `test_r21_*`, `test_r23_*`; LC6, LC7 |
| D6 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `src/council_monorepo/usage_cache.py` and `launch_agent.py`, behind `scripts/usage-cache` and `scripts/launch-agent` (one `exec uv run` line each); with `LOCAL=0`, `make enoch` runs the launcher inside the devcontainer through `docker compose exec -u council -w <clone>`, which allocates a TTY and keeps stdin open by default, in place of the `-it` D6 names (deferred minor); `test_r20_the_statusline_is_a_wrapper_*`, `test_r22_the_launcher_is_a_wrapper_*`; LC7 asked at the Operator's terminal |
| D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `REQUIRE_RUNNING` in the Makefile, used by `exec`, `hamilton`, `rosalind`, and the `LOCAL=0` paths of `jefferson` and `enoch`, prints `devcontainer <n> is not running; start it with: make start INDEX=<n>`, exits 1, and starts nothing; `test_r14_make_exec_does_not_start_*`, `test_r18_*`; LC5 |
| D8 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Dockerfile: base `python:3.14-slim-trixie@sha256:03d49e...`, `CLAUDE_CODE_VERSION=2.1.352`, `UV_VERSION=0.13.17`, `GH_VERSION=2.108.0`, and `pyjwt[crypto]==2.15.1`; `test_r4_*`. Claude Code's `install.sh` itself is fetched unpinned (deferred minor), but the version it installs is pinned |
| D9 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `user-acceptance-testing` "UAT Isolation": a UAT runs in the staging devcontainer (`INDEX=99`), except 0.3.0's, which runs in devcontainer 0 and removes no devcontainer; `uat-setup` "Preconditions" and `uat-cleanup` step 2 say the same; `test_r26_*`, `test_r27_*`, `test_r28_*`. Whether it works is shown by 0.3.0's Validation |
| D10 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `uat-cleanup` deletes the UAT's branches and, except in 0.3.0, runs `make remove INDEX=99`, with no Operator action in its Steps; the Operator only starts the host session (D14); LC8 showed Enoch removing devcontainer 99 with no prompt |
| D11 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `make remove` accepts only `INDEX=99`; `uat-setup`, `uat-cleanup`, and "UAT Isolation" use `INDEX=99` for staging; the Makefile's defaults use `INDEX=0`. Nothing stops an Operator from `make start INDEX=100`; D11's rule on other indexes is upheld by use, not enforced |
| D12 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `agent-skills/uat-setup/SKILL.md` (reserved tags 999.0.0 and 998.Y.0, code `UATX`, `agent/uat/<version>/main`); `agent-skills/uat-cleanup/SKILL.md`; "UAT Isolation" in `user-acceptance-testing` (when the Author has Enoch run each skill, `UAT:` titles, the one-step trivial Validation); Enoch's `PROFILE.md` "Orchestration" names when each applies; `completing-a-release` "UAT Form" and `make-release`'s UAT text unchanged; `test_r26_*`-`test_r29_*` |
| D13 | Rosalind 0.1.0 / Claude Opus 5.5 | no, accepted (Q1) | `uat-cleanup` runs in a host session (D14) and deletes the UAT's branches on `origin` and in the host checkout (`git branch -D`), but not the local `agent/uat/...` branches the UAT created in devcontainer 0's clone, which D9 keeps; its final check does not list them either (`uat-cleanup` "Steps" 1 and 3; Implementation, deferred minor). Accepted by the Operator; the branches left in devcontainer 0's clone are to be noted in 0.3.0's Validation Results |
| D14 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `uat-cleanup` "Preconditions": a host session (`make enoch LOCAL=1`); `make remove` is guarded to `INDEX=99` before anything else is read, runs literal `docker compose ... -p council-99 down` (keeping named volumes) and `docker volume rm council-99-clone`; `.claude/enoch-settings.json` allows exactly `Bash(make remove INDEX=99)` and lists it in `sandbox.excludedCommands`; no Docker socket in the compose template; `test_r24_*`, `test_r25_*`, `test_make_remove_refuses_variables_that_change_what_it_runs`, `test_r11_..._no_docker_socket`; LC8 |
| 1.0.0 D2 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The launcher, usage cache, and `make setup`'s rendering are Python in `src/council_monorepo/`, run through uv; `scripts/usage-cache` and `scripts/launch-agent` are one-line wrappers. `entrypoint.sh` and `init-firewall.sh` are shell run by root in the image before the clone exists; D2's list of AUTO code does not name them |
| 1.0.0 D7 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `init-firewall.sh` sets default-deny outbound (`OUTPUT DROP`, then `REJECT`) at every start, allowing loopback, DNS to the container's resolvers, replies, and `council-allowed`; `.devcontainer/allowlist.txt` lists GitHub, Anthropic, PyPI, and Slack hosts and is committed; LC1, LC2 |
| 1.0.0 D10 (in part) | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Only the `enoch` target calls `scripts/launch-agent`; `test_r23_other_agents_do_not_use_the_launcher` |
| 1.0.0 D12 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | As D2. `LOCAL=1` sessions keep the repository's settings files; Enoch's gains only the statusline (D5) and the `make remove` allow (D14) |
| 1.0.0 D13 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The Dockerfile, compose template, firewall script, allowlist, and managed settings are committed under `.devcontainer/`; `make setup` (`council_monorepo.devcontainer_setup`) renders `.devcontainer/compose.local.yaml`, which `.gitignore` lists; `test_r9_*` |
| 1.0.0 D14 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | The App key is bind-mounted read-only from `COUNCIL_GITHUB_APP_KEY`; Slack tokens come from `env_file: ${COUNCIL_SLACK_ENV_FILE}`; the Claude login is the named volume `council-<n>-claude`; nothing secret is copied into the image; `test_r11_*`; LC3 |
| 1.0.0 D17 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | Unchanged by 0.3.0: `complete_release.py` decides tagging from `on_uat_branch()` and prints `would run: git tag ...`; `make-release` "Tagging the Release Candidate" logs on `agent/uat/` branches. Its check under UAT is 0.3.0's Validation (Completion Criteria) |
| 1.0.0 D18 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `uat-cleanup` "Working Out What to Delete" derives the branches from `git ls-remote` and `git branch --list`, not from state of Enoch's own; `test_r27_*` |
| 1.0.0 D24 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `uat-setup` and `uat-cleanup` are skills under `council/repos/council/agent-skills/`, and Enoch's `PROFILE.md` says when each applies; `test_r29_enochs_profile_names_the_uat_skills` |
| 1.0.0 D25 (in part) | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `hamilton` and `rosalind` refuse `LOCAL=1` with a message and exit 1; `test_r19_local_is_refused_for_other_agents` |
| 1.0.0 D29 (in part) | Rosalind 0.1.0 / Claude Opus 5.5 | yes | As D9: a UAT runs apart from devcontainer 0, except 0.3.0's |
| 1.0.0 D30 | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `entrypoint.sh` clones `COUNCIL_REPO_URL` into the `council-<n>-clone` volume on first start, as `council`, through the App's helper, and reuses it later; the compose template mounts no working copy (only the key); `test_r11_..._mounts_no_working_copy_*`; LC3 |

## Completion Criteria
| Criterion | Reviewer | Met | Evidence |
|---|---|---|---|
| An agent session runs in devcontainer 0 without permission prompts, behind the allowlist, with its own clone and credentials | Rosalind 0.1.0 / Claude Opus 5.5 | yes | LC1 (non-root, no `sudo`, firewall unchangeable, allowlist enforced; passed again after the final review's fix), LC2 (start-time check stops the container), LC3 (own clone, App credentials, own Claude login), LC4 (no prompt; pushes to `main` and force pushes denied), LC5 (`make hamilton` in devcontainer 0), all passed 2026-12-17 (@dylrei) |
| `make enoch` asks before starting above 95% of plan usage | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `launch_agent.py` (`THRESHOLD = 95`, asks above it, does not start without a terminal); `test_r22_*`, `test_r23_*`; LC7 passed with `LOCAL=0` and `LOCAL=1`. Headless sessions do not refresh the cache (LC6, AUTO P67), which matters to Dispatch, not to `make enoch` |
| The UAT procedures are written | Rosalind 0.1.0 / Claude Opus 5.5 | yes | `uat-setup`, `uat-cleanup`, and "UAT Isolation" in `user-acceptance-testing`; Enoch's `PROFILE.md`; `test_r26_*`-`test_r29_*`. See Q1 on what `uat-cleanup` leaves in devcontainer 0 |
| 0.3.0's Validation document is `0_3_0-validation.md`, with `name: 0_3_0-validation` unquoted, and `make check` passes | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | The document is created in the Validation step. The template gives `name: <release-tag-with-underscores>-validation`, unquoted; `test_r2_*` passes on a filled-in copy, and `test_r3_*` checks every Validation document's name once it exists; `make check` passes at `661740a` |
| `T3`'s tag logging is checked by the UAT procedures | Rosalind 0.1.0 / Claude Opus 5.5 | not yet testable | "UAT Isolation" has the trivial Release reach `make-release` and `make complete-release` on UAT-form branches and the Results record each logged `git tag` command; the check itself is 0.3.0's Validation |

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session, choosing (a): the D13 nonconformance is accepted. 
  `uat-cleanup` deletes the UAT's branches on `origin` and in the host checkout, and the local 
  `agent/uat/...` branches left in devcontainer 0's clone are harmless once their `origin` branches 
  are gone, since no later UAT runs in devcontainer 0. They are to be noted in 0.3.0's Validation 
  Results. D13's row now reads "no, accepted (Q1)". (Q1, @dylrei :: Rosalind 0.1.0 / Claude Opus 
  5.5 2026-12-17 23:47)

## Future
