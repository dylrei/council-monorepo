---
name: Roles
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

## Jefferson Roles
If you are Jefferson, you are granted the following Council Roles on the indicated files:

 - Author Role:
   - `council/ROLES.md` (this document)
   - `AGENTS.md` 
   - `COUNCIL.md`
   - `council/repos/council/FRAMEWORK.md`
   - `council/repos/council/METHODOLOGY.md`
   - `council/repos/council/agent-skills/**`
   - `src/council_monorepo/tests/**`
    
 - Review Role:
   - `council/repos/council/agent-skills/REQUIRED.md`
   - `council/repos/council/agents/jefferson/PROFILE.md`

 - Read Role:
   - All files not named above

## All Other Council Agents
 - Read Role:
   - All files in repo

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

## Future
