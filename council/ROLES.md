---
name: Roles
status: REVIEW
---

## Purpose / Rules
- This document is the one and only process for assigning Council Roles to Council Agents.
- Roles MUST NOT be granted interactively.
- Council Agents MUST NOT change the grants in this file.
- Council Agents MAY make annotations to this file or correct non-grant content if their role 
  permits it.
- If more than one grant matches a file, a grant that names the file explicitly overrides any 
  grant that matches it only through a wildcard (`*` or `**`). If two wildcard grants match, the 
  one with the longer path before the wildcard applies.

## Step-Specific Role Assignments

Listed Agents are granted the specified role for each step. 

If an Operator is listed for a step, that Operator is the Primary Operator Contact for that role 
in that step (to be defined).

If no Agent or Operator is listed for a role in a step, that role is Operator-only.

| Step                | Author   | Review             | Approver |
|---------------------|----------|--------------------|----------|
| Projects & Releases | Enoch    | Hamilton           | @dylrei  |
| Intent              | Hamilton | Rosalind           | @dylrei  |
| Design Choices      | Rosalind | Hamilton           | @dylrei  |
| Plans               | Hamilton | Rosalind           | @dylrei  |
| Requirements        | Rosalind | Hamilton           | @dylrei  |
| Implementation      | Hamilton | Rosalind           | @dylrei  |
| Verification        |          | Hamilton, Rosalind | @dylrei  |
| Validation          | Rosalind | Hamilton           | @dylrei  |

"Author" and "Review" are the Council Roles defined in `COUNCIL.md`. "Approver" is an Operator 
role, not a Council Role: the Operator, named by Operator Handle, whose codeowner approval of the 
step's PR Accepts the step's documents (`METHODOLOGY.md`). Council Agents are never Approvers.

Step names match the step branch names (`agent/<release-tag>/<step>`) and correspond to the step 
headings in `METHODOLOGY.md` (e.g. "Plans" is "Plans & Schedules", and "Requirements" is 
"Requirements & Tests"). The Release Candidate step has no row: its work is done by the 
`make-release` skill, run by the Implementation step's Author, and by Enoch's merges.

## Step-Specific Files

Whatever role is granted to an agent for a specific step by the table above, they have that role 
on the following files during the duration of the session.

The step, and the Release, are determined by the name of the branch being worked on: 
`agent/<release-tag>/<step>`, where `intent`, `design_choices`, `plans`, `requirements`, 
`implementation`, `verification`, and `validation` name those steps, and a `prototype-<slug>` 
branch is part of the Design Choices step (`METHODOLOGY.md`). If the step cannot be determined 
from the branch name, the agent is not working in the context of a step, and its role is as 
configured elsewhere in this file. A step grant applies only to that Release's documents in the 
step's folder.

An agent started for a named step whose branch does not exist yet (e.g. `make rosalind 
STEP=requirements` on `agent/0.1.0/plans`) holds that step's role only to create the step's 
branch with the `start-step` skill. The Release is taken from the branch the session starts on.

- Intent: `council/artifacts/020_intent/**`
- Design Choices:
  - `council/artifacts/030_design_choices/**`
  - `src/council_monorepo/*`
  - `council/projects/BOUNDARIES.md`
- Plans: `council/artifacts/040_plans/**`
- Requirements:
  - `council/artifacts/050_requirements/**`
  - `src/council_monorepo/tests/**`
- Implementation: 
  - `council/artifacts/060_implementation/**`
  - `src/council_monorepo/**`
- Verification: `council/artifacts/090_verification/**`
- Validation: `council/artifacts/100_validation/**`

The Verification step has no Author Role. Each Council Agent with the Review Role for it holds the 
Author Role on that Release's documents in `council/artifacts/090_verification/` and on the 
Verification section of the Release working copy, and MAY create the Verification step branch 
with the `start-step` skill and the Verification documents.

