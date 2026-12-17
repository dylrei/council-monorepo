---
name: release-0_3_0
tag: 0.3.0
status: WIP
description: >-
  The working copy for Release 0.3.0, a minor Release of 1.0.0
---

# Release 0.3.0

## Goals
1. Run agent sessions in isolated devcontainers, check plan usage before starting Enoch, and 
   write the UAT procedures, so later minor Releases validate under UAT Isolation
2. Serve as a canary under AUTO's canary rules ("Development 'Canary' Context"), as a minor 
   Release of 1.0.0

## Included Work
### AUTO
 - "Devcontainer" (`T5`, `T6`, `T7`)
 - "Usage Check", terminal path (`T8`, `T9`)
 - The procedures in "UAT Isolation" (`T10`)
 - "Validation Document Names"

From Tranche B of `council/artifacts/040_plans/1_0_0-AUTO.md`. 
Its `agent/0.3.0/rc` stacks on `agent/1.0.0/plans`.

Baseline assumption: 0.3.0 uses 1.0.0's Intent and Design Choices, and 0.2.0's where they decide 
something 1.0.0's do not, referring to them and recording where it departs from them, starting 
with the change to 0.2.0 AUTO D6's Validation `name` ("Validation Document Names").

## Completion Criteria (Definition of "Done")
 - An agent session runs in devcontainer 0 without permission prompts, behind the allowlist, with 
   its own clone and credentials
 - `make enoch` asks before starting above 95% of plan usage
 - The UAT procedures are written
 - 0.3.0's Validation document is `0_3_0-validation.md`, with `name: 0_3_0-validation` unquoted, 
   and `make check` passes
 - `T3`'s tag logging is checked by the UAT procedures: on a UAT-form branch 
   (`agent/uat/<release-tag>/<name>`), `make complete-release` and `make-release` log the 
   `git tag` command they would have run, and create no tag

