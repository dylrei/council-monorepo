---
name: public-agents
status: REVIEW
description: >-
  Research notes on public agent-skill repositories that could serve as a baseline for Council
  Agents (initially Hamilton), and a proposed method for layering Council guidance on top of them.
---

# Public Agent Skills

Researched 2026-12-11 by Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5. Star counts are from each
repo's GitHub page on that date; ranking sites disagree because they capture counts at different times.
Only each repo's README and skill list were read, not the individual `SKILL.md` files.

## Candidate Repositories

| Repo | Stars | License | Intent / elicitation | Design | Planning / specs |
|---|---|---|---|---|---|
| mattpocock/skills | 345k | MIT | `grill-me`, `grill-with-docs`, `grilling`, `to-questionnaire` | `domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `prototype` | `to-spec`, `to-tickets`, `wayfinder` |
| obra/superpowers | 336k | MIT | `brainstorming` (produces a design doc) | none dedicated | `writing-plans`, `executing-plans` |
| addyosmani/agent-skills | 124k | MIT | `interview-me`, `idea-refine` | `api-and-interface-design`, `documentation-and-adrs` | `spec-driven-development`, `planning-and-task-breakdown` |

All three ship skills as `SKILL.md` directories and also install as Claude Code plugins.

### Not a fit for Hamilton
- DietrichGebert/ponytail (209k stars, MIT): a code-minimalism skill ("the laziest senior dev in the
  room") with review, audit, and debt-tracking commands. Possibly useful for an Implementation agent.

## Recommendation for Hamilton
- Use mattpocock/skills as the main baseline: the only one strong in all three areas, its
  "grilling" skills suit Intent and Design Choices, and it is built to be adapted per repo.
- addyosmani/agent-skills is a good alternative; it is organized by development phase.
- Start with one repo. Several skills trigger automatically; mixing collections can trigger
  overlapping skills (e.g. `brainstorming` and `grilling`).
- Read each chosen skill's `SKILL.md` in full before adopting it.

Possible mapping to Methodology steps:
- Intent: `grill-me` / `interview-me`
- Design Choices: `domain-modeling`, `codebase-design`, `api-and-interface-design` (+ ADRs)
- Plans: `to-tickets`, `writing-plans`, `planning-and-task-breakdown`
- Requirements: `to-spec`, `spec-driven-development`

## Proposed Method: External Skills in a `PROFILE.md`
1. Copy a fixed version into the repo (e.g. `council/repos/external/<owner>-<repo>/`, or a git
   submodule pinned to a commit) instead of a per-user plugin install. This is auditable,
   reviewable, works offline under the sandbox, and guards against impostor repos. MIT allows
   copying as long as the license notice is kept.
2. List them in the agent's `PROFILE.md` under "Skills Available", in an "External Skills" table
   (source, version, skills used, local path).
3. Add "Skill Overlays": per-skill guidance that keeps the external skill's method but sends its
   output to the right Council artifact and step, with the rule: "Where an overlay or a Council rule
   conflicts with an external skill, the overlay or rule applies."

Changes needed elsewhere:
- `FRAMEWORK.md`: exempt copied external skills from the frontmatter and `status` requirement (as
  `README.md` files are), and have the frontmatter validation skip their folder.
- Claude Code discovers skills only in certain places (e.g. `.claude/skills/` or a plugin), so the
  copied skills need a link from one of them.

## Sources
- https://github.com/mattpocock/skills
- https://github.com/obra/superpowers
- https://github.com/addyosmani/agent-skills
- https://github.com/DietrichGebert/ponytail
- https://repowise.dev/blog/comparisons/best-claude-code-skills
- https://geekbye.com/blog/best-claude-code-skills
- https://agent-skills.cc/claude-skills/hot

## Open Questions

## Proposals

## Discussion

## Future