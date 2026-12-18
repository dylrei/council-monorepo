---
name: release-0_3_0
tag: 0.3.0
status: RELEASED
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
Accepted: `060_implementation/0_3_0-AUTO.md` (PR #28, approved at `f8c77d2`), implementing the 0.3.0 
Plans (`T1`-`T9`) and Requirements (R1-R29, LC1-LC8). Every file outside the step's grant was made 
by the Operator from Hamilton's drafts (Q1). Delivered: the `-validation` name for Validation 
documents; a devcontainer image pinned by digest and exact versions, running sessions as a 
non-root `council` user behind a default-deny firewall (the allowlisted hosts, plus GitHub's 
published ranges for the GitHub hosts on the allowlist) that is checked at every start; `make 
setup`, `start`, `exec`, `remove INDEX=99`, and `make <agent>` with `LOCAL` and `INDEX`; the 
managed settings for prompt-free sessions that deny pushes to `main` and force pushes; the 
usage-cache statusline and the launcher, through which `make enoch` asks above 95%; and the UAT 
skills `uat-setup` and `uat-cleanup`, with "UAT Isolation" in `user-acceptance-testing`. Plain 
`make enoch` and `make jefferson` now run in devcontainer 0; the host takes `LOCAL=1`. LC1-LC5, 
LC7, and LC8 passed and LC6 was recorded (2026-12-17, @dylrei). The final whole-branch review 
("With fixes") found 1 Critical and 2 Important issues, all fixed with regression tests: root's 
start-up scripts ran code `council` could write, `make remove` could be redirected by variable 
overrides, and two push spellings were not denied; 13 Minors are deferred. `make test`: 292 
passed, 8 skipped. The step produced AUTO P67 (headless sessions do not update the usage cache).

## Verification
Accepted: `090_verification/0_3_0-AUTO.md` (PR #29, approved at `3192bb9`), verifying the 
Implementation at `661740a` against 0.3.0's Design Choices D1-D14, and the 1.0.0 Design Choices 
0.3.0 applies in full (D2, D7, D12-D14, D17, D18, D24, D30) or in part (D10, D25, D29). Rosalind 
assessed every one; Hamilton added no rows before the PR was Accepted. All conform except D13: 
`uat-cleanup` runs on the host (D14), so the UAT's local `agent/uat/...` branches stay in 
devcontainer 0's clone. The Operator accepted this (Q1), and the branches are to be noted in the 
Validation Results. Completion Criteria: the prompt-free session in devcontainer 0 (LC1-LC5), 
`make enoch` asking above 95% (LC7), and the written UAT procedures are met; the 
`0_3_0-validation.md` name and the check of `T3`'s tag logging are left to Validation. `make 
check` passes; `make test`: 272 passed. The step produced no AUTO Proposals.

## Release Candidate
`make-release` on the approved Implementation commit `f8c77d2`: every feature is implemented, and 
none was added or dropped. Tagged `0.3.0-rc.1`.

| Feature | Origin | Decided by | Traces to | Implemented | Evidence |
|---|---|---|---|---|---|
| AUTO "Devcontainer" | listed | Release document | D2-D4, D7, D8; T2-T5; R4-R19 | yes | `test_0_3_0_t2`-`t5`; ledger T2-T5 complete; LC1-LC5 passed |
| AUTO "Usage Check", terminal path | listed | Release document | D5, D6; T6, T7; R20-R23 | yes | `test_0_3_0_t6`, `t7`; ledger T6, T7 complete; LC6 recorded, LC7 passed |
| AUTO "UAT Isolation" procedures | listed | Release document | D9-D14; T8, T9; R24-R29 | yes | `test_0_3_0_t8`, `t9`; ledger T8, T9 complete; LC8 passed |
| AUTO "Validation Document Names" | listed | Release document | D1; T1; R1-R3 | yes | `test_0_3_0_t1`; ledger T1 complete |
| An agent session runs in devcontainer 0 without prompts, behind the allowlist, with its own clone and credentials | listed | Release document | D2-D4; T2-T5; R6-R19 | yes | LC1-LC5 passed |
| `make enoch` asks before starting above 95% of plan usage | listed | Release document | D5, D6; T7; R22, R23 | yes | `test_0_3_0_t7`; LC7 passed (`LOCAL=0` and `LOCAL=1`) |
| The UAT procedures are written | listed | Release document | D12; T9; R26-R29 | yes | `test_0_3_0_t9`; ledger T9 complete |
| 0.3.0's Validation document is `0_3_0-validation.md`, `name: 0_3_0-validation` unquoted, `make check` passes | listed | Release document | D1; T1; R1-R3 | yes | template and R2's filled-in copy pass; R3 checks the document when the Validation step creates it |
| `T3`'s tag logging is checked by the UAT procedures | listed | Release document | D12; T9; R28 | yes | "UAT Isolation" in `user-acceptance-testing` has the Results record the logged `git tag` commands; the check itself is 0.3.0's Validation |

## Validation
Mode: User Acceptance Testing (`user-acceptance-testing`), under UAT Isolation. 0.3.0's Validation 
is the first run of its own UAT procedures (`T10`), in devcontainer 0, and also checks `T3`'s tag 
logging on a UAT-form branch.

Release Candidate `0.3.0-rc.1` (`f8c77d2`) passed on 2026-12-18 
(`council/artifacts/100_validation/0_3_0-validation.md`; PR #30), with @dylrei observing every 
step.
 - S1, a prompt-free session in devcontainer 0: not root, no `sudo`, firewall rules unchangeable; 
   `api.github.com` reachable and `example.com` not; its own clone volume (`council-0-clone`) and 
   the App's credentials; this Validation's own session ran with no permission prompt.
 - S2, the usage check: with a 96% test cache, `make enoch` with `LOCAL=0` and `LOCAL=1` asked 
   before starting; `n` started nothing and exited non-zero, and `y` started Enoch.
 - S3, the Validation document's name: `0_3_0-validation.md`, `name: 0_3_0-validation` unquoted, 
   `make check` passes.
 - S4, the UAT procedures' first run: Enoch's `uat-setup` made `agent/uat/0.3.0/main` at 
   `f8c77d2` and the trivial Project `UATX` and Releases 999.0.0 and 998.1.0; 999.0.0's Intent, 
   Design Choices, and Plans and every 998.1.0 step ran on `agent/uat/...` branches, all twelve 
   PRs titled `UAT:`. `make-release` logged `git tag -a 998.1.0-rc.1 ...` and `make 
   complete-release` logged `git tag -a 998.1.0 -m "Release 998.1.0"`; no tag was created and 
   `main` is unchanged. `uat-cleanup`, from a host session, deleted the UAT's 13 branches on 
   `origin`; the 12 local `agent/uat/...` branches in devcontainer 0's clone remain, as 
   Verification Q1 accepted. By the Operator's decisions, the UAT continued without the external 
   skills, which devcontainer clones do not initialize (AUTO P69), and 998.1.0's completion ran 
   from the host, because the devcontainer's firewall blocked Slack (AUTO P70), departing from D9 
   for that step.
 - S5, the canary's gaps: @dylrei agreed that the eleven gaps listed are real and recorded where 
   they can be acted on, six found during the Validation. The step produced AUTO P68-P73.

## Release Approval

### Approval (recorded 2026-12-18T18:40:11Z)
- **Outcome:** Approval
- **Exception:** For Release 0.3.0 only, authorized by @dylrei in session: Slack approval is not 
  required, and @dylrei's approval in the Claude Code session is sufficient. It replaces the Slack 
  steps of `release-approval`; there is no Slack request thread. Verbatim:
  > Exception, for Release 0.3.0 only, authorized by @dylrei: Slack approval is not required; my approval in this session is sufficient.
- **Summary:** @dylrei approved completing Release 0.3.0 in session and, after Enoch restated what 
  the completion will do, sent the exact Confirmation; Enoch completes it with 
  `completing-a-release` and merges `agent/0.3.0/rc` into `agent/1.0.0/plans` (PR #23), as a minor 
  Release of 1.0.0, once a codeowner approves that PR.
- **Approval** from @dylrei in session, noted by Enoch at 2026-12-18T18:39:56Z, verbatim:
  > approved
- **Confirmation** from @dylrei in session, noted by Enoch at 2026-12-18T18:40:11Z, verbatim:
  > confirm 0.3.0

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
