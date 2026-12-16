---
name: parking-lot
code: PARK
owner: enoch
status: DRAFT
description: >-
  Define and park scope that is not yet ready to be incorporated into other Projects
---
# Parking Lot

## Overview
Defines and parks scope that the Council is not ready to incorporate yet. Scope parked here is 
defined well enough to be picked up later, but is not planned into a Release while it stays 
here.

## Features Needed
### Workflow Streamlining
#### Core Principles
 - End-of-step work should take place **before** a PR approval, not after it
 - End-of-step work should be done by the Author of the step, not Enoch

#### High-Level Sequence
 - Core Step work completed and reviewed (e.g., questions asked and resolved, step documents 
   filled in)
 - Operator signals acceptance of work
 - Author considers step "completed" but takes no git actions
 - Author marks step document WIP
 - Author updates Project document with records of step activity
 - Future: Author creates Task for Enoch stating that step X for Release Y has been completed
 - Author runs commit-and-push

#### Changes Required


## Features In Progress

## Features Built

## Open Questions

## Proposals
- **P1** (Restated from AUTO P63, Workflow Streamlining.) Record acceptance with a local commit, 
  not a push. Today the step's Author sets the step's documents to `WIP` and pushes, and Enoch 
  commits its summary on the approved step's branch; either push adds a commit to the approved 
  PR, which can dismiss the approval it records. Instead, the approved step's branch on origin 
  stays at the approved commit, and the `WIP` commit stays local until the next step's branch 
  carries it to origin. That local commit is the signal that the next step may start. Changes:
  1. `METHODOLOGY.md`, "Intent" (line 235): "WIP status is set by a Council Agent when the 
     document is Accepted, in a commit on the step's branch that is not pushed to that branch: 
     the step's branch on origin stays at the approved commit, and the commit reaches origin on 
     the next step's branch, which is created from it. That local commit is the signal that the 
     next step may start."
  2. AUTO "Approving a Step": the Author's session sets `WIP` and commits without pushing; Enoch 
     commits its working-copy summary on the approved step's branch, also without pushing, then 
     creates the next step's branch from the local approved step's branch and pushes only the new 
     branch. The Author's `WIP` commit and Enoch's summary then appear in the next step's PR, not 
     the approved one. After a major release's Plans, the first minor Release's `rc` is created 
     from the local `plans` branch in the same way.
  3. `start-step`: the precondition "the parent step's documents are `WIP`" becomes "the local 
     parent branch is ahead of `origin/<parent>` only by a commit that sets the parent step's 
     documents to `WIP` (and, once Enoch writes summaries, its summary commit), and 
     `origin/<parent>` is the commit the codeowner approved". Step 2 creates the branch from the 
     local parent: `git switch -c --no-track agent/<release-tag>/<step> agent/<release-tag>/<parent>`.
  4. `commit-and-push`: an agent MUST NOT push the branch of an approved step PR. "Watching for 
     Approval", while it remains, sets `WIP` and commits without pushing.
  5. Enoch's `PROFILE.md`, "Verify Branch State": a local branch ahead of origin by exactly that 
     `WIP` commit (and summary commit) on an approved step's branch is expected, not a mismatch.
  6. AUTO "Completing a Release": the squash merges start from the local `validation` branch, so 
     Validation's `WIP` commit, which no next step carries, reaches origin with the completion.
  
  The 1.0.0 Design Choices (D9) and Plans T28 say the Author sets `WIP` "and 
  pushes". They are WIP, so no agent edits them; the Operator decides whether P1 changes that 
  work as it is built, or waits for new upstream work ("Incorporating Upstream Changes"). The 
  signal lives in one clone: a session in another clone, or after the clone is lost, sees an 
  approved PR with no `WIP` commit, and the Author's session redoes it. (Enoch 0.1.0 / Claude 
  Opus 5.5 2026-12-16 09:42)

## Discussion

## Future
