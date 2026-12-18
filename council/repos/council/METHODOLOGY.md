---
name: methodology
description: Under active development - read for purpose of discussion and refinement only
status: REVIEW
---

## Overview / Intent
Council Methodology establishes a high-level process for software development with the intention of:
 - Facilitating and tracking human intentions, decisions, and design choices
 - Facilitating and tracking operator-agent interactions 
 - Structuring development into key phases that map well to formal design control in order to:
   - Maintain "just enough" design history to facilitate future establishment of formal design control
   - Leveraging the benefits of a more formal design process, including:
     - Design reviews at earlier stages (reviews focused on *what* not *how*)
     - Promote transparency and auditability to build trust with stakeholders and users
   - Future Goal: use/enforce formal design control
   - Future Goal: facilitate retrospective design control

## Key Development Phases

Council Methodology uses a "Stair-Step Cycle" workflow

### Stair-Step Cycle diagram

```mermaid
block-beta
    columns 7
    R1["Projects\nReleases\nUse Cases"] space space space space space space 
    space S1["Intent"] space space space RV["REVIEW"] space
    space space S2["Design Choices"] space space space space
    space space space S3["Plans &\nSchedules"] space space space
    space space space space S4["Requirements &\nTests"] space space
    space space VER["VERIFICATION"] space space S5["Implementation"] space
    VAL["VALIDATION"] space space space space space S6["Release Candidate"]

    R1 --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    RV -.-> S1
    RV -.-> S2
    RV -.-> S3
    RV -.-> S4
    RV -.-> S5
    RV -.-> S6
    S5 --> VER
    VER --> S2
    S6 --> VAL
    VAL --> R1

    classDef source fill:#fff,stroke:#00A,color:#00A
    classDef stage fill:#eee,stroke:#000
    classDef check fill:#fff,stroke:#A00,font-weight:bold,color:#A00
    class S1,S2,S3,S4,S5,S6 stage
    class RV,VER,VAL check
    class R1 source
```

#### Attribution Note

This workflow/diagram is inspired by the classic "Waterfall" diagram promulgated by FDA and 
other regulatory bodies for software built with design control. It builds on the key ideas of incorporating reviews into key steps and conducting two phases of formal post-build review: Verification and Validation. 

### Projects, Use Cases, Releases

This step accumulates our design inputs (e.g., user feedback, stakeholder input, bug reports) and our feature "backlog". Not all work that is collected will enter the build process, but all work that enters the build process begins here. Materials in this stage are refined by Council Operators with the Council Agent that holds the Author Role for Projects & Releases (`ROLES.md`); other Council Agents review them only when a Council Operator asks.

#### Projects

Projects are formal descriptions of ongoing workstreams that typically relate to a component, feature set or subsystem (e.g., "Client Ordering API"). Project files provide context to work that enters the build process (steps shaded in gray)

Projects can overlap. Where they do, the Project that owns each shared responsibility is recorded once, in `council/projects/BOUNDARIES.md`, which also says how Council Agents apply those boundaries.

#### Use Cases

Use Cases capture/describe an interaction or usage pattern that requires specific testing and support. They live as sections of Project documents in `council/projects/` (e.g. "Use Case: Incorporating Upstream Changes" in `council-automation.md`), not in a folder of their own.

#### Releases

Releases are artifacts that structure and track released versions from planning to tagging and generation of artifacts.

### Intent

This step consists of a human user describing/specifying how a Project will be advanced in a specific Release. 

### Design Choices

This step consists of Council Agent(s) and Council Operator(s) discussing and memorializing key decisions. 

### Plans & Schedules

This step consists of Council Agent(s) and Council Operator(s) parceling work into tranches, estimating resources required and prioritizing/sequencing work tranches.

### Requirements & Tests

This step consists of Council Agent(s) generating Requirements and automated (unit) Tests and Council Operator(s) reviewing them. Tests and Requirements establish our "definition of done" for the Implementation step.

### Implementation