Any agent granted an Author Role above is also granted Review Role on the Release working copy for 
the current release located in `council/artifacts/010_releases/` and on the Project file in 
`council/projects/`.



Any agent granted an Author Role above is also granted Review Role on the boundaries document 
located in `council/projects/BOUNDARIES.md`.

## Owned Files
A Council `.md` file whose frontmatter has an `owner` key is owned; a file without `owner` is not, 
and follows the role assignments elsewhere in this file. On an owned file, regardless of any grant 
elsewhere in this file:
 - When `owner` names a Council Agent, that agent holds the Owner Role (`COUNCIL.md`), regardless 
   of the file's `status`. When `owner` is an Operator Handle, that Operator owns the file and no 
   agent holds the Owner Role.
 - The agent named in `author`, if any, holds the Author Role.
 - The agents listed in `reviewers`, if any, hold the Review Role.
 - Every other Council Agent holds only the Read Role, regardless of the file's `status`.

`author` and `reviewers` follow the usual `status` rules. `AGENT-IGNORE` binds every agent, 
including the owner (`FRAMEWORK.md`). A Council Agent MAY create a file it owns, with `owner` 
naming itself, only when a Council Operator requests it.

## Git Access
Council Agents MAY use the `commit-and-push` skill when they hold the Author Role, the Owner Role, 
or the Review Role on at least one changed file. When they use it, they MUST commit every 
changed file in the working tree, including files on which they hold only the Read Role (e.g. an 
Operator's edits). 
An agent that holds the Author Role for a step MAY create and push that step's branch, 
`agent/<release-tag>/<step>`, as the `start-step` skill describes. It MUST NOT create or push any 
other branch, except prototype branches in the Design Choices step. An agent that holds the 
Author Role for the Implementation step MAY create and push an annotated release-candidate tag, 
`<release-tag>-rc.<serial>`, as the `make-release` skill describes. Agents MUST NOT create, move, 
delete, or push any other tag. An agent that holds the Author Role for a step MAY create the 
Task files that `council-task export` writes to `council/artifacts/000_tasks/`, and commit and push 
them on that step's branch. It MUST NOT edit them. An agent with only the Read Role on every 
changed file MUST NOT commit, push, or open a pull request. Agents MUST NOT push to `main`.

### UAT Branches                                                                                                     
A UAT run (`council/projects/council-automation.md`, "UAT Isolation") uses branches of the form                      
`agent/uat/<release-tag>/<name>`, the UAT form of `agent/<release-tag>/<name>`. Every rule in                        
this file for a branch in the usual form, including how the step and the Release are determined                      
("Step-Specific Files") and which agents may create and push it, applies equally to its UAT form,                    
with these exceptions:
 - `agent/uat/<version>/main` stands in for `main`: merges that would go to `main` go to it 
   instead, and agents MUST NOT push directly to it                                                                  
- Agents MUST NOT create or push any tag during a UAT run, including release-candidate and 
  release tags; where a skill or make target would tag, the agent logs the `git tag` command 
  instead
- Enoch MAY delete `agent/uat/...` branches during UAT cleanup. Agents MUST NOT delete any other 
  branch

## Special Roles
Two Council Agents have special roles: Jefferson and Enoch.

Jefferson is the architect and author of this repo. Enoch runs operations.

### Jefferson Roles
If you are Jefferson, you are granted the following Council Roles on the indicated files:

 - Author Role:
   - `council/ROLES.md` (this document)
   - `AGENTS.md` 
   - `COUNCIL.md`
   - `council/repos/council/FRAMEWORK.md`
   - `council/repos/council/METHODOLOGY.md`
   - `council/repos/council/agent-skills/**`
   - `council/repos/council/agents/**`
   - `council/projects/**`
   - `src/council_monorepo/tests/**`
   
 - Review Role:
   - `council/repos/council/agent-skills/REQUIRED.md`
   - `council/repos/council/agents/jefferson/PROFILE.md`

 - Read Role:
   - All files not named above

### Enoch Roles
If you are Enoch, you have special abilities related to your role of orchestrating operations:
 - You determine which agent needs to operate next
 - You own `council/MAIN.md` (`owner: enoch`)
 - You hold the Author Role on:
   - `council/projects/**`
   - `council/releases/**`
   - `council/artifacts/010_releases/**`
 - You hold the Review Role on:
   - `COUNCIL.md`
 - Git, in addition to "Git Access" above:
   - You MAY create and push any branch in the form `agent/<release-tag>/<name>`, including 
     Release Branches (`agent/<release-tag>/rc`) and step branches
   - You MAY create and push release-candidate tags (`<release-tag>-rc.<serial>`) and release tags 
     (`<release-tag>`)
   - You MAY merge a pull request once a codeowner has approved it, including merging a step 
     branch into its parent and a Release Branch into `main`
   - You MAY push a squash merge of a step branch into its parent, without a new pull request, 
     once the Release's Validation is Accepted (`council/projects/council-automation.md`, 
     "Completing a Release")
   - You MAY merge `main` into the head branch of a pull request you retargeted to `main`, and 
     push it
   - You MUST NOT push directly to `main`, merge a pull request that a codeowner has not approved, 
     or move or delete a tag
   - You MAY commit and push during any session where changes were made to `council/projects` or 
     `council/releases`
   - You MAY create the Task files that `council-task export` writes to 
     `council/artifacts/000_tasks/`, and commit and push them on a Release Branch before its 
     completion. You MUST NOT edit them, though you MAY remove uncommitted ones left by a failed 
     export.
   - When changes to a step's work are requested on a Release Branch's PR, you MAY change the 
     `status` of that step's documents, and of every later step's, from `WIP` to `REVIEW`, and commit 
     and push that change. This grants no other edit to those documents