## Intent
Accepted: `020_intent/0_3_0-AUTO.md` (PR #24), which refers to 1.0.0's Intent 
(`020_intent/1_0_0-AUTO.md`), and to 0.2.0's where it decides something 1.0.0's does not, for 
whatever does not change. No new goals: 0.3.0 delivers prompt-free agent work in an isolated 
devcontainer and the staging environment and UAT procedures 1.0.0's measure of success needs, and 
the canary goal applies unchanged. In scope are the four AUTO items in "Included Work"; the Slack 
path of the launcher, the launcher for agents other than Enoch, and devcontainers beyond 
`INDEX=0` (except a staging one the UAT procedures need) are out. Departure from 1.0.0's Intent: 
"Validation Document Names", a consistency fix from PARK that serves no 1.0.0 goal directly. The 
only priority is readiness for 0.3.0's own Validation, which is the UAT procedures' first use. 
Tradeoff: Validation by first use. Guardrail added: "Firewall first", no prompt-free session runs 
in a devcontainer until it is shown to reach only the allowlisted hosts. The step produced no AUTO 
Proposals.

## Design Choices
Accepted: `030_design_choices/0_3_0-AUTO.md` (PR #25), which refers to 1.0.0's Design Choices, and 
to 0.2.0's where they decide something 1.0.0's do not. It evaluates them: D2, D7, D12-D14, D17, 
D18, D24, and D30 apply as they are, D10, D25, and D29 in part, D1 is replaced by AUTO P57's rule, 
and 0.2.0 AUTO D6's Validation `name` changes. New decisions:
 - D1: Validation documents are named `<release-tag-with-underscores>-validation`, from 0.3.0's 
   own; existing ones keep their names.
 - D2-D4: the image's settings are Claude Code's managed settings (prompts bypassed, its sandbox 
   off, pushes to `main` and force pushes denied); sessions run as a non-root user behind a 
   firewall of exact hosts that is checked at every start and stops the container if the check 
   fails; a devcontainer reaches GitHub as the App, with the token cache at a writable path.
 - D5-D8: `make enoch` checks usage with `LOCAL=0` and `LOCAL=1`; the launcher and usage cache are 
   Python behind `scripts/` wrappers, run where the session runs; `make` does not start a 
   devcontainer it needs; the Dockerfile pins its versions.
 - D9-D14: a UAT runs in a staging devcontainer (`INDEX=99`), except 0.3.0's, which runs in 
   devcontainer 0 and tears none down; the UAT procedures are Enoch skills `uat-setup` and 
   `uat-cleanup` and a "UAT Isolation" section in `user-acceptance-testing`; 0.3.0's UAT ends with 
   the branch cleanup; Enoch removes the staging devcontainer from a host session through 
   `make remove`, which refuses every other index, and AUTO D3 is unchanged.

No prototypes were run. The step produced no AUTO Proposals.

## Plans
Accepted: `040_plans/0_3_0-AUTO.md` (PR #26), which evaluates Tranche B of the 1.0.0 Plans 
(1.0.0 `T5`-`T10`): 1.0.0 `T5` splits into the firewalled image (`T2`) and its managed settings 
(`T4`), and 1.0.0 `T10` into `make remove` (`T8`) and the UAT skills (`T9`); "Validation Document 
Names" is added as `T1`. Nine tickets in four Tranches:
 - A: `T1` Validation document names.
 - B, firewall first: `T2` image behind a checked firewall, `T3` `make start` and `make exec`, 
   `T4` prompt-free sessions, `T5` `make <agent>` in a devcontainer. Done when an agent session 
   runs in devcontainer 0 without prompts, behind the allowlist.
 - C, Usage Check: `T6` usage cache, `T7` launcher on the terminal path. Done when `make enoch` 
   asks above 95% with `LOCAL=0` and `LOCAL=1`.
 - D, UAT procedures: `T8` `make remove` for devcontainer 99, `T9` the UAT skills, first used by 
   0.3.0's Validation.

Main risks: the firewall may not work under Docker on the Operator's Mac, which holds Tranches 
B-D; headless sessions may not run the statusline; the hosts Claude Code needs are unknown until 
`T2`; and Validation by first use. The step produced no AUTO Proposals.

## Requirements
Accepted: `050_requirements/0_3_0-AUTO.md` (PR #27), responding to the 0.3.0 Plans (`T1`-`T9`) 
and Design Choices (AUTO D1-D14). Twenty-nine requirements (R1-R29), grouped by ticket. Each one 
an automated test can show has a pytest test in `src/council_monorepo/tests/auto/` 
(`test_0_3_0_t<n>_*.py`), run under `make test` with no network, Docker, or Claude login: `make` 
targets run in a temporary copy of the repository with a fake `docker` (`devcontainer_repo.py`), 
and R22's terminal-prompt tests skip where no pseudo-terminal is allowed. What a test cannot show 
(the firewall, the image at run time, a Claude session) is covered by eight live checks (LC1-LC8), 
which the Operator performs during Implementation and which are recorded in its "Requirements 
Coverage"; a failed live check blocks the step. The Validation file name test is not `xfail`, 
since it must keep passing. `make test`: 166 passed, 8 skipped, 71 xfailed. The step produced AUTO 
P66 (the "Verification and Validation Templates" feature text names Validation documents in the 
new form).

## Implementation

## Verification

## Release Candidate

## Validation
Mode: User Acceptance Testing (`user-acceptance-testing`), under UAT Isolation. 0.3.0's Validation 
is the first run of its own UAT procedures (`T10`), in devcontainer 0, and also checks `T3`'s tag 
logging on a UAT-form branch.

## Release Approval

## Open Questions

## Proposals

## Discussion
- Resolved by content update, as the Operator chose (a) in session. "Validation" now sets the mode 
  to User Acceptance Testing under UAT Isolation: 0.3.0's Validation is the first run of its own 
  UAT procedures (`T10`), in devcontainer 0, and also checks `T3`'s tag logging. (Q1, @dylrei :: 
  Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 00:55)
- Adopted. "Completion Criteria" now says the UAT procedures check `T3`'s tag logging: on a 
  UAT-form branch, `make complete-release` and `make-release` log the `git tag` command they would 
  have run and create no tag. (P1, @dylrei :: Enoch 0.1.0 / Claude Opus 5.5 2026-12-16 00:55)

## Future