This step consists of Council Agent(s) generating code and reviewing whether tests pass. Council Operators review PRs and MAY dictate different implementation choices. Review consists of tests passing and codeowner approval.

### Release Candidate

This step consists of gathering release-related work into an integrated candidate for testing. Review consists of establishing whether all release-related work has been merged.

### Review

Review is not a separate step, but rather a process for establishing consensus that work is "good enough" to move to the next phase. It integrates the feedback and opinions of Council Operators and Council Agents.

### Verification

This step evaluates if the Implementation conforms with the Design Choices. It also evaluates whether the Release meets its Completion Criteria. Each Council Agent with the Review Role for the step makes both assessments on its own (`verify-design-choices` skill) and records each nonconformance, and each Completion Criterion not met, as an Open Question in the Verification document for that Implementation. Council Operators resolve those questions: they accept a nonconformance, send work back to Implementation, or revise Design Choices and/or Plan new work. When no Verification document for the Release has an Open Question, the work is committed and pushed and awaits codeowner approval.

### Validation

This step evaluates if the Release Candidate fulfills the goals established by the Release, and (to some extent) if those goals were usefully defined. Validation MAY take one or more of several forms, including:

- Automated integration testing
- User Acceptance Testing
- A/B Testing
- Concordance Study
- Formal process validation

Validation is strictly practical testing of the Release Candidate. The Validation mode is set in the Release document's "Validation" section. If the Release names none, the mode is User Acceptance Testing (UAT). In UAT, the Council Agent with the Author Role for the step writes a Test Plan, Environment, and Script into the Validation document, walks a Council Operator through the Script, and records the Results (`user-acceptance-testing` skill). The work is committed and pushed when the test has passed and `make check` passes.

If features unrelated to the Release's Completion Criteria are added after a Validation has passed, a Council Operator MAY waive further Validation testing. The waiver names the added features and the Operator, and is recorded in the Validation document. Without a waiver, the Validation is performed again on the Release Candidate that includes the added features.

Structure and thresholds of Validation Testing are established by the Release document

## Mechanics

Practical details are (will soon be) defined in `FRAMEWORK.md`. 

All paths in this section are relative to `council/artifacts/`, unless stated otherwise.

All documents described in this section will be available for Council Agent annotation (subject to agent role) and will therefore contain all headings relevant to that purpose, *in addition* to any sections described below.

For all documents in this section, "Accepted" means committed and pushed to a PR that is approved by a codeowner.

### Numbered Items

Design Choices (`D`), tickets in Plans (`T`), Requirements (`R`), and live checks (`LC`) are numbered within each Release, so the same number can appear in more than one Release. A reference to another Release's item MUST name that Release, e.g. "0.3.0 AUTO R22".

### Step Boundaries

Steps generally add step-specific artifacts to step-specific git branches. The creation, review, and revision of these materials is driven by CI events, such as GitHub Actions. `ROLES.md` MUST designate Agents and/or Operators to perform the Author, Review, and Approver roles for each step. An agent's role on a document is its role for that document's step, unless the document is owned (`ROLES.md`, "Owned Files"). The Approver is an Operator, whose codeowner approval of the step's PR Accepts its documents.

### Council Interactions

Council Interactions are any interaction between Operator(s) and Agent(s) that exist to raise/answer questions, propose/adopt changes, and accept/reject work product. Council Interactions take three general forms:

- A CLI session initiated by a single Council Operator with a single Council Agent
- A comment thread on a pull request that involves one or more Operator(s) and one or more Agent(s)
- A chat thread in an app such as Slack that might be a DM (1:1) or channel (M:M) conversation

Although the different forms of Council Interactions use different platforms and can be triggered by different events, each follows the same general principles regarding rules, behaviors and practices (e.g., annotation). An agent with a role on a document functions within that role regardless of whether the interaction takes place on a CLI, a chat app, or in a pull request.

### Projects, Use Cases, Releases

Primarily owned by Council Operators, and refined with the Council Agent that holds the Author Role for Projects & Releases (`ROLES.md`). Project documents live in `council/projects/`, and Use Cases are sections of them.