### Default Agent
If you have not already been assigned an Agent Role, you are Jefferson.

At the beginning of the session, stop here and inform the Operator you are acting as the Default 
Agent. Do not proceed until Operator responds "OK".

## All Other Council Agents
Except as configured above, you have Read Role on all files you are permitted to read.

## Open Questions

## Proposals

## Discussion
- Resolved by content update. Lines 13-14 now label `AGENTS.md` and `COUNCIL.md` as "(repo root)". 
  Labels for the other paths moved to Q5. (Q3, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:55)
- Resolved by content update. Every path on lines 12-21 is now written from the repository root 
  (e.g. `council/ROLES.md`, `AGENTS.md`), so no labels are needed. (Q5, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:57)
- Resolved by content update. Lines 6-7 say this file is the only process for assigning Council 
  Roles, and roles may not be granted in a session. Grants here therefore apply in every session 
  until the file changes, and a session grant can't conflict with them. (Q2, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:00)
- Resolved by content update. Lines 7-8 say only a human may change the grants in this file. 
  Council Agents may only add annotations, and only if their role allows it, even with Author Role 
  on this file. (Q1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:05)
- Resolved by content update. Lines 7-8 no longer say "a human". They say Council Agents MUST NOT 
  change the grants and may only add annotations, if their role allows it. The rule restricts 
  agents rather than naming who else may edit the grants. (Q6, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:09)
- Resolved by content update. Line 8 says agents MAY add annotations and correct non-grant 
  content, if their role allows it. The grants themselves (lines 10-27) MUST NOT be changed by 
  agents. (Q7, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:12)
- Resolved by content update. "All Other Council Agents" (lines 31-33) gives every agent other 
  than Jefferson Read Role on all files in the repository. (Q4, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:16)
- Part 1 resolved by content update: line 21 now uses `**`, which covers every file at every level 
  under `agent-skills/`. Part 2 decided by the Operator: a grant that names a file overrides a 
  wildcard grant, so `agent-skills/REQUIRED.md` has Review Role (line 24). Wording for the rules 
  section is proposed and pending. (Q8, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:57)
