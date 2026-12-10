# Council Framework

## Terminology
### BCP 14
Capitalized terms such as "MUST", "MAY", and "SHOULD" have the meanings established in BCP 14 
(RFC 2119 and RFC 8174).

#### BCP 14 Documents
The BCP 14 terms MUST be used when writing:
 - Artifacts:
   - Events
   - Releases
   - Use Cases
   - Design Choices
   - Plans
   - Requirements
   - Verification
   - Validation
 - Projects
 - Releases
 - Agent Skills
 - `.md` files used to define or configure Council Framework / Methodology such as:
   - This document
   - `COUNCIL.md`
   - `AGENTS.md`
   - `council/ROLES.md`
 - `.md` files used to define agents or agent skills
 - `.template.md` files

Annotation Sections (Open Questions, Proposals, Discussion, and Future; see `council-annotation`) 
are excluded: their text is General Intent text, even inside a BCP 14 Document.

If an uncapitalized BCP 14 term is used in a BCP 14 Document, a Council Agent with the Author 
Role MUST capitalize it. A Council Agent with the Review Role SHOULD offer to capitalize it and 
do so if instructed. A Council Agent with any other role MUST assume that the capitalized term is 
what was intended.

A Council Agent with the Author Role MAY reword a rule in a BCP 14 Document to use BCP 14 terms 
when the rule's intent is clear and the new wording faithfully preserves it. A plain command 
("Do X", "Do not X") is read as MUST / MUST NOT. If the intent is unclear, or more than one 
BCP 14 term could fit (e.g. MUST or SHOULD), the agent MUST raise an Open Question instead. A 
Council Agent with the Review Role SHOULD offer such rewordings and make them if instructed.

#### General Intent Documents
The BCP 14 terms MAY be used when writing:
 - Intent
 - `PHILOSOPHY.md`
 - Any `README.md` or other human-facing documentation not named in BCP 14 Documents
 - Annotation Sections, including Discussion entries that record a wording correction or quote 
   Operator inputs

If an uncapitalized BCP 14 term is used in a General Intent Document, all Council Agents MUST 
assume that the word communicates more general intent and is not a BCP 14 term.

## Agent Skills
### Frontmatter
Each Agent Skill (`SKILL.md`) MUST begin with YAML frontmatter containing:
 - `name` - the skill's directory name, in lowercase with hyphens (e.g. `council-annotation`)
 - `description` - one or two sentences on what the skill does and when an agent should use it

## Checks and Tests
Linting and formatting use ruff, and unit tests use pytest, both run through uv.
 - `make check` MUST run all linting and formatting checks (`ruff check`, `ruff format --check`) 
   and the frontmatter validation (`src/council_monorepo/tests/scripts/frontmatter.py`).
 - `make test` MUST run the full unit test suite (`pytest`).

## Open Questions

## Proposals

## Discussion
- Resolved by content update. Lines 21-23 now apply only to "a document listed above". I read 
  that as the documents where the terms are optional (lines 17-19), so they no longer conflict 
  with lines 12-15 for required documents. The ambiguity in the wording moved to Q7. (Q1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:26)
- Resolved by content update. Lines 7 and 18 name the two categories, "RFC 2119 Documents" and 
  "General Intent Documents". Lines 13 and 23 refer to them by name, so each rule clearly applies 
  to one category. (Q7, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:28)
- Resolved by content update. Lines 12-18 add Events, Releases, Design Choices, Plans, 
  Verification and Validation to the RFC 2119 Documents, along with `.md` files that define the 
  Council Framework or Methodology (e.g. this file and `COUNCIL.md`). Files whose category is still 
  unclear moved to Q8. (Q3, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:31)
- Resolved by content update. Lines 30-31 now apply to all Council Agents, including those with 
  Author Role or Review Role. Lowercase terms in a General Intent Document are read as general 
  intent, not as RFC 2119 terms, and nobody needs to capitalize them. (Q2, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:32)
- Line 5 now cites BCP 14 (RFC 2119 and RFC 8174) instead of RFC 2119 alone. RFC 8174 says 
  only the capitalized words carry the special meaning, which matches the General Intent rule. 
  (Q5, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:35)
- Resolved by content update. `COUNCIL.md` now lets an agent with the Author Role make wording 
  fixes that don't change meaning. As Author I applied them to lines 25-28: "a non-capitalized" → 
  "an uncapitalized" (matching line 35), "them" → "it", and "in Review Role" / "in any other role" 
  → "with the Review Role" / "with any other role". (Q6, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:40)
- Resolved by content update. Lines 19-23 now list this file, `COUNCIL.md`, `AGENTS.md` and 
  `council/ROLES.md` as BCP 14 Documents, along with `.md` files that "define or configure" the 
  Framework or Methodology. Files that are still unclear moved to Q9. (Q8, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:40)
- Adopted with a change: the validation runs as part of `make check`, not as a stand-alone command 
  (so no `[project.scripts]` entry). P1 stays in Proposals until it is implemented. 
  (P1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:40)
- Implemented. `src/council_monorepo/frontmatter.py` now exists and runs as the last step of 
  `make check`. It passes ruff, and currently reports the two skills without a `description` 
  (`council-bootstrap`, `session-transcription`). (P1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:49)
- Adopted. The new "Checks and Tests" section records the tooling: ruff and pytest through uv, 
  `make check` for linting, formatting, and frontmatter validation, and `make test` for unit 
  tests. (P2, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:53)
- Resolved by content update. "Responses to questions" was replaced (line 41) by "Discussion 
  entries that include corrected text or quote Operator inputs", which are General Intent text. 
  Whether the other annotation text is BCP 14 text moved to Q10. (Q4, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:23)
- Adopted. Lines 27-28 exclude Annotation Sections from BCP 14 requirements, and the General 
  Intent list now includes them, including Discussion entries that record a wording correction or 
  quote Operator inputs. (P3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:29)
- Resolved by adopting P3. Annotation text is General Intent text even inside a BCP 14 Document, 
  and "corrected text" means an entry that records a wording correction. (Q10, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:29)
- Resolved by content update. The BCP 14 list now groups artifact types under "Artifacts" (lines 
  10-18) and adds "Projects" (line 19) and a separate "Releases" (line 20). I read the separate 
  "Releases" as `council/releases/` and the one under Artifacts as `council/artifacts/010_releases/`, 
  so both are BCP 14 Documents, as are project files in `council/projects/`. (Q9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:34)
- Resolved by content update. Line 48 now limits General Intent documentation to "human-facing 
  documentation not named in BCP 14 Documents", so a file covered by the BCP 14 list (such as 
  `COUNCIL.md`) is always a BCP 14 Document. (Q11, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:38)

## Future
