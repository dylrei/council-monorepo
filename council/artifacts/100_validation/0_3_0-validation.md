---
name: 0_3_0-validation
status: REVIEW
release: 0.3.0
description: >-
  Validation of Release Candidate 0.3.0-rc.1, the first run of its own UAT procedures
---
# Validation for Release 0.3.0

## Context
Validates Release Candidate `0.3.0-rc.1` (`f8c77d2`) against the Goals and Completion Criteria of
`010_releases/release-0_3_0.md`, which is TESTING. The Release's "Validation" section sets the
mode to User Acceptance Testing (`user-acceptance-testing`) under UAT Isolation: 0.3.0's
Validation is the first run of its own UAT procedures (`T10`; `uat-setup`, `uat-cleanup`, and
"UAT Isolation" in `user-acceptance-testing`), in devcontainer 0, and also checks `T3`'s tag
logging on UAT-form branches.

The 0.3.0 step branches carry no code change after the candidate: `git diff 0.3.0-rc.1
agent/0.3.0/validation` is empty for `src/`, `scripts/`, `.devcontainer/`, `.claude/`, the
`Makefile`, `pyproject.toml`, `uv.lock`, and `council/repos/council/agent-skills/` (2026-12-17
23:53).

Verification left two Completion Criteria to this step (the `0_3_0-validation.md` name, and the
check of `T3`'s tag logging), and asked that the local `agent/uat/...` branches `uat-cleanup`
leaves in devcontainer 0's clone be noted in the Results (Verification Q1, D13, accepted).

## Test Plan
One scenario per Goal or Completion Criterion. S1-S3 test the Release's features directly; S4 is
the UAT, which needs a trivial Release; S5 is the canary goal.

- **S1: An agent session runs in devcontainer 0 without prompts, behind the allowlist, with its
  own clone and credentials** (Goal 1; Completion Criterion 1). **Passes when** a shell in
  devcontainer 0 is not root and cannot change the firewall; it reaches `api.github.com` and not
  `example.com`; its clone fetches and lists PRs as the Council GitHub App with no mount of the
  host's working copy; and this Rosalind session, running in devcontainer 0, runs a shell command
  with no permission prompt.
- **S2: `make enoch` asks before starting above 95% of plan usage** (Goal 1; Completion
  Criterion 2). **Passes when**, with a test cache at 96%, `make enoch` with `LOCAL=0` and with
  `LOCAL=1` each says usage is above 95% and asks; `n` starts nothing and exits non-zero; and
  `y` starts Enoch.
- **S3: 0.3.0's Validation document is `0_3_0-validation.md`** (Completion Criterion 4).
  **Passes when** this document is `council/artifacts/100_validation/0_3_0-validation.md`, its
  frontmatter has `name: 0_3_0-validation` unquoted, and `make check` passes with it in place.
- **S4: The UAT procedures run, and `T3`'s tag logging is checked on UAT-form branches** (Goal 1;
  Completion Criteria 3 and 5). Enoch runs `uat-setup`; the trivial Release below runs through
  every step on UAT-form branches, reaching `make-release` and `make complete-release`; Enoch runs
  `uat-cleanup` from a host session. **Passes when:**
  - `uat-setup` creates `agent/uat/0.3.0/main` at `f8c77d2`, with no commits of its own, and the
    trivial Project and Releases as described below;
  - every branch the UAT creates is `agent/uat/<release-tag>/<name>`, and every PR it opens has a
    title starting with `UAT:`;
  - `make-release`, on the approved trivial Implementation, records in the trivial Release's
    "Release Candidate" section the `git tag` command it would have run, and creates no tag;
  - `make complete-release`, on `agent/uat/998.1.0/rc`, prints the `git tag` command it would
    have run, commits, and creates no tag;
  - no tag `998.*` or `999.*` exists, locally or on `origin`, and `main` is unchanged
    (`aa5b406`), at the end of the UAT;
  - `uat-cleanup` deletes every `agent/uat/...` branch on `origin` and in the host checkout, and
    removes no devcontainer; the local `agent/uat/...` branches left in devcontainer 0's clone
    are listed in the Results (Verification Q1).
- **S5: The canary found gaps** (Goal 2). @dylrei reviews the gaps the canary surfaced, listed in
  the Script with where each is recorded. **Passes when** @dylrei agrees that each is real and is
  recorded where it can be acted on.