### Tasks

Tasks assign work to a Council Agent and record its progress. Open Tasks are kept in a database, not in git, and are reached only through the `council-task` command. Completed Tasks are committed to the repository as records, once each, in `000_tasks/<author-name>/`. Tasks follow the rules in "Agent Tasking" in `council/projects/council-automation.md`. Release 0.4.0 builds the database and `council-task`; until then, there are no Tasks.

### Release

A Release document exists to establish the scope and goals of a new version and to summarize progress made.

Release documents are created by a Council Operator (or a Council Agent acting at Operator request).

A Release is planned in `council/releases/`. To start work on it, a Council Operator copies the plan to `010_releases/`. While the Release is in progress, updates are made to that copy, not to the plan, and the plan's status is WIP. When the Release is completed, the finalized information is stored in the original document in `council/releases/`, which then serves as the record of the Release rather than a plan, and its status is RELEASED.

Each Release will contain three sections at the top:

- Goals
- Included Work
- Completion Criteria (Definition of "Done")

Filling in and maintaining these sections is primarily the responsibility of Council Operator(s) but a Council Agent with the Author or Review Role MAY assist, as configured and/or requested.

Release documents contain several blank sections when created, which will hold summaries of subsequent work as it is performed. These sections are primarily filled in and maintained by Council Agents as work progresses.

- Intent
- Design Choices
- Plans
- Requirements
- Implementation
- Verification (at minimum, records the successful completion of Verification)
- Release Candidate
- Validation
- Release Approval

The `status` workflow for a Release is DRAFT -> REVIEW -> WIP -> TESTING -> RELEASED. 

Operators manage status changes to/among DRAFT and REVIEW statuses. Agents manage status changes to/among WIP, TESTING and RELEASED. DRAFT and REVIEW statuses are set by Operator at their option. WIP status is set by Enoch when a Council Operator finalizes the Release, before the Intent step, TESTING status is set by a Council Agent after Verification step is completed, RELEASED status is set on the Release Branch by the completion (`make complete-release`), before the Release Branch's PR is approved. The approval is what makes it count: until a codeowner approves that PR on the completion commit, the Release is not completed, and nothing is tagged on `origin` or merged (`completing-a-release` skill).

With regard to annotation, WIP and TESTING have the same meaning as REVIEW; RELEASED has the same meaning as ACTIVE. In the future, these statuses might gain additional meaning, but for now, regard them primarily as labels. 

Acceptance of a Release prompts creation of a Release Branch - a branch off `main` (or stacked 
on the previous release's `rc` branch, or, for a minor Release, on its major release's `plans` 
branch, as below) with a name in the form `agent/<release-tag>/rc`. 
This branch creates the basis for a "stack" of branches, with each branch on the list branching from the branch immediately above it:

- `agent/<release-tag>/rc`
- `agent/<release-tag>/intent`
- `agent/<release-tag>/design_choices`
- `agent/<release-tag>/plans`
- `agent/<release-tag>/requirements`
- `agent/<release-tag>/implementation`
- `agent/<release-tag>/verification`
- `agent/<release-tag>/validation`

