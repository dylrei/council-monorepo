---
name: 0_4_0-AUTO
status: REVIEW
project: AUTO
release: 0.4.0
description: >-
  Implementation for AUTO in Release 0.4.0, the third minor Release of 1.0.0
---
# Implementation for AUTO in 0.4.0

## Context
Implements the Accepted Plans `040_plans/0_4_0-AUTO.md` (`T1`-`T20`) and Requirements 
`050_requirements/0_4_0-AUTO.md` (`R1`-`R81` and live checks `LC1`-`LC10`, the binding authority). 
A bare `T<n>`, `D<n>`, `R<n>`, or `LC<n>` is 0.4.0's.

BASE: `7f1846c` (the Implementation step branch `agent/0.4.0/implementation` started from 
`agent/0.4.0/requirements` at this commit). At BASE, `make check` passed and `make test` gave 292 
passed, 196 xfailed.

This step's grant covers `council/artifacts/060_implementation/**` and `src/council_monorepo/**`. 
The Plans' "Dependencies" say who changes the rest:
 - The Operator applies what Hamilton drafts: `Makefile`, `.devcontainer/`, `scripts/`, and 
   `.claude/` (`T1`-`T4`, `T7`, `T9`, `T11`, `T12`, and `scripts/check-approval` in `T16`), and the 
   line in `REQUIRED.md` (`T13`).
 - Jefferson writes the skills, profiles, `METHODOLOGY.md`, and `FRAMEWORK.md` (`T9`, `T12`, `T13`, 
   `T15`-`T20`).

## Pre-flight
| Consumer | Producer | Produces / consumes | Found |
|---|---|---|---|
| `T3` | `T1` | the entrypoint and the image | `T1`'s submodules come after the clone, and `T3`'s refresh before it. No conflict. |
| `T5`, `T6` | `T4` | the database and the command | one store module holds all of it (D1). No conflict. |
| `T7`, `T8` | `T5` | who a Task waits for, and holds | `T8` judges a session by what `T5` says the Task waits for. R34 and R21 disagree on a `COMPLETED` Task with unsaved work: Q2. |
| `T9` | `T4` | the installed command | the host script looks for `--body-file` as written, so `council-task` accepts no abbreviated options. |
| `T11` | `T3` | `keep-running.sh` | in `T3`'s first commit, as R7 says. No conflict. |
| `T11` | `T8`, `T10` | claims, clones, and the launcher's exit 75 | Dispatch uses the same claim and clone code as a terminal session. No conflict. |
| `T12` | `T11` | the running session | `off --now` and the time limit end it the same way. No conflict. |
| `T14` | `T12`, `T13` | Dispatch with its limits, and the skill | no conflict; needs both live. |
| `T16` | — | `council/ROLES.md`, `council/slack.yaml` | no PR so far is approved at its head, which LC9 needs: Q1. |
| `T17`-`T20` | `T13`, `T16` | the skill and the approval check | text only. No conflict. |

