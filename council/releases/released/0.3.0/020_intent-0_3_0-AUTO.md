---
name: 0_3_0-AUTO
status: COMPLETED
project: AUTO
release: 0.3.0
description: >-
  Intent for AUTO in Release 0.3.0, the second minor Release of 1.0.0
---
# Intent for AUTO in 0.3.0

Release 0.3.0 is the second minor Release of 1.0.0. This document refers to the Accepted Intent 
for AUTO in 1.0.0 (`020_intent/1_0_0-AUTO.md`), and to 0.2.0's (`0_2_0-AUTO.md`) where it decides 
something 1.0.0's does not, for whatever does not change. It records where 0.3.0 departs from 
them (`METHODOLOGY.md` "Intent"; Release 0.3.0, "Included Work").

The reference was evaluated and holds: 1.0.0's Goals, Tradeoffs, and Hazards were written for all 
15 AUTO features, including the ones 0.3.0 builds, and nothing upstream has changed them since. 
The one departure is "Validation Document Names" (see "Scope and Priorities").

## Goals
- No new goals. 1.0.0's goals apply.
- 0.3.0 delivers one part of 1.0.0's first goal: agents work without permission prompts in an 
  isolated devcontainer, which speeds up every later minor Release.
- 0.3.0 delivers what 1.0.0's measure of success needs to run: the isolated staging environment 
  and the UAT procedures.
- The canary goal applies unchanged: each gap found in any step of 0.3.0 becomes a Proposal in 
  AUTO, not a work-around.

## Scope and Priorities
- **In scope:** the four AUTO items in the Release: "Devcontainer", "Usage Check" on the terminal 
  path, the procedures in "UAT Isolation", and "Validation Document Names".
- **Departure from 1.0.0's Intent:** "Validation Document Names" is not one of the 15 features 
  1.0.0's Intent puts in scope. It came from PARK and changes 0.2.0 AUTO D6. It is a consistency 
  fix that serves no 1.0.0 goal directly: Validation documents get a `name` and file name in the 
  form `<release-tag-with-underscores>-validation`, starting with 0.3.0's own, and existing 
  Validation documents keep their names.
- **Out of scope:**
  - Every other AUTO feature in 1.0.0 (Tranches C through E of the 1.0.0 Plans).
  - The Slack path of the launcher (`T23`), and the launcher for any agent other than Enoch at 
    the terminal (`make enoch`).
  - Devcontainer use cases beyond `INDEX=0`, except a staging devcontainer the UAT procedures 
    need.
  - Everything 1.0.0's Intent already leaves out.
- **Priority:** prompt-free sessions in devcontainer 0 and the UAT procedures are ready in time 
  for 0.3.0's own Validation, which is their first use. The order of the work is left to the 
  1.0.0 Plans (Tranche B).

## Tradeoffs and Options Considered
- **Validation by first use.** 0.3.0's Validation is the first run of the UAT procedures 0.3.0 
  writes, so the procedures are tested by using them for real (Dogbowl), at the risk that a 
  defect in them weakens the Validation that checks them.
- Three of 1.0.0's tradeoffs come into play in 0.3.0 and apply unchanged: permissive containers, 
  fenced in; usage from a cache; and UAT in this repo, thrown away.
- 1.0.0's other tradeoffs (one agent session at a time, polling GitHub) do not come into play in 
  0.3.0 and apply unchanged.

## Hazards and Guardrails
- **Firewall first.** The 1.0.0 Plans name as a risk that the firewall may not work under Docker 
  on the Operator's Mac. No agent session runs without permission prompts in a devcontainer until 
  that devcontainer is shown to reach only the allowlisted hosts. The host's working copy is never 
  mounted into a devcontainer.
- All of 1.0.0's other hazards and guardrails apply unchanged, including that a UAT never tags 
  the repo or touches `main`, and that UAT cleanup deletes only `agent/uat/...` branches.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: the reference to 1.0.0's Intent, and to 0.2.0's where it 
  decides something 1.0.0's does not, holds for 0.3.0 except for the departures recorded here. 
  Written into the opening paragraphs. (Q1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 
  2026-12-17 09:10)
- Resolved by the Operator in session: 0.3.0 adds no goals; it delivers prompt-free agent work in 
  an isolated devcontainer and the staging environment and UAT procedures 1.0.0's measure of 
  success needs, and the canary goal applies unchanged. Written into "Goals". (Q2, @dylrei :: 
  Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 09:10)
- Resolved by the Operator in session: "Validation Document Names" is recorded as a departure from 
  1.0.0's Intent, a consistency fix that serves no 1.0.0 goal directly. Written into "Scope and 
  Priorities". (Q3, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 09:10)
- Resolved by the Operator in session: the scope is the Release's four items, with the exclusions 
  listed. Written into "Scope and Priorities". (Q4, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 
  2026-12-17 09:10)
- Resolved by the Operator in session: the only priority is readiness for 0.3.0's own Validation; 
  the order is left to the 1.0.0 Plans (Tranche B). Written into "Scope and Priorities". (Q5, 
  @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 09:10)
- Resolved by the Operator in session: Validation by first use is 0.3.0's own tradeoff; three of 
  1.0.0's tradeoffs come into play and two do not, all unchanged. Written into "Tradeoffs and 
  Options Considered". (Q6, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 09:10)
- Resolved by the Operator in session: 0.3.0 adds the "Firewall first" guardrail, and 1.0.0's 
  other hazards and guardrails apply unchanged. Written into "Hazards and Guardrails". (Q7, 
  @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-17 09:10)

## Future