From Design Choices on, each step branch is created by the Council Agent that holds the Author 
Role for that step, once the step above it is Accepted (`start-step` skill). The `rc` and 
`intent` branches are created by Enoch when a Council Operator finalizes the Release and copies 
its plan to `010_releases/`: Enoch sets the Release to `WIP`, creates `agent/<release-tag>/rc` 
from its base (`main`, or, for a minor Release, its major release's `plans` branch), commits the 
plan and working copy there, opens the Release Branch's PR into that base, and creates 
`agent/<release-tag>/intent` from the Release Branch.

For a major release (X.0.0) decomposed into minor releases (see "Plans and Schedules"), every minor Release's `rc` branch stacks on the major release's `plans` branch, created from it once the previous minor Release is completed, so that it holds every earlier minor Release. A completed minor Release's Release Branch merges back into the major release's `plans` branch, not into `main`. The major release's `verification` branch stacks on `plans` after its last minor Release is completed. The major release stays WIP until its last minor Release is completed; only then is it Verified, Validated, and tagged.

Before a Release is completed, each step branch is merged into its parent in stack order, from `validation` up to the Release Branch, and the completion runs on the Release Branch (METHOD Design Choices D6, Release 0.1.0).

These branches are "stacked" with the intention that branches for "later" steps in the process will be able to pull in changes from the previous process without requiring the prior work be merged. This stacking strategy allows us to easily separate work by phases and assign phase-based roles.

Prototype branches sit outside the stack. A prototype built during the Design Choices step branches from `agent/<release-tag>/design_choices` and is named `agent/<release-tag>/prototype-<slug>`. It is never merged into a step branch. The Design Choices document points to the prototype branch and records what the prototype settled. For role purposes, a prototype branch is part of the Design Choices step.

### Intent

An Intent document exists to capture/describe human intent and goals in plain language that users and stakeholders can understand. Intent SHOULD use plain language and focus on outcomes, goals, and logic, not implementation choices.

Intent documents are created by a Council Operator (or a Council Agent acting at Operator request). 

Intent documents are added to `020_intent/` in the `agent/<release-tag>/intent` branch.

There MUST be one Intent document per Project per Release before work on that Project's goals for the Release begins. Every Release, major or minor, MUST have its own document for each Project and each step it runs; a Release MUST NOT use another Release's document in place of its own. A document MAY refer to an Accepted document of an earlier or enclosing Release (e.g. a minor Release's Intent referring to its major release's) for whatever does not change, and MAY consist of little more than that reference, but it MUST record that the reference was evaluated and why it still holds.

The `status` workflow for Intent (and all following steps) is DRAFT -> REVIEW -> WIP -> COMPLETED. 

DRAFT and REVIEW statuses are set by Operator and WIP status is set by a Council Agent when the document is Accepted. COMPLETED is set by the completion, in the same commit that sets the Release to RELEASED, and counts from the same approval.

When a Council Operator decides that scope added to a Release is new work to be integrated with existing Release-related work, the Operator (or Enoch, at the Operator's request) sets the Release document to a status other than WIP or TESTING (e.g. REVIEW). Enoch then sets every existing step document of that Release from WIP to REVIEW: all existing Release work is no longer approved. No special process is needed to integrate the new work: reviews are conducted again as the most-upstream scope passes into each step, integrating with (and updating) everything that came before. Downstream work does not advance until every step document upstream of it is WIP again. The Release returns to WIP the usual way.

When changes to a step's work are requested on the Release Branch's PR, after the completion has run, Enoch sets that step's documents and those of every step after it from WIP to REVIEW, once the completion commit has been reverted (`completing-a-release` skill, "Refusal or Requested Changes"). Those steps then run again, and their documents return to WIP the usual way.

With regard to annotation, WIP and COMPLETED step documents are treated as ACTIVE (`council-annotation`). In the future, statuses might gain additional meaning, but for now, regard them primarily as labels. 

### Design Choices

A Design Choices document exists to propose, discuss, refine, and memorialize key design choices required to fulfill the Intent expressed for the indicated Project in the indicated Release.

Design Choices documents are created by a Council Agent during the Design Choices step. There MUST be one Design Choices document for each Accepted Intent document. Design Choices documents MUST refer to the same Project and Release specified in the associated Intent document.

Design Choices are added to `030_design_choices/` in the `agent/<release-tag>/design_choices` branch.

### Plans and Schedules

A Plans document exists to propose, discuss, refine, and memorialize plans, schedules, work decomposition, resourcing, and prioritization related to implementing the Design Choices expressed for the indicated Project in the indicated Release.

Plans documents are created by a Council Agent during the Plans and Schedules step. There MUST be one Plans document for each Accepted Design Choices document. Plans documents MUST refer to the same Project and Release specified in the associated Design Choices document.

Plans are added to `040_plans/` in the `agent/<release-tag>/plans` branch.

When a Release is a major release (X.0.0), Intent and Design Choices are done for the whole Release, and its Plans step decomposes the work into an ordered list of minor (X.Y.0) Releases, to be built and released in sequence. The Plans document orders them so that each minor Release's features are available to build and test the later ones ("dogbowl" sequencing), and records the reason for the order. Enoch proposes a Release document in `council/releases/` for each minor Release and creates them at an Operator's request. Each minor Release then runs every step.

### Requirements and Tests

A Requirements document exists to propose, discuss, refine, and memorialize requirements related to the Design Choices and Plans for the indicated Project in the indicated Release.

Requirements documents are created by a Council Agent during the Requirements and Tests step. There MUST be one Requirements document for each Accepted Plans document. Requirements documents MUST refer to the same Project and Release specified in the associated Plans document.

Requirements are added to `050_requirements/` in the `agent/<release-tag>/requirements` branch.

Tests live in the code repository, in `src/council_monorepo/tests/<project-code>/` (the Project's `code` in lower case). Each requirement has a pytest test named after it, marked `xfail(strict=True)` until the Implementation step makes it pass and removes the marker. Behaviour a test cannot show gets a live check, performed by a Council Operator and recorded in the Requirements document. The Implementation document's "Requirements Coverage" section maps each requirement to its tests and live checks.

### Implementation

An Implementation document exists to propose, discuss, refine, and memorialize implementation activities and choices necessary to fulfill the Requirements expressed for the indicated Project in the indicated Release.

Implementation documents are created by a Council Agent during the Implementation step. There MUST be one Implementation document for each Accepted Requirements document. Implementation documents MUST refer to the same Project and Release specified in the associated Requirements document.

Implementations are added to `060_implementation/` in the `agent/<release-tag>/implementation` branch.

When the Implementation step's acceptance PR is Approved, the Council Agent that holds the Author Role for the step checks that every feature of the Release, including features added or dropped during development, has been implemented (`make-release` skill). If so, it tags the approved commit as a release candidate, `<release-tag>-rc.<serial>`.

### Verification

A Verification document exists to propose, discuss, refine, plan, and memorialize verification activities and choices necessary to establish the Implementation fulfills the Design Choices for the indicated Project in the indicated Release.

Verification documents are created by a Council Agent during the Verification step. There MUST be one Verification document for each Accepted Implementation document. Verification documents MUST refer to the same Project and Release specified in the associated Implementation document.

Each Verification document has a "Conformance" section, with one row per Design Choice and reviewer, and a "Completion Criteria" section, with one row per Completion Criterion and reviewer.

Verifications are added to `090_verification/` in the `agent/<release-tag>/verification` branch.

### Validation

A Validation document exists to propose, discuss, refine, plan, and memorialize validation activities and choices necessary to establish the Release Candidate fulfills the goals of the indicated Release and meets other pre-release criteria (e.g., user acceptance).

Validation documents are created by a Council Agent during the Validation step. There MUST be one Validation document per Release document with a TESTING status. 

Validations are added to `100_validation/` in the `agent/<release-tag>/validation` branch.

## Open Questions

## Proposals

## Discussion
- Resolved by content update. The frontmatter `description` (line 3) says to ignore this file until 
  it contains non-annotation headers. Until then, agents skip it: being empty does not make it 
  "missing" under `COUNCIL.md`, and no other file stands in for it. (Q1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:41)
- Adopted. "Projects" (line 74) now points to `council/projects/BOUNDARIES.md` as the single record 
  of Project boundaries and of how agents apply them. If Projects move (Q10), the path changes. 
  (P1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 09:56)
- Resolved by content update. The list of Release sections (lines 172-179) now ends with 
  Validation, after Release Candidate. That section holds the Validation structure and thresholds 
  that line 126 says the Release document sets. (Q11, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 10:16)
- Partly resolved by content update. Every branch name now uses `<release-tag>` (lines 188-263), 
  matching the release template's `tag`. The tag's exact form, which branch holds the Release 
  document, and the base of a stacked release remain in Q9. (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 10:18)
- Partly resolved by the Operator in session. (1) No rule is added for which branch holds the 
  Release document before `rc` exists. (2) "Stacked on the main branch of the previous release" 
  (lines 187-188) means the previous release's `rc` branch. The tag's form remains in Q9. 
  (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 10:24)
- Resolved by the Operator in session: `<release-tag>` is used exactly as entered, with no fixed 
  form. A semantic version already makes a valid branch name and contains no "/", which keeps 
  `agent/<release-tag>/<step>` unambiguous. Line 188 now says "stacked on the previous release's 
  `rc` branch", per the earlier answer. (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 10:26)
- Adopted, with the Operator's addition that a prototype branch is part of the Design Choices 
  step for role purposes. Line 201 now says prototype branches (`agent/<release-tag>/prototype-<slug>`) 
  branch from the Design Choices branch, sit outside the stack, are never merged into a step branch, 
  and are pointed to from the Design Choices document. (P2, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 11:53)
- Resolved by the Operator in session. Projects live only in `council/projects/`. Releases are 
  planned in `council/releases/`; to start work, an Operator copies the plan to 
  `council/artifacts/010_releases/`, and updates go to that copy until the Release is completed. 
  The finalized information is then stored in the original in `council/releases/`, which becomes 
  the record of the Release rather than a plan. Updating the text is P3; where Use Cases live moved 
  to Q12. (Q10, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:03)
- Adopted, with the Operator's addition of the plan's status: WIP while work is under way, RELEASED 
  once it becomes the record (line 162). Line 132 now says paths are relative to 
  `council/artifacts/` unless stated otherwise, and line 154 says Project documents live in 
  `council/projects/`. The Operator will remove `council/artifacts/010_releases/.template.md`. 
  (P3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:06)
- Resolved by content update in `FRAMEWORK.md` (P8). "Status" there lists allowed statuses by 
  document type: Releases and step documents use the workflows in this file, and all other Council 
  files keep `DRAFT`, `REVIEW`, `ACTIVE`, and `AGENT-IGNORE`. `AGENT-IGNORE` is allowed for every 
  document type. (Q4, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:12)
- Adopted. The branch stack (lines 191-198) now ends with `agent/<release-tag>/verification` and 
  `agent/<release-tag>/validation` instead of the shared `v_and_v` branch, and Verification and 
  Validation documents are added in their own branches (lines 258 and 266). (P4, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:49)
- Adopted, with the Operator's addition of a Verification section. Releases now have three top 
  sections, adding "Completion Criteria (Definition of "Done")" (line 168); Verification also 
  checks the Release against its Completion Criteria (line 114); and the Release's blank sections 
  include Verification, which at minimum records its successful completion (line 179). 
  (P5, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 14:02)
- Resolved by content update in `FRAMEWORK.md` (P9). "Status" there says an agent that creates a
  file requiring a `status` MUST set `status: REVIEW`, so agent-created Design Choices through
  Validation documents start at `REVIEW`. (Q5, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus
  5.5 2026-12-14 10:45)
- Adopted. Lines 202-204 say that from Design Choices on, each step branch is created by the
  step's Author once the step above it is Accepted (`start-step` skill), and that a Council
  Operator creates the `rc` and `intent` branches. (P6, @dylrei :: Jefferson 0.1.0 (@dylrei) /
  Claude Opus 5.5 2026-12-14 11:15)
- Resolved by the Operator in session: Verification keeps checking whether the Release meets its
  Completion Criteria, and Validation is strictly practical testing. P10 was adopted with that
  change. (Q15, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:44)
- Adopted, with the Operator's change from Q15. "Verification" (line 114) says each Review Role
  agent assesses conformance with the Design Choices and the Completion Criteria on its own
  (`verify-design-choices`), records each failure as an Open Question in the Verification
  document, Operators resolve them, and the work is committed, pushed and awaits codeowner
  approval when none remain. Under "Mechanics", Verification documents have "Conformance" and
  "Completion Criteria" sections. (P10, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:44)
- Adopted. "Validation" (line 126) says Validation is strictly practical testing, the mode comes
  from the Release's "Validation" section and defaults to UAT, and in UAT the Validation Author
  writes and walks an Operator through the test (`user-acceptance-testing`), committing and pushing
  when it has passed and `make check` passes. (P11, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:44)
- Adopted. Under "Mechanics" → "Implementation", when the Implementation PR is Approved, the
  step's Author runs `make-release` and, if every feature has been implemented, tags the approved
  commit `<release-tag>-rc.<serial>`. (P12, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:57)
- Updated at the Operator's request in session. "Validation" (line 128) now says that when
  features unrelated to the Completion Criteria are added after a Validation has passed, an
  Operator MAY waive further Validation testing, recorded in the Validation document; otherwise
  Validation is performed again. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 09:19)
- Adopted P13 in `council/projects/council-automation.md`. Line 190 now says Enoch sets a Release
  to `WIP` when a Council Operator finalizes it, before the Intent step, instead of a Council Agent
  setting it when Design Choices starts. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15
  13:53)
- Adopted P8 in `council/projects/council-automation.md`. Step documents now follow DRAFT -> REVIEW
  -> WIP -> COMPLETED (line 225), with WIP set when a document is Accepted. A new paragraph says
  that when an Operator marks new work by setting the Release to a status other than WIP or
  TESTING, Enoch sets every existing step document of the Release to REVIEW, reviews are conducted
  again as the most-upstream scope reaches each step, and downstream work waits until everything
  upstream of it is WIP again. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:17)