## Ledger
- T3: Ruling: addresses a host had before the process started are recorded in `/run/council/opened-addresses`, by `init-firewall.sh` and by the process, and count as out of use from its start until a host uses them — R9 closes unused addresses, and a restarted process would otherwise never know about them — cost if wrong: an address stays open until the container restarts.
- T3: Ruling: GitHub's published ranges stay open as 0.3.0 AUTO set them, and only addresses opened for a host are ever closed — R9 is about a host's addresses — cost if wrong: none; the ranges were open before.
- T4: Ruling: `council_task_store` is the only module with SQL, and `council_task`, `task_session`, and `dispatch` use it — R12 — cost if wrong: none.
- T4: Ruling: the image installs the top-level modules of `src/council_monorepo` into its Python and runs them with `python3 -I`, so that neither the clone nor `PYTHONPATH` can replace them — D1, R50 — cost if wrong: a change to any of them needs an image rebuild, which D1 accepts.
- T4: Ruling: `create` refuses `--ask-operator` together with `--waits-for`, since a Task waits for one thing (R23) and R22 makes an answered Task wait for its author — cost if wrong: such a Task takes two commands.
- T5: Ruling: a question asked on a Task that waits for other Tasks ends that wait: once it is answered, the Task waits for its author, as R22 says — cost if wrong: the author has to use `wait` again.
- T5: Ruling: any agent MAY `hold` a Task, and a Task already held is not held again — R24 limits only `release` — cost if wrong: an agent with no part in a Task can stop it until the Operator releases it.
- T6: Ruling: `export` goes by whether the file exists in the clone it runs in — R29 says "once", and step branches are stacked, so each holds the earlier steps' exports — cost if wrong: a Task exported only on a branch that is not in the stack is written twice.
- T7: Ruling: from a terminal, Enoch's usage check comes before the claim and the clone, through the launcher's own function — R32 — cost if wrong: none; a refusal leaves the Task as it was.
- T7: Ruling: a terminal session that cannot be prepared changes nothing, and a held Task is released only when its session starts — R36 and R52 hold a Task only for Dispatch — cost if wrong: none; the Operator is there and sees the reason.
- T7: Ruling: a clone whose work cannot be compared with `origin` (e.g. no network) is kept and its Task held — R34 removes a clone only when nothing would be lost — cost if wrong: the Operator releases a Task that lost nothing.
- T8: Ruling: the session's processes share the claim's lock, so it lasts while any of them runs, even if the process that took it was killed; a normal end releases it explicitly — R38 — cost if wrong: a process left by a crashed session keeps its Task claimed until it ends.
- T8: Ruling: starting a terminal session is always recorded as an Operator act, so it restarts the family's count even when the Task was not held — D10 names "continuing it at a terminal" — cost if wrong: none.
- T10: Ruling: a window above 95% with no readable reset time gives "until an interactive session refreshes it" — R46 — cost if wrong: none.
- T11: Ruling: Dispatch asks the launcher's check before it makes a clone, and then starts the session through the launcher as R50 says — otherwise it would clone the repository every 10 seconds while nothing can start — cost if wrong: none.
- T11: Ruling: every process of a session carries a marker in its environment, and Dispatch ends all of them, also after a session that ended by itself — Claude Code runs commands in process groups of their own, which ending one group would miss (R57) — cost if wrong: a process a session meant to leave running is ended.
- T11: Ruling: when Dispatch is restarted after a crash, it first ends what is left of its last session, whose Task is then held (R39) — otherwise two sessions could run at once — cost if wrong: that session's unsaved work stays in its clone.
- T12: Ruling: a family at its limit is held when Dispatch would next start one of its Tasks, not as soon as the last session ends — an Operator act in between sets the count to 0 (R56), and nothing then needs releasing — cost if wrong: `list` shows the hold up to 10 seconds later.
- T15: Ruling: an interruption after the completion commit keeps the commit — R63 restores only "before the commit is finished" — cost if wrong: none.
- T16: Ruling: a completion's approver is one listed under `approvers` in `council/slack.yaml`; skipped and neutral CI runs count as passed if at least one run succeeded; and an edited comment counts from its last edit — R69 says only "listed", "passed", and "after a comment" — cost if wrong: an approval is refused, or a skipped job goes unnoticed.
- The Operator applied Hamilton's ten patches on 2026-12-19, unchanged. Each is one commit, and `make check` and `make test` passed on each: at the last, 452 passed, 27 xfailed, all of which read documents Jefferson writes. Where submodules are initialized, `make test` also collects 28 tests of Superpowers' own (480 passed).
- T10: complete (commit 29767fe; no live check).
- T1: complete (commit 2bf4a8d; LC1 passed, run by @dylrei on 2026-12-19).
- T2: complete (commits 9e51ef5 and 04739f6; LC2 passed, run by @dylrei on 2026-12-19, and its `make copy` part again on 2026-12-21, with a whole response and a code block). Reopened by the Operator on 2026-12-21, because `/copy` saves a code block in `/tmp/claude-<uid>/copy.<type>`, not in `response.md`, so `make copy` copied older text (R6); 04739f6 fixes it.
- T2: Ruling: `make copy` copies the newest of `copy.*` and `response.md` by modification time — R6 says what `/copy` "last saved" — cost if wrong: another file that Claude Code names `copy.*` in that folder would be copied.
- T3: complete (commits 3207e32 (`keep-running.sh`), 6bb913e (the firewall change, which can be reverted alone), and 463dfb7; LC3 passed, run by @dylrei on 2026-12-22, so agent sessions MAY run behind the new firewall). Fixed before LC3, in a commit of its own that the Operator applied: the process opened only addresses new since its last pass, so one removed from the set stayed closed while DNS kept returning it. It now opens every current address on every pass.
- T4: complete (commits 29767fe, bce8353; LC4 passed, run by @dylrei on 2026-12-22).
- T5, T6: complete (commit 29767fe; no live check).
- T7: complete (commits 29767fe, 7ea2c38; LC5 passed, run by @dylrei on 2026-12-22).
- T8: complete (commit 29767fe; no live check).
- T9: complete (commits 8ef6699 and 17645cc, Jefferson's; LC6 passed, run by @dylrei on 2026-12-22). Hamilton reviewed 17645cc against R44 and D24 on 2026-12-22: `commit-and-push`'s new "A Denied File in a Host Session" has a host session stop and give the Operator the single-line git command a denied file blocks, and never work around the block; `completing-a-release` and `uat-cleanup` apply it to the current checkout and to switching off a UAT branch. R44's test passes.
- T11: complete (commits 29767fe, f4055ed; no live check).
- T12: complete (commits 29767fe, b820661, and 4244dfc, Jefferson's; LC7 passed, run by @dylrei on 2026-12-22). Hamilton reviewed 4244dfc against R59 and D13 on 2026-12-22: `uat-setup` step 1 has the Operator turn devcontainer 0's Dispatch off before any UAT branch, with whether it was on recorded in the Validation document's Environment, and `uat-cleanup` step 5 reminds the Operator to turn it on only if it was. R59's test passes.
- T15: complete (commits 29767fe, 792c409, dfe2b59, which matches AUTO to it, and 02df37a; no live check). Hamilton reviewed Jefferson's commits against R65 and D4 on 2026-12-21: they satisfy both. 02df37a has step 5 of `completing-a-release` clear a failed export's leftover Task files before every export, with the Operator's grant in `council/ROLES.md`. R65's test now looks for "devcontainer" anywhere in step 5, and still fails without it or without `--final`.
- T16: commits 29767fe, 81c192d, a64602c. Hamilton reviewed a64602c, Jefferson's, against R70 and D15 on 2026-12-21: it satisfies both. Not complete: waits on LC9 (Q1).
- T13, T14, T17-T20: not started. Jefferson writes T13 and T17-T20, and T14 now needs only T13.
- Order of the live checks: LC1 and LC2 run agent sessions, so they come before the firewall change (Plans, `T3`), in a devcontainer built at 9e51ef5. LC2's rerun does too, and needs no rebuild: only the host's `Makefile` changes. LC3 follows on the branch's head, in devcontainer 99 with no agent session. LC4-LC7 follow once the Operator decides LC3 passed, and LC8 is `T14`'s.
- LC9: second half seen on 2026-12-19 with the module: PRs #44-#47, and every earlier step PR, are refused, each naming the older commit that was approved. No PR was available for the first half (Q1).
- Outside the tickets, at the Operator's request on 2026-12-22: the frontmatter check (`tests/scripts/frontmatter.py`) lists Markdown files with `git ls-files --cached --others --exclude-standard`, so files git ignores (e.g. `.uv-cache/`) are not checked. Ruling: a root outside any git work tree is still searched in full, as before, since the template tests validate plain directories — cost if wrong: none; the repository is always a work tree. In this checkout the same 102 files are checked as before.

## Requirements Coverage
Tests of behaviour chosen in this step are in `test_0_4_0_implementation.py`. They were written 
after the code; for six of them, the code they cover was removed to see them fail.

| Requirement | Tests | xfail removed | Live check |
|---|---|---|---|
| R1 | `test_r1_the_entrypoint_initializes_submodules_without_stopping_on_failure` | yes | LC1 |
| R2 | `test_r2_the_image_includes_vim` | yes | LC1 |
| R3 | `test_r3_a_missing_docker_is_explained` | yes | — |
| R4 | `test_r4_an_error_from_compose_ps_is_shown` | yes | — |
| R5 | `test_r5_a_test_cache_reaches_the_devcontainer_for_one_command` | yes | LC2 |
| R6 | `test_r6_make_copy_puts_the_text_on_the_clipboard`, `test_r6_make_copy_reads_what_copy_saved_last`, `test_r6_make_copy_fails_when_copy_saved_nothing`, `test_r6_make_copy_with_nothing_saved_leaves_the_clipboard_alone`, `test_r6_make_copy_supports_macos_only` | yes | LC2 |
| R7 | `test_r7_a_process_that_stops_is_started_again` | yes | — |
| R8 | `test_r8_the_entrypoint_keeps_the_refresh_running_after_its_checks`, `test_r8_root_runs_the_images_copy_of_each_script`, `test_r8_new_addresses_are_opened_before_they_are_written`, `test_r8_the_hosts_file_is_written_in_place` | yes | LC3 |
| R9 | `test_r9_an_unused_address_is_closed_after_an_hour`, `test_r9_nothing_is_closed_while_a_host_does_not_resolve`, `test_r9_an_address_another_host_still_uses_stays_open`, `test_r9_the_set_has_no_timeouts_of_its_own` | yes | — |
| R10 | `test_r10_one_hosts_failure_is_logged_and_the_others_are_refreshed`, `test_r10_the_refresh_never_resets_the_firewalls_rules` | yes | LC3 |
| R11 | `test_r11_the_start_time_checks_are_kept` | not marked | — |
| R12 | `test_r12_the_image_installs_council_task_and_only_it_uses_the_database` | yes | — |
| R13 | `test_r13_devcontainers_share_the_tasks_except_the_staging_one` | yes | — |
| R14 | `test_r14_create_makes_a_draft_task_owned_by_the_actor`, `test_r14_create_reads_the_body_from_a_file`, `test_r14_create_can_ask_the_operator_in_the_same_change` | yes | — |
| R15 | `test_r15_the_agent_code_comes_from_the_profile`, `test_r15_colliding_agent_codes_are_refused` | yes | — |
| R16 | `test_r16_serials_do_not_repeat_when_created_at_the_same_time`, `test_r16_a_new_database_continues_the_exported_serials` | yes | — |
| R17 | `test_r17_list_shows_what_each_open_task_waits_for` | yes | — |
| R18 | `test_r18_make_agent_names_the_agent_in_the_devcontainer`, `test_r18_make_agent_names_the_agent_on_the_host`, `test_r18_with_no_agent_the_actor_is_the_one_operator` | yes | — |
| R19 | `test_r19_make_remove_removes_the_staging_devcontainers_tasks` | yes | — |
| R20 | `test_r20_refused_commands_change_nothing` | yes | — |
| R21 | `test_r21_only_the_author_moves_a_task_one_status_at_a_time`, `test_r21_an_open_question_or_proposal_blocks_completion` | yes | — |
| R22 | `test_r22_a_question_waits_for_the_owner_then_the_author`, `test_r22_a_question_can_wait_for_the_operator`, `test_r22_a_task_waits_for_the_operator_first`, `test_r22_an_owner_who_is_the_author_asks_the_operator`, `test_r22_r23_other_agents_cannot_change_what_a_task_waits_for` | yes | — |
| R23 | `test_r22_r23_other_agents_cannot_change_what_a_task_waits_for`, `test_r23_wait_is_refused_while_a_question_is_open`, `test_r23_a_task_waits_for_every_named_task`, `test_r23_a_circle_of_waiting_tasks_is_refused` | yes | — |
| R24 | `test_r24_r56_release_family_releases_what_the_limit_held`, `test_r24_only_an_operator_releases_a_held_task` | yes | — |
| R25 | `test_r25_an_agent_at_a_terminal_records_the_operators_words`, `test_r25_a_dispatch_session_cannot_act_as_the_operator` | yes | — |
| R26 | `test_r26_list_filters_and_families` | yes | — |
| R27 | `test_r27_every_change_is_in_the_history` | yes | — |
| R28 | `test_r28_reviewers_are_never_waited_for` | yes | — |
| R29 | `test_r29_completed_tasks_are_exported_once` | yes | — |
| R30 | `test_r30_open_tasks_are_named_and_final_refuses_them` | yes | — |
| R31 | `test_r31_exported_files_pass_the_frontmatter_validation` | yes | — |
| R32 | `test_r32_make_agent_starts_a_session_on_the_task`, `test_r32_the_session_reports_on_the_task_and_waits`, `test_r32_enoch_still_goes_through_the_launcher` | yes | LC5 |
| R33 | `test_r33_the_clone_is_on_the_tasks_branch_with_its_submodules`, `test_r33_a_released_task_continues_in_its_kept_clone` | yes | — |
| R34 | `test_r34_a_clean_and_pushed_clone_is_removed`, `test_r34_any_other_clone_is_kept_and_its_task_held` | yes | — |
| R35 | `test_r35_local_is_refused_with_a_task`, `test_r35_a_step_is_refused_with_a_task` | yes | — |
| R36 | `test_r36_sessions_that_cannot_run_are_refused`, `test_r36_a_terminal_session_releases_a_held_task` | yes | — |
| R37 | `test_r37_make_remove_removes_the_staging_devcontainers_clones` | yes | — |
| R38 | `test_r38_a_claimed_task_refuses_a_second_session` | yes | — |
| R39 | `test_r39_a_claim_left_by_a_crash_is_cleared_and_its_task_held` | yes | — |
| R40 | `test_r40_a_session_that_moves_nothing_forward_holds_its_task`, `test_r40_a_session_that_moves_its_task_forward_does_not_hold_it`, `test_r40_the_owners_session_is_judged_by_what_the_owner_left` | yes | — |
| R41 | `test_r41_on_the_host_it_runs_in_the_devcontainer`, `test_r41_it_does_not_start_a_stopped_devcontainer`, `test_r41_on_the_host_it_refuses_what_needs_shared_files`, `test_r41_in_a_devcontainer_it_runs_the_installed_command` | yes | LC6 |
| R42 | `test_r42_only_that_script_gains_a_way_out_of_the_sandbox` | yes | LC6 |
| R43 | `test_r43_the_files_that_run_outside_the_sandbox_cannot_be_written` | yes | LC6 |
| R44 | `test_r44_the_skills_hand_over_git_commands_a_denied_file_blocks` | yes | — |
| R45 | `test_r45_with_no_terminal_an_unusable_cache_starts_nothing`, `test_r45_with_no_terminal_an_unset_cache_starts_nothing`, `test_r45_with_no_terminal_a_cache_under_5_hours_old_starts` | yes | — |
| R46 | `test_r46_above_95_it_says_when_that_can_change`, `test_r46_with_several_windows_above_95_it_gives_the_latest_reset` | yes | — |
| R47 | `test_r47_at_a_terminal_it_still_starts_without_asking` | not marked | — |
| R48 | `test_r48_the_entrypoint_runs_dispatch_as_council_in_two_devcontainers`, `test_r48_only_one_dispatch_uses_a_database` | yes | — |
| R49 | `test_r49_the_task_that_waited_longest_starts_first`, `test_r49_it_starts_the_owner_when_the_task_waits_for_it`, `test_r49_held_waiting_and_unswitched_tasks_are_not_started`, `test_r49_it_looks_for_work_every_10_seconds` | yes | — |
| R50 | `test_r50_a_session_not_started_keeps_its_task_waiting`, `test_r50_the_clones_own_launcher_is_not_used` | yes | — |
| R51 | `test_r51_a_dispatch_session_is_marked_and_told_to_do_the_work` | yes | — |
| R52 | `test_r52_a_branch_missing_from_origin_holds_the_task`, `test_r52_submodules_that_cannot_be_prepared_hold_the_task` | yes | — |
| R53 | `test_r53_each_session_has_one_log`, `test_r53_the_log_is_written_while_the_session_runs`, `test_r53_a_failed_session_holds_its_task` | yes | — |
| R54 | `test_r54_the_switch_starts_off_and_is_kept`, `test_r54_make_works_the_switch` | yes | — |
| R55 | `test_r55_a_session_past_its_time_is_ended_and_its_task_held`, `test_r55_r56_the_limits_are_4_hours_and_8_sessions_unless_set` | yes | — |
| R56 | `test_r55_r56_the_limits_are_4_hours_and_8_sessions_unless_set`, `test_r56_a_family_is_held_after_its_sessions_without_the_operator`, `test_r56_an_operator_act_starts_the_count_again`, `test_r24_r56_release_family_releases_what_the_limit_held` | yes | — |
| R57 | `test_r57_off_now_ends_the_session_and_every_process_it_started`, `test_r57_off_now_kills_what_has_not_stopped_after_30_seconds`, `test_r57_off_lets_the_session_finish`, `test_r57_make_dispatch_off_now` | yes | LC7 |
| R58 | `test_r58_logs_are_deleted_after_14_days` | yes | — |
| R59 | `test_r59_the_uat_skills_turn_the_real_dispatch_off_and_on_again` | yes | — |
| R60 | `test_r60_the_skill_covers_every_command_and_the_workflow`, `test_r60_every_agent_is_required_to_use_it` | no | — |
| R61 | `test_r61_the_rules_no_longer_say_that_tasks_do_not_exist` | no | — |
| R62 | `test_r62_the_methodology_numbers_minor_releases_as_auto_does` | no | LC8 |
| R63 | `test_r63_one_commit_and_no_tag`, `test_r63_no_tag_from_a_worktree`, `test_r63_an_interruption_once_the_commit_is_made_keeps_it` | yes | — |
| R64 | `test_t4_uat.py (0.2.0 AUTO R11's)` | not marked | — |
| R65 | `test_r65_the_tag_is_created_only_after_the_approval` | yes | — |
| R66 | `test_r66_an_approved_step_prints_its_commit`, `test_r66_requested_changes_have_a_status_of_their_own`, `test_r66_every_failed_condition_is_named` | yes | LC9 |
| R67 | `test_r67_the_latest_counted_review_must_approve_the_head`, `test_r67_reviews_that_only_comment_are_ignored` | yes | — |
| R68 | `test_r68_the_steps_approver_comes_from_roles` | yes | — |
| R69 | `test_r69_a_completion_needs_an_approver_ci_and_the_comment_first`, `test_r69_only_the_apps_earlier_comment_on_the_commit_counts` | yes | — |
| R70 | `test_r70_release_approval_uses_the_command` | yes | — |
| R71 | `test_r71_closing_a_step_does_everything_before_the_approval` | no | — |
| R72 | `test_r72_nothing_watches_a_pr`, `test_r72_the_methodology_says_who_closes_a_step` | no | — |
| R73 | `test_r73_t17s_rules_say_which_steps_they_apply_to`, `test_r73_t19s_rules_say_which_steps_they_apply_to` | no | — |
| R74 | `test_r74_advancing_tasks_creates_a_steps_tasks_together` | no | — |
| R75 | `test_r75_acceptance_is_signaled_only_under_its_conditions` | no | — |
| R76 | `test_r76_enoch_keeps_no_state_file` | no | — |
| R77 | `test_r77_the_approval_is_checked_before_anything_is_created`, `test_r77_on_the_uat_form_the_tag_command_is_logged` | no | — |
| R78 | `test_r78_it_covers_every_other_outcome` | no | — |
| R79 | `test_r79_start_step_is_gone`, `test_r79_make_release_keeps_only_the_authors_part` | no | — |
| R80 | `test_r80_start_release_does_everything_a_release_starts_with` | no | — |
| R81 | `test_r81_uat_setup_and_enochs_profile_use_the_new_skills` | no | — |

## Final Review
Not run yet: it runs when every ticket has a `complete` line.

### Rulings I made
In the Ledger, until the final review.

### Deferred minors
- `make test` collects the tests of `council/repos/external/superpowers` wherever submodules are initialized, which T1 makes every devcontainer do. They pass at the pinned commit. Limiting pytest to this repository's tests is a change to `pyproject.toml`, outside this step's grant.

## Open Questions
- **Q1** [UPSTREAM] LC9 needs a PR approved at its current head, and there is none: every step PR got 
  its `WIP` commits after its approval, and the `rc` PRs have no step. Recommended: approve PR #47 
  (Requirements) again, at its head `7f1846c`, which differs from what was approved only by the `WIP` 
  status and the working-copy summary. Hamilton then runs LC9 on it. (Hamilton 0.1.0 / Claude Opus 
  5.5 2026-12-19 01:30)
- **Q2** [CLARIFY] R34 says a Task whose clone is kept is held, and R21 says a `COMPLETED` Task does 
  not change. Which applies when a session completes its Task but leaves unpushed work? Recommended, 
  and built this way: the Task stays `COMPLETED` and is also held, naming the clone; `list --held` 
  shows it, and an Operator can release it. Nothing else about it can change. (Hamilton 0.1.0 / 
  Claude Opus 5.5 2026-12-19 01:30)

## Proposals

## Discussion

## Future
