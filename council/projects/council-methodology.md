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

## Future
