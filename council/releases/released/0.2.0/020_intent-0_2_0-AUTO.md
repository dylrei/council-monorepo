---
name: 0_2_0-AUTO
status: COMPLETED
project: AUTO
release: 0.2.0
description: >-
  Intent for AUTO in Release 0.2.0, the first minor Release of 1.0.0
---
# Intent for AUTO in 0.2.0

Release 0.2.0 is the first minor Release of 1.0.0. This document refers to the Accepted Intent 
for AUTO in 1.0.0 (`020_intent/1_0_0-AUTO.md`) for whatever does not change, and records where 
0.2.0's narrower scope calls for something different. Every Release has its own document for 
each step it runs, which MAY refer to an earlier or enclosing Release's (`METHODOLOGY.md` 
"Intent"). The 1.0.0 Intent's bullet "One Intent for the major release" is used that way: 0.2.0 
uses the 1.0.0 Intent as it is by referring to it here ("Major Release Decomposition" in 
`council/projects/council-automation.md`).

## Goals
- No new goals. 1.0.0's goals apply.
- 0.2.0 delivers one part of 1.0.0's first goal: the tooling an Operator and agents use to 
  complete a Release.
- 0.2.0 delivers one part of 1.0.0's measure of success: Release 0.1.0 completed with the new 
  tooling.
- The canary goal applies unchanged: each gap found in any step of 0.2.0 becomes a Proposal in 
  AUTO, not a work-around.

## Scope and Priorities
- **In scope:** the four AUTO features in the Release: Verification and Validation templates, 
  archiving a Release's step documents, logging tag commands instead of tagging on UAT branches, 
  and completing a Release from a separate worktree.
- **Out of scope:** every other AUTO feature in 1.0.0 (Tranches B through E of the 1.0.0 Plans), 
  plus everything 1.0.0's Intent already leaves out. Checking the tag logging on a UAT branch 
  moves to 0.3.0, which first uses UAT branches.
- **Priority:** complete 0.1.0 early, so 1.0.0's branches do not stack on an open Release. The 
  order of the work is left to the 1.0.0 Plans (Tranche A).

## Tradeoffs and Options Considered
- **Real completion, not a thrown-away test.** 0.2.0 is validated by completing the real Release 
  0.1.0 with release-candidate tooling, instead of a test that is thrown away. This uses the 
  tooling for real at once (Dogbowl), at the risk that a defect in it affects the real `0.1.0` 
  tag and `main`.
- 1.0.0's other tradeoffs (one agent session at a time, permissive containers, polling GitHub, 
  usage from a cache, UAT in this repo) do not come into play in 0.2.0 and apply unchanged.

## Hazards and Guardrails
- **One exception, for this Validation only:** 1.0.0's guardrail that a UAT never tags the repo 
  and never touches `main` does not hold for 0.2.0's Validation, which tags the real `0.1.0` and 
  merges 0.1.0 into `main`. In its place:
  - Enoch tags `0.1.0` only after @dylrei approves the release.
  - The merge into `main` waits for a codeowner's approval.
  - The completion runs in a separate worktree of 0.1.0's Release Branch, not in the checkout 
    where 0.2.0 is being worked on.
- All other 1.0.0 hazards and guardrails apply unchanged.

## Open Questions

## Proposals

## Discussion
- Resolved by the Operator in session: 0.2.0 adds no goals; it delivers the Release-completion 
  part of 1.0.0's first goal and the 0.1.0 part of its measure of success, and the canary goal 
  applies unchanged. Written into "Goals". (Q1, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 
  2026-12-16 01:03)
- Resolved by the Operator in session: in scope are the Release's four features; all other AUTO 
  features and 1.0.0's exclusions are out, and the UAT-branch tag-logging check moves to 0.3.0. 
  Written into "Scope and Priorities". (Q2, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 
  2026-12-16 01:03)
- Resolved by the Operator in session: the only priority is completing 0.1.0 early; ordering is 
  left to the 1.0.0 Plans. Written into "Scope and Priorities". (Q3, @dylrei :: Hamilton 0.1.0 / 
  Claude Opus 5.5 2026-12-16 01:03)
- Resolved by the Operator in session: the real-completion Validation is recorded as 0.2.0's 
  tradeoff, and 1.0.0's other tradeoffs apply unchanged. Written into "Tradeoffs and Options 
  Considered". (Q4, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 01:03)
- Resolved by the Operator in session: the exception to "a UAT never tags the repo and never 
  touches `main`" is named for this Validation only, with its guardrails. Written into "Hazards 
  and Guardrails". (Q5, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 01:03)
- Resolved by the Operator in session: this document exists under AUTO P56, which replaces the 
  1.0.0 Intent's "One Intent for the major release" bullet (see the opening paragraph). The 
  remaining wording in the 1.0.0 documents is P57 in `council/projects/council-automation.md`. 
  (Q6, @dylrei :: Hamilton 0.1.0 / Claude Opus 5.5 2026-12-16 01:03)
- Resolved by adopting AUTO P57. "As it is" in the 1.0.0 documents means a minor Release's own 
  documents refer to them, so P56 does not replace the 1.0.0 Intent's "One Intent for the major 
  release" bullet. The opening paragraph now says this document is the 0.2.0 Intent that refers 
  to the 1.0.0 Intent, under `METHODOLOGY.md` "Intent". (Q6, @dylrei :: Hamilton 0.1.0 / Claude 
  Opus 5.5 2026-12-16 01:14)

## Future