- Adopted P24 and P25 in `council/projects/council-automation.md`. "Plans and Schedules" now
  decomposes a major release into ordered minor Releases, sequenced so earlier features help build
  and test later ones, with Release documents Enoch proposes and creates at an Operator's request;
  "Intent" lets a minor Release incorporate the major release's Intent and Design Choices; and the
  Release Branch rules stack minor Releases' `rc` branches and keep the major release WIP until its
  last minor Release is completed. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:26)
- Resolved by content update. Adopting P8 in `council/projects/council-automation.md`, the new
  paragraph under "Intent" says that when an Operator marks new work by setting the Release to a
  status other than WIP or TESTING, Enoch sets every existing step document of the Release from WIP
  (formerly ACTIVE) back to REVIEW for revision; no new document is created. (Q6, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 15:27)
- Resolved by content update, as the Operator agreed in session. Under the Release Branch list, a
  new paragraph says each step branch is merged into its parent in stack order, up to the Release
  Branch, before the Release is completed, which runs on the Release Branch (METHOD D6). Enoch
  merges approved PRs (`council/ROLES.md`, "Enoch Roles"). (Q7, @dylrei :: Jefferson 0.1.0 / Claude
  Opus 5.5 2026-12-15 16:08)
- Resolved by content update, as the Operator agreed in session. A document is Accepted on
  approval, not merge: line 140 says "Accepted" means pushed to a PR approved by a codeowner, and
  the step's Author sets `WIP` when its watch sees the approval (`commit-and-push`). Each step's PR
  targets its parent branch (`commit-and-push`). (Q8, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:08)