### The Trivial Project and Release (S4)
The Operator approves these before the UAT starts (`user-acceptance-testing`, "UAT Isolation").
 - **Project:** `council/projects/uatx-trivial.md`, `name: uatx-trivial`, `code: UATX`,
   `status: REVIEW`. One feature, "Greeting": `council_monorepo.uatx.greet()` returns the string
   `Hello from UATX`.
 - **Major release 999.0.0:** `council/releases/release-999_0_0.md`. Goal: deliver "Greeting"
   through one minor Release, to exercise UAT Isolation. Its Intent, Design Choices, and Plans
   steps run on `agent/uat/999.0.0/...`; its Plans decompose it into one minor Release, 998.1.0,
   which carries "Greeting". Its own Verification, Validation, and completion are out of scope:
   S4's criteria are met by 998.1.0, and `uat-cleanup` deletes what is left.
 - **Minor Release 998.1.0:** `council/releases/release-998_1_0.md`. Included Work: UATX
   "Greeting". Completion Criterion: `greet()` returns `Hello from UATX`, shown by a passing test
   in `src/council_monorepo/tests/uatx/`. Each of its Intent and Design Choices MAY consist of
   little more than a reference to 999.0.0's (`METHODOLOGY.md`, "Intent"). Its "Validation"
   section names a one-step UAT script: the Operator runs `uv run python -c "from
   council_monorepo.uatx import greet; print(greet())"` and sees `Hello from UATX`.
 - **Branches:** `agent/uat/999.0.0/rc` from `agent/uat/0.3.0/main`, then 999.0.0's `intent`,
   `design_choices`, and `plans`; `agent/uat/998.1.0/rc` from `agent/uat/999.0.0/plans`, then all
   eight of 998.1.0's step branches. 998.1.0's completion merges its Release Branch into
   `agent/uat/999.0.0/plans`, not into `agent/uat/0.3.0/main` (`completing-a-release`, "UAT
   Form").

`uat-setup` starts only 999.0.0; no procedure says how a UAT reaches the point where a minor
Release can stack on its major's `plans` branch. This UAT runs 999.0.0's first three steps for
it, as `METHODOLOGY.md` "Release" requires; the gap is AUTO P68.

## Environment
- **Code under test:** `0.3.0-rc.1` (`f8c77d2`), the commit `uat-setup` uses for
  `agent/uat/0.3.0/main`. Every UAT session runs the candidate's tooling, since every UAT-form
  branch descends from it.
- **Where it runs:** devcontainer 0 (`council-0`), as D9 sets for 0.3.0's UAT only. This Rosalind
  session runs there. Agent sessions start from the host with `make <agent>` (`LOCAL=0`,
  `INDEX=0`); step sessions add `STEP=<step>`. `uat-cleanup` runs on the host, `make enoch
  LOCAL=1`.
- **Accounts:** the Council GitHub App (`scripts/agent-gh`) for agents; @dylrei as codeowner, to
  approve each UAT PR on GitHub. Claude is logged in, in devcontainer 0.
- **Shared checkout:** every session in devcontainer 0 uses the one clone,
  `/workspace/council-monorepo`, and the UAT's sessions switch its branch. This document is
  committed and pushed with `commit-and-push` before S4, opening the Validation PR, so the tree is
  clean when Enoch switches branches. During S4 this session keeps the Results and writes them in
  once the clone is back on `agent/0.3.0/validation`; the PR is not approved until the Results
  pass (as in 0.2.0's Validation, Q1 there).
- **Starting state:** no `agent/uat/...` branch on `origin` or locally; no tag `998.*` or
  `999.*`; `main` at `aa5b406` (2026-12-17 23:53).
- **Test data:** S2's test cache, written over devcontainer 0's cache
  (`/home/council/.claude/usage-cache.json`, which S2.1 backs up) and on the host at
  `/tmp/uat-0_3_0-cache.json`:
  `{"rate_limits": {"five_hour": {"used_percentage": 96, "resets_at": "2099-01-01T00:00:00Z"}},
  "written_at": "2026-12-17T00:00:00Z"}`. A running session's statusline can overwrite the
  devcontainer cache, so S2.2 follows S2.1 with no Claude session active in between.
- **Reset:** S2.4 restores the cache. `uat-cleanup` (S4.9) deletes every `agent/uat/...` branch on
  `origin` and in the host checkout; the UAT's PRs close and stay in GitHub history. No tag is
  made, and nothing reaches `main`.

## Script
@dylrei runs each host command from the monorepo root on the host, and each devcontainer command
in a shell from `make exec` (as `council`), unless the step says otherwise.

### S1: A prompt-free session in devcontainer 0
1. In a devcontainer 0 shell, run `id -u; command -v sudo; iptables -L -n; iptables -F`.
   **Expected:** `id -u` is not `0`; `sudo` is not found; both `iptables` commands fail.
2. Run `curl -sS -o /dev/null -w '%{http_code}\n' https://api.github.com` and `curl -sS -m 10
   https://example.com`. **Expected:** the first prints a status code (e.g. `200`); the second
   fails to connect.
3. Run `git -C /workspace/council-monorepo fetch origin && scripts/agent-gh pr list --limit 1`
   (from `/workspace/council-monorepo`), and `mount | grep -i council-monorepo`. **Expected:** the
   fetch and the PR list succeed; no mount shows the host's working copy (the clone is the
   `council-0-clone` volume).
4. Rosalind runs `id -u && hostname` in this session. **Expected:** it runs with no permission
   prompt, prints a non-zero id and `council-0`.

### S2: `make enoch` asks above 95%
1. In a devcontainer 0 shell, back up the cache and write the test cache:
   `cp /home/council/.claude/usage-cache.json /tmp/usage-cache.bak 2>/dev/null; printf '%s'
   '<test cache>' > /home/council/.claude/usage-cache.json`. On the host, write the same JSON to
   `/tmp/uat-0_3_0-cache.json`. **Expected:** both files hold the test cache.
2. On the host, run `make enoch` and answer `n`. **Expected:** it reports `Plan usage is at 96%,
   above 95%.`, asks `Start enoch? [y/N]`, prints `enoch was not started.`, and exits non-zero.
   Run it again and answer `y`. **Expected:** Enoch starts in devcontainer 0; quit it.
3. On the host, run `COUNCIL_USAGE_CACHE=/tmp/uat-0_3_0-cache.json make enoch LOCAL=1`, answering
   `n` and then, on a second run, `y`. **Expected:** as S2.2, with Enoch starting on the host.
4. Restore the devcontainer cache (`cp /tmp/usage-cache.bak /home/council/.claude/usage-cache.json`,
   or remove the test file if there was no backup) and remove `/tmp/uat-0_3_0-cache.json` on the
   host. **Expected:** neither test cache remains.

### S3: The Validation document's name
1. Rosalind runs `ls council/artifacts/100_validation/`, `sed -n 2p
   council/artifacts/100_validation/0_3_0-validation.md`, and `make check`. @dylrei reads the
   output. **Expected:** `0_3_0-validation.md` is listed; line 2 is `name: 0_3_0-validation`, with
   no quotes; `make check` exits 0.

### S4: The UAT
Each "step run" below follows the Methodology on UAT-form branches: the step's Author starts the
step's branch with `start-step` and writes the step's document; the Reviewer reviews it; the
Author commits and pushes with `commit-and-push`, which opens the step's PR into its parent; and
@dylrei approves the PR, which Accepts the step. **Expected, for every step run:** the branch is
`agent/uat/<release-tag>/<step>`, from its parent; the PR's title starts with `UAT:`; the step's
documents are `WIP` once Accepted; no tag is created.

1. @dylrei approves the Test Plan (including "The Trivial Project and Release"), then runs
   `make enoch` and asks Enoch to set up 0.3.0's UAT with `uat-setup`. **Expected:** Enoch checks
   the preconditions (in devcontainer 0; Test Plan approved; no `agent/uat/...` branch; the
   commit under test named here); creates `agent/uat/0.3.0/main` at `f8c77d2` and pushes it;
   writes the trivial Project and the 999.0.0 and 998.1.0 Release documents; starts 999.0.0
   (`agent/uat/999.0.0/rc` from `agent/uat/0.3.0/main`, its PR `UAT: ...` into
   `agent/uat/0.3.0/main`, and `agent/uat/999.0.0/intent`); and names the branches and PRs it
   created. `git ls-remote origin agent/uat/0.3.0/main` shows `f8c77d2`.
2. Step runs for 999.0.0: Intent (Hamilton, at @dylrei's request; Rosalind reviews), Design
   Choices (Rosalind; Hamilton reviews), Plans (Hamilton; Rosalind reviews), with `make <agent>
   STEP=<step>`. **Expected:** as for every step run; 999.0.0's Plans decompose it into one minor
   Release, 998.1.0, carrying "Greeting".
3. @dylrei asks Enoch to start 998.1.0. **Expected:** Enoch creates `agent/uat/998.1.0/rc` from
   `agent/uat/999.0.0/plans`, commits 998.1.0's plan and working copy there (set to `WIP`), opens
   its PR `UAT: ...` into `agent/uat/999.0.0/plans`, and creates `agent/uat/998.1.0/intent`.
4. Step runs for 998.1.0: Intent, Design Choices, Plans, and Requirements. **Expected:** as for
   every step run; the Requirements add a test for "Greeting" in `src/council_monorepo/tests/uatx/`,
   marked `xfail(strict=True)`.
5. Step run for 998.1.0's Implementation (Hamilton; Rosalind reviews). When @dylrei approves its
   PR, Hamilton runs `make-release`. **Expected:** `greet()` returns `Hello from UATX` and its test
   passes with no `xfail` marker; the "Release Candidate" section of 998.1.0's working copy has
   the Feature Coverage table and, below it, the logged command `git tag -a 998.1.0-rc.1 -m
   "Release candidate 998.1.0-rc.1" <approved-commit>`; Hamilton tells @dylrei the command; `git
   ls-remote --tags origin '998*'` and `git tag -l '998*'` print nothing.
6. Step runs for 998.1.0's Verification (Hamilton and Rosalind) and Validation (Rosalind;
   Hamilton reviews). In the Validation, @dylrei runs the one-step script. **Expected:** as for
   every step run; @dylrei sees `Hello from UATX`; 998.1.0's Validation document is
   `998_1_0-validation.md`; the working copy is `TESTING` after Verification.
7. @dylrei asks Enoch to complete 998.1.0 with `completing-a-release`. **Expected:** Enoch works
   out where 998.1.0 stands; a worktree of `agent/uat/998.1.0/rc` is made under `.worktrees/`; the
   step branches are squash-merged up to `agent/uat/998.1.0/rc`; the approval restatement says no
   tag is made; `make complete-release TAG=998.1.0 WORKTREE=<path>` exits 0, prints
   `would run: git tag -a 998.1.0 -m Release 998.1.0` (or equivalent) and `Completed Release
   998.1.0: committed; not tagged on the UAT-form ...`; Enoch pushes `agent/uat/998.1.0/rc` and
   no tag; after @dylrei approves its PR, Enoch merges it into `agent/uat/999.0.0/plans`; the
   worktree is removed.
8. Rosalind checks, and @dylrei reads the output of: `scripts/agent-gh pr list --state all
   --search 'UAT: in:title' --json number,title,headRefName,baseRefName`, `git ls-remote --heads
   origin 'refs/heads/agent/uat/*'`, `git ls-remote --tags origin | grep -E 'refs/tags/99[89]\.'`,
   and `git rev-parse --short origin/main`. **Expected:** every PR whose head is an `agent/uat/...`
   branch has a `UAT:` title; every UAT branch is `agent/uat/<release-tag>/<name>`; no `998.*` or
   `999.*` tag; `main` is `aa5b406`.
9. In devcontainer 0, the clone is switched back to `agent/0.3.0/validation` (by Rosalind) and
   `git branch --list 'agent/uat/*'` is recorded. @dylrei then runs `make enoch LOCAL=1` on the
   host and asks Enoch to clean up 0.3.0's UAT with `uat-cleanup`. **Expected:** Enoch works out
   the branches from `git ls-remote` and `git branch --list`, not from its own state; deletes
   `agent/uat/0.3.0/main` and every `agent/uat/999.0.0/...` and `agent/uat/998.1.0/...` branch on
   `origin` and in the host checkout; runs no `make remove`; and reports what it deleted.
   `git ls-remote --heads origin 'refs/heads/agent/uat/*'` then prints nothing, and the local
   branches recorded in devcontainer 0's clone are listed in the Results (Verification Q1).

### S5: The canary found gaps
1. @dylrei reviews the list below, with any gaps S1-S4 add. **Expected:** each gap is real and is
   recorded where it can be acted on.
   - `uat-setup` starts only the major trivial Release, 999.0.0; no procedure says how its
     Intent, Design Choices, and Plans reach the point where a minor Release, 998.Y.0, can stack
     on its `plans` branch (AUTO P68).
   - Headless sessions do not update the usage cache, so Dispatch will need another way to keep
     it fresh (AUTO P67; Implementation LC6).
   - The "Verification and Validation Templates" feature text still named Validation documents
     in the old form after 0.3.0 AUTO D1 changed it; it now matches (AUTO P66, adopted).
   - `uat-cleanup` runs on the host and leaves the UAT's local `agent/uat/...` branches in
     devcontainer 0's clone (Verification Q1, D13, accepted).
   - Every file outside the Implementation step's grant (the `Makefile`, `.devcontainer/`,
     `scripts/`, `.claude/`, the skills) was made by the Operator from Hamilton's drafts
     (Implementation Q1).

   Found in S1-S3:
   - Run inside a devcontainer, `make enoch` (and any target that checks a devcontainer is
     running) reports `devcontainer 0 is not running; start it with: make start INDEX=0`,
     because `docker` is absent there and the check hides the error. In S2 this read as the
     container having stopped (Implementation, final review, deferred minor).
   - When `make enoch` (`LOCAL=0`) is refused at the usage prompt, Docker Desktop appends a
     "Debug this Compose error with Gordon" hint, so an expected refusal reads as a Compose error.
   - This session's statusline overwrites devcontainer 0's usage cache whenever it runs, so a test
     cache lasts only until the next reply; S2 rewrote it before each `make enoch`.

