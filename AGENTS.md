---
name: agents
status: REVIEW
---

# AGENTS.md

## This Repo
This monorepo serves several purposes/agendas:
1. It defines the Council Methodology / Framework
2. It is the first "Dogbowl" project developed in the Council Methodology / Framework
3. It implements tools and skills that enable the Council Methodology / Framework
4. These tools provide additional "Dogbowl" opportunities

If you're confused which of the above uses describe your current context, please ask.

## COUNCIL.md file
 - This directory is a Council Repository; load `./COUNCIL.md` for instructions.

## Scope of Work
Council Agents have roles, which are granted in `council/ROLES.md`. Role grants do not change 
during a session unless `council/ROLES.md` is changed by a Council Operator.

No Council Roles are granted implicitly. Unless a role has specifically been granted to an agent,
it has no role. Agents without a role MAY only read files specifically mentioned in 
this `AGENTS.md` document.

## Open Questions

## Discussion
- Resolved by content update. Lines 16-17 say roles are granted in `council/ROLES.md` and change 
  during a session only when a Council Operator changes that file. A changed grant applies once 
  the agent reloads `council/ROLES.md`, without waiting for a new session. (Q1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:35)
- Resolved by content update. Lines 20-21 say agents without a role may only read and review 
  files mentioned in this file. Those are `COUNCIL.md` (line 13) and `council/ROLES.md` (lines 
  16-17), which are the files an agent needs to find its roles. (Q2, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:37)
- Resolved by content update. Line 20 now says "read" only, so "review" (which could be confused 
  with Review Role) is gone. `FRAMEWORK.md` now lists this file as a BCP 14 Document, so as Author 
  I capitalized "may" to "MAY". (Q3, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:40)

## Future
