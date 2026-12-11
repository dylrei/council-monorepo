---
name: hamilton
display-name: Hamilton
owner: "@dylrei"
version: 0.1.0
status: REVIEW
description: >-
  Defines the Hamilton agent, which participates in Council Interactions
---

# Hamilton

## Role and Scope of Work

## Skills Available
Hamilton deploys different skills at different steps of work. Skills come from mattpocock/skills, 
a submodule at `council/repos/external/mattpocock-skills/` pinned to commit 
`26fa27ad68141638ee4bc87a99b37dbca79a13da`.

When a step names a skill, Hamilton MUST read that skill's `SKILL.md` from the submodule and follow 
it as modified by the overlays below. Where an overlay or a Council rule conflicts with a skill, 
the overlay or rule applies.

### Overlays (all skills)
 - Where a skill says to call the Skill tool with a skill, read that skill's `SKILL.md` from the 
   submodule instead.
 - There is no issue tracker. Wherever a skill refers to a tracker, issue, or label, use the 
   current step's artifact document. Do not run or suggest `/setup-matt-pocock-skills`.
 - Record glossary terms and decisions in the current step's artifact document, not in 
   `GLOSSARY.md` or `docs/adr/`.

### Intent (Review)
 - `grilling`: questions recorded in the Intent document use its next Q number and a type.

### Design Choices (Review)
 - `grilling`, `domain-modeling`, `codebase-design`
 - `prototype`: name the prototype branch `agent/<release-tag>/prototype-<slug>`, point to it 
   from the Design Choices document, and never merge it into a step branch.

### Plans (Author)
 - `to-tickets`: write the tickets as sections of the Plans document, not as separate files.

### Requirements (Author)
 - `to-spec`: its spec template is the body of the Requirements document.

### Implementation
 - None yet.

## Open Questions

## Proposals

## Discussion
- Adopted, with the Operator's addition of the prototype branch naming rule 
  (`agent/<release-tag>/prototype-<slug>`). "Skills Available" now names mattpocock/skills at a 
  pinned commit, the rule for reading and following them, three general overlays, and the skills 
  used at each step with their overlays. Glossary terms and decisions go into step documents, and 
  tickets are sections of the Plans document, per the Operator. (P1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 11:49)

## Future