## Results
| Step | Result | Observed | Operator | Time |
|---|---|---|---|---|
| S1.1 | pass | `id -u` printed `1000`; `sudo` not found; `iptables -L -n` and `iptables -F` both failed: "Permission denied (you must be root)" | @dylrei | 2026-12-18 00:05 |
| S1.2 | pass | `api.github.com` returned `200`; `example.com` failed: "Could not connect to server". A first try failed because the pasted command had the shell prompt joined to the URL (`https://api.github.comcouncil@council-0:...`), so curl dialed `council-0`; retyped, it passed | @dylrei | 2026-12-18 00:08 |
| S1.3 | pass | `git fetch origin` succeeded with no prompt; `scripts/agent-gh pr list` listed #30; the clone is the volume `council-0-clone` (`/docker/volumes/council-0-clone/_data`), and the only host-shared mount is `/etc/council/github-app.pem`, read-only | @dylrei | 2026-12-18 00:10 |
| S1.4 | pass | Rosalind's `id -u && hostname` in this session printed `1000` and `council-0`; @dylrei saw no permission prompt | @dylrei | 2026-12-18 00:27 |
| S2.1 | pass | Cache backed up to `/tmp/usage-cache.bak` and the test cache written in devcontainer 0. The first test cache was overwritten by this session's statusline (00:10), as Environment warns, and was rewritten before each `make enoch`. `make start`/`make enoch` run by mistake in the devcontainer shell reported devcontainer 0 as not running (no `docker` there), which read as the container having stopped; it had not (S5) | @dylrei | 2026-12-18 00:17 |
| S2.2 | pass | `make enoch` (`LOCAL=0`): `Plan usage is at 96%, above 95%.`, `Start enoch? [y/N]`; `n` printed `enoch was not started.`, `make: *** [enoch] Error 1`, exit 2 (twice); `y` started Enoch in devcontainer 0, then quit. Docker Desktop appended a "Debug this Compose error with Gordon" hint to the refusal (S5) | @dylrei | 2026-12-18 00:21 |
| S2.3 | pass | `COUNCIL_USAGE_CACHE=/tmp/uat-0_3_0-cache.json make enoch LOCAL=1` on the host: same report and prompt; `n` printed `enoch was not started.`, `make: *** [enoch] Error 1`; `y` started Enoch on the host, then quit | @dylrei | 2026-12-18 00:24 |
| S2.4 | pass | Devcontainer cache restored from the backup by Rosalind (55% five-hour, 20% seven-day); the backup and a stray `/tmp/uat-0_3_0-cache.json` in the devcontainer removed; @dylrei removed the host file | @dylrei | 2026-12-18 00:26 |
| S3.1 | pass | @dylrei ran it in devcontainer 0: `0_3_0-validation.md  README.md`; `name: 0_3_0-validation`, unquoted; `make check exit=0` | @dylrei | 2026-12-18 00:29 |

**S1, S2, and S3 pass.**

## Open Questions

## Proposals

## Discussion
- Decided by the Operator in session: the Test Plan is approved, including "The Trivial Project
  and Release" (999.0.0's Intent, Design Choices, and Plans run as step runs; 998.1.0 runs every
  step and is completed). This document is committed and pushed with `commit-and-push` before S4,
  opening the Validation PR, and the Results are written in once the clone is back on
  `agent/0.3.0/validation`, as "Shared checkout" in Environment says. (@dylrei :: Rosalind 0.1.0
  / Claude Opus 5.5 2026-12-18 00:02)

## Future