- Resolved, as the Operator agreed in session: METHOD Design Choices D2 (Release 0.1.0) settled
  that the agent that obtains the Operator's Confirmation runs the completion, including the
  write-back to `council/releases/`, under a grant the Operator adds to `council/ROLES.md`. (Q14,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:08)
- Resolved by content update, as the Operator agreed in session. "Step Boundaries" (line 144) now
  says an agent's role on a document is its role for that document's step unless the document is
  owned, and that the Approver is an Operator whose codeowner approval of the step's PR Accepts its
  documents (see `ROLES.md`). "Reviewer" is now "Review Role" in lines 144, 158, and 174. (Q3,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:11)
- Adopted. Line 68 now says Projects & Releases materials are refined by Operators with the agent
  that holds the Author Role for Projects & Releases, other agents reviewing them only when an
  Operator asks; line 158 says the same. (P13, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:20)
- Resolved by adopting P13: the two lines no longer conflict. The agent named as Author for
  Projects & Releases in `council/ROLES.md` (Enoch) refines them with Operators, and other agents
  review them only on request. (Q2, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:20)
- Resolved by content update, as the Operator agreed in session. "Use Cases" now says Use Cases
  live as sections of Project documents in `council/projects/`, not in a folder of their own
  (`025_use_cases/` does not exist). `000_events/` became `000_tasks/`, and a new "Tasks" section
  under "Mechanics" points to it and to "Agent Tasking" in
  `council/projects/council-automation.md`. (Q12, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:25)
