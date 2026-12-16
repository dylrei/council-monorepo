---
name: council-methodology
code: METHOD
status: REVIEW
description: >-
  This is the project for building out features and functionality for the Council Methodology
---
# Council Methodology

## Overview

## Features Needed
### Process for Completing a Release

### Process for Approving a Step

### Archive a Release's Step Documents
`make complete-release TAG=<release-tag>`, after it sets the step documents to `COMPLETED` and 
before it commits and tags, moves each one with `git mv` from 
`council/artifacts/<step-folder>/<file>` to 
`council/releases/released/<release-tag>/<step-folder>-<file>` (e.g. 
`council/artifacts/020_intent/0_1_0-INFRA.md` → 
`council/releases/released/0.1.0/020_intent-0_1_0-INFRA.md`). The move is part of the one 
"Complete Release" commit and is restored with everything else if a later step fails. The Release 
working copy stays in `council/artifacts/010_releases/`, and the moved documents' content is not 
changed. Planned for Release 0.1.1 by the Operator, 2026-12-15.

## Features In Progress

## Features Built

## Open Questions

## Proposals
- **P1** Define templates for the remaining step documents (Design Choices, Plans, Requirements,
  Implementation, Verification, Validation), following the Intent template
  (`council/artifacts/020_intent/.template.md`): `name: <release-tag>-<project-code>`, `project:
  <project-code>` and `release: <release-tag>` in the frontmatter, the project and release in the
  title, then step-specific sections and the Annotation Sections. Needed before step documents can
  be created by script (P3 in `council-framework.md`). Narrowed 2026-12-11 14:31: the Intent
  template now exists and settles how a document refers to its Project and Release. (Jefferson 0.1.0
  (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)
- **P2** Define the events that trigger the statuses agents set (`WIP`, `TESTING`, `RELEASED` for
  Releases; `ACTIVE`, `COMPLETED` for step documents), e.g. a step's PR being merged sets its
  documents to `ACTIVE`. Part of the "Process for Approving a Step" feature; once defined, the
  transitions can be automated. (Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)
- **P3** Define the "Process for Completing a Release" so it can be automated: storing the finalized
  information back in the plan in `council/releases/`, setting `RELEASED`, and setting the Release's
  step documents to `COMPLETED`. Who does the write-back is tabled as Q14 in `METHODOLOGY.md` until
  the canary reaches this point. (Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)

## Discussion
- Adopted. "Features Needed" now has "Archive a Release's Step Documents", added to
  `make complete-release`, planned for Release 0.1.1 (the Operator first chose 0.1.0, then
  moved it to 0.1.1 in the same session). The step-document statuses for `council/releases/released/**`
  are in `FRAMEWORK.md` "Status" and the frontmatter validation. (P4, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 09:19)

## Future
