---
name: council-framework
code: FRAME
status: REVIEW
description: >-
  Defines work related to the Council Framework
---
# Council Framework

## Overview

## Features Needed

## Features In Progress

## Features Built

## Open Questions

## Proposals
- **P1** Automate starting a Release (done manually in the canary). Add a `make start-release
  TAG=<release-tag>` target that copies `council/releases/release-<tag>.md` to
  `council/artifacts/010_releases/`, sets the plan's status to `WIP` and the copy's to `REVIEW`, and
  sets each file's description ("plan file" / "working copy"), as `METHODOLOGY.md` line 162
  describes. In the canary these were done by hand and once ended up swapped. (Jefferson 0.1.0
  (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)
- **P2** Automate creating the branch stack. When a Release is Accepted, a script creates
  `agent/<release-tag>/rc` from `main` (or from the previous release's `rc`) and then `intent`,
  `design_choices`, `plans`, `requirements`, `implementation`, `verification`, and `validation`,
  each from the one before it (`METHODOLOGY.md` lines 189-200). (Jefferson 0.1.0 (@dylrei) / Claude
  Opus 5.5 2026-12-11 14:18)
- **P3** Automate creating step documents. When a step starts, a script creates that step's
  documents from templates (one per Project per Release for Intent, then one per Accepted document
  of the previous step), with frontmatter filled in from the Project's `code` and the `<release-
  tag>`. Depends on step-document templates (P1 in `council-methodology.md`). (Jefferson 0.1.0
  (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)
- **P4** Guard against starting an agent outside a step. Have `make hamilton` print the step it
  detects from the current branch name (per `council/ROLES.md`), or warn that the branch is not a
  step branch, before starting the session. A stopgap until Agent Dispatch (`INFRA`) starts agents
  from events. (Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 14:18)

## Discussion

## Future