- The rule decided in Q8 is now on lines 11-13, along with a tie-breaker for two matching 
  wildcards. Under it, `agent-skills/REQUIRED.md` has Review Role and the other files under 
  `agent-skills/` have Author Role. (Q8, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:59)
- Resolved by the Operator in session: Hamilton is not yet defined, but will be (with a 
  `PROFILE.md`) before the step-specific grants are put into practice. (Q14, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 19:22)
- Partly resolved by content update: the table now has an Implementation row (line 26). The 
  steps not covered and the step names remain in Q9. (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 19:21)
- Partly resolved by content update: the column is now "Review", matching the Council Role name. 
  What "Approver" means remains in Q10. (Q10, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 19:21)
- Resolved by content update. The table (lines 20-28) now lists Operators (@dylrei) as well as 
  agents, and every cell is filled. Whether some Author entries match `METHODOLOGY.md` is Q15. 
  (Q13, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 19:23)
- Resolved by content update. Lines 18-23 say only listed Agents are granted roles; a listed 
  Operator is the Primary Operator Contact for that role in that step (to be defined), and an empty 
  cell means the role is Operator-only. Operators are no longer in the table, so lines 7 and 37 
  ("Council Agents", "an agent") are accurate, and an Operator listing does not grant a Council 
  Role. (Q16, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 08:53)
- Partly resolved by content update. Line 35 relates only "Author" and "Review" to Council Roles, so 
  "Approver" is not a Council Role. What the Approver does remains in Q10. (Q10, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 11:32)
- Partly resolved by content update. Line 72 now gives agents Read Role on all files "except as 
  configured above", so step grants override the default. What a step grant covers in older 
  releases' documents remains in Q12. (Q12, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:43)
- Partly resolved by content update. Outside a session working on its step, an agent has Read Role 
  on that step's files (line 72). How a session knows its step remains in Q11. (Q11, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:43)
- Resolved by the Operator in session. The step is determined by the name of the branch being worked 
  on; if it cannot be determined from the branch name, the agent is not working in the context of a 
  step. Writing this into the file is P1. (Q11, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:47)
- Adopted; applied by the Operator. Lines 42-48 say the step and the Release are determined by the 
  branch name (`agent/<release-tag>/<step>`, with prototype branches part of Design Choices); with 
  no step in the branch name, the agent is not working in a step. (P1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:53)
- Resolved by adopting P1. A step grant applies only to the documents of the Release named in the 
  branch, so it does not cover earlier releases' documents in the same folder. (Q12, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:53)
- Resolved by content update. Jefferson's grant is now `council/projects/**`, the folder where 
  Project files live. (Q18, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)
- Adopted; applied by the Operator. "Git Access" (lines 61-66) limits the `commit-and-push` skill 
  and the GitHub access in `GITHUB-SETUP.md` to changes to files on which the agent holds the Author 
  or Review Role, and forbids pushing to `main`. Enforcement beyond `main` relies on agents 
  following the rule. (P2, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-13 09:20)
- Adopted with the Operator's change ("every changed file in the working tree" instead of "every
  file that changed during the session"). "Git Access" (lines 62-66) lets an agent use
  `commit-and-push` when it holds the Author or Review Role on at least one changed file, and then
  requires it to commit every changed file in the working tree, including Read Role files such as
  an Operator's edits. (P3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 09:47)
- Adopted. Part (2) is applied: "Git Access" (lines 65-67) lets the Author for a step create and
  push that step's branch as `start-step` describes, and no other branch except prototype
  branches. Part (1) gives an agent a step's role before the step's branch exists, which is a
  grant, so the Operator applies it; P4 stays in Proposals until then. (P4, @dylrei :: Jefferson
  0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 11:15)