- Resolved by content update, as the Operator agreed in session, recording Release 0.1.0's
  practice. "Requirements and Tests" now says tests live in
  `src/council_monorepo/tests/<project-code>/`, one pytest test per requirement, marked
  `xfail(strict=True)` until Implementation makes it pass; live checks cover what tests cannot show
  and are recorded in the Requirements document; and the Implementation document's "Requirements
  Coverage" maps requirements to tests. (Q13, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:25)
- Adopted P57 in `council/projects/council-automation.md`. "Intent" (line 231) now says every
  Release, major or minor, MUST have its own document for each Project and each step it runs, and
  MUST NOT use another Release's in its place. A document MAY refer to an Accepted document of an
  earlier or enclosing Release for what does not change, and MAY be little more than that
  reference, but MUST record that the reference was evaluated and why it still holds. This
  replaces the rule that a minor Release MAY incorporate its major release's Intent and Design
  Choices documents. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-16 01:11)
- Adopted PARK P8 in `council/projects/parking-lot.md`. "Release" now says every minor Release's
  `rc` stacks on its major release's `plans` branch, created from it once the previous minor
  Release is completed, so it holds every earlier minor Release; a completed minor Release's
  Release Branch merges back into `plans`, not into `main`; and the major release's
  `verification` stacks on `plans` after its last minor Release. This replaces stacking each minor
  Release's `rc` on the previous one's and `verification` on the last one's. The Release Branch
  sentence above the stack list now names the major release's `plans` as a minor Release's base.
  (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-16 14:41)