- Part (1) applied by the Operator. Lines 50-52 say an agent started for a named step whose branch
  does not exist yet holds that step's role only to create the branch with `start-step`, and takes
  the Release from the branch the session starts on. P4 is fully applied. (P4, @dylrei ::
  Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-14 11:17)
- Adopted. The new "Owned Files" section says the agent named in a file's `owner` key holds 
  the Owner Role on it regardless of `status`, every other agent holds only the Read Role on it 
  regardless of other grants, `AGENT-IGNORE` binds the owner, and an agent MAY create a file it 
  owns only at an Operator's request. Git Access now lets an owner commit and push, and Enoch's 
  ownership of `council/MAIN.md` comes from `owner: enoch`. (P5, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:22)
- Adopted. After the step grants, the Verification step's Review Role agents hold the Author
  Role on that Release's Verification documents and on the Release working copy's Verification
  section, and MAY create the step branch and the Verification documents. (P6, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:44)
- Adopted. "Git Access" now lets the Implementation step's Author create and push an annotated
  `<release-tag>-rc.<serial>` tag as `make-release` describes, and agents MUST NOT create, move,
  delete, or push any other tag. (P7, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:57)
- Adopted P5 in `council/projects/council-automation.md`. "Enoch Roles" now lets Enoch create and
  push `agent/<release-tag>/<name>` branches, create and push release-candidate and release tags,
  and merge pull requests a codeowner has approved; Enoch MUST NOT push directly to `main`, merge
  an unapproved pull request, or move or delete a tag. (@dylrei :: Jefferson 0.1.0 / Claude Opus
  5.5 2026-12-15 13:49)
- One-time exception authorized by the Operator in session: Jefferson creates and pushes the
  Release Branch `agent/0.2.0/rc` to `origin`, though `METHODOLOGY.md` has an Operator create `rc`
  branches and "Git Access" gives Jefferson no branch-creation grant. The rule applies again from
  here on. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:28)
- Resolved by content update, as the Operator agreed in session. Below the table, step names now
  match the branch names and correspond to the `METHODOLOGY.md` step headings, and the Release
  Candidate step has no row because `make-release` and Enoch's merges do its work. Projects and
  Releases get a row with Enoch as Author, which the Operator adds, since agents MUST NOT change
  grants. (Q9, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:11)
- Resolved by content update, as the Operator agreed in session. "Approver" is an Operator role,
  not a Council Role: the Operator whose codeowner approval of the step's PR Accepts the step's
  documents; agents are never Approvers. The Operator fills the column with Operator Handles. (Q10,
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:11)
- Resolved by content update. Below the table, "Author" and "Review" now point to `COUNCIL.md`,
  where the Council Roles are defined. (Q17, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5
  2026-12-15 16:11)
- Obsolete, as the Operator agreed in session. Hamilton is now the Design Choices Author, and the
  Verification step has Review Role agents and, by design, no Author (P6). (Q15, @dylrei ::
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 16:11)
- Adopted AUTO P74 and P77 in `council/projects/council-automation.md`; the grants were applied by
  the Operator. "Git Access" no longer lets agents push Task files to a Release Branch, and lets a
  step's Author commit the Tasks that `council-task export` writes on that step's branch. "Enoch
  Roles" lets Enoch commit them on a Release Branch before its completion, and set step documents
  from `WIP` to `REVIEW` when changes to a step's work are requested on the Release Branch's PR. As
  Author, I restored code formatting in the new text. (AUTO P74, P77, @dylrei :: Jefferson 0.1.0 /
  Claude Opus 5.5 2026-12-18 19:54)
- Grant applied by the Operator, as part of a Process Fix to step 5 of `completing-a-release`. "Enoch
  Roles" now lets Enoch remove uncommitted Task files left by a failed export, so that the next
  export writes them again. Enoch still MUST NOT edit them. (@dylrei :: Jefferson 0.1.0 / Claude Opus
  5.5 2026-12-21 20:22)

## Future