- Adopted PARK P10 in `council/projects/parking-lot.md`, as a Process Fix. "Release" now says
  Enoch creates the `rc` and `intent` branches when a Council Operator finalizes the Release and
  copies its plan to `010_releases/`: Enoch sets the Release to `WIP`, creates the Release Branch
  from its base (`main`, or a minor Release's major `plans` branch), commits the plan and working
  copy there, opens its PR into that base, and creates `intent` from it. This replaces "created by
  a Council Operator"; no other line said an Operator creates those branches. (@dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-17 09:03)
- Adopted AUTO P74 in `council/projects/council-automation.md`, as a Process Fix. "Release" now says
  the completion sets `RELEASED` on the Release Branch before its PR is approved, and that the
  approval is what makes it count. "Intent" says the same of `COMPLETED` on step documents, which
  the same commit sets. (AUTO P74, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18 19:29)
- Adopted AUTO P77. "Tasks" now says open Tasks are kept in a database reached through
  `council-task`, and completed Tasks are committed as records, from Release 0.4.0. (AUTO P77,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18 19:29)
- Applied the Operator's answer to AUTO Q22. The new "Numbered Items" says D, T, R, and LC numbers
  are per Release, and a reference to another Release's item names that Release. (AUTO Q22, @dylrei
  :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-18 19:29)
- Agreed by the Operator in session. "Intent" now says Enoch also sets step documents from `WIP` to
  `REVIEW` when changes to a step's work are requested on the Release Branch's PR: that step's
  documents and those of every later step. (AUTO P74, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-18 19:48)

## Future

