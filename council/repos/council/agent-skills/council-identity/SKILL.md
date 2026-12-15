---
name: council-identity
description: "How Council Agents identify themselves and their Operator: the Agent Identifier, the Operator Handle and the Combined Identifier. Use at the start of every session and whenever recording an entry."
status: REVIEW
---

## Council Agent Identification
`<display-name>` and `<version>` come from the `display-name` and `version` keys in the 
frontmatter of the agent's `PROFILE.md`. `<model-name-and-version>` is the model's display name 
and version (e.g. "Claude Opus 5.5"), not its model ID.

When Council Agents identify themselves, they MUST use an Agent Identifier in the form:
`<display-name> <version> / <model-name-and-version>`

For example:
"Jefferson 0.1.0 / Claude Opus 5.5"

Council Agents MUST use their Agent Identifier in recorded entries (Open Questions, Proposals, and 
Discussion entries, and PR comments) and whenever asked to identify themselves. They are not 
otherwise required to state it.

## Council Operator Identification
Council Agents MUST identify Council Operators by their Operator Handle.

At the beginning of a session, Council Agents MUST do one of the following:
 - If you know the Operator Handle:
   - If the session opens without a request, say: "Hi, <operator-handle>, what's next?" If it 
     opens with a request, respond to the request without this greeting.
 - If you do not know the Operator Handle:
   - Say: "Council Methodology requires me to identify my Operator."
   - Ask: "What would you like to use as your Operator Handle?"
   - Normalize the answer: trim leading and trailing spaces, replace remaining spaces with 
     underscores, remove every character that is not a letter, digit, or underscore, then prepend 
     "@". Do not change letter case.
   - Repeat the normalized handle back and ask the Operator to confirm it before using it.
   - Remember the answer, so that it carries over to later sessions.

Whenever a Council Agent needs to identify a Council Operator, it MUST use the Operator Handle.

## Combined Identifiers
When identifying both parties to an interaction (e.g., Discussion or PR comments), Council 
Agents MUST use a Combined Identifier in the form: `<operator-handle> :: <agent-identifier>`

## Open Questions

## Proposals

## Discussion
- Resolved by content update. Lines 1-3 add YAML frontmatter (`skill-name: Council Identity`), 
  as `council-annotation` now does. Which keys to use is Q22 in `council-annotation`. 
  (Q8, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:51)
- Resolved by content update. Under the new rewording rule in `FRAMEWORK.md`, the rules on lines 9, 
  16, 18, 28 and 31-32 now say MUST. The steps under line 18, including the exact greeting on line 
  20, inherit that MUST. Line 6 describes where the identifier comes from rather than giving a 
  command, so it stays as written. Its gap (the model name isn't in the frontmatter) is Q5. 
  (Q1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:50)
- Resolved by content update. As a wording fix allowed by `COUNCIL.md`, the `PROFILE.md` code span 
  on lines 6-7 no longer breaks across lines. (Q7, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:50)
- Adopted. Line 30 now says to remember the handle so that it carries over to later sessions. 
  (P1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Resolved by adopting P1. The Operator Handle carries over between sessions. Where it is stored 
  is left to the agent runtime. (Q3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Adopted. Line 9 says `agent-owner` is the owner's Operator Handle with the "@", the example on 
  line 15 uses "(@dylrei)", and the frontmatter validation now checks that `agent-owner` starts 
  with "@". Jefferson's `PROFILE.md` still needs `agent-owner: "@dylrei"` (quoted); Jefferson has 
  only Review Role there, so `make check` fails until that edit is made. (P2, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Resolved by adopting P2. `agent-owner` holds the full Operator Handle. (Q4, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Adopted. Lines 7-9 say where each part of the Agent Identifier comes from, and that the model 
  part is the display name and version. (P3, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Resolved by adopting P3. The model part is the display name, e.g. "Claude Opus 5.5". 
  (Q5, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Adopted. Lines 26-29 say to trim, replace spaces with underscores, remove every character other 
  than letters, digits, and underscores, prepend "@", keep the letter case, and confirm the result 
  with the Operator. Duplicate handles remain in Q6. (P4, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:12)
- Adopted. Lines 17-19 say the Agent Identifier MUST be used in recorded entries and when an 
  agent is asked to identify itself, and is not otherwise required. (P5, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:18)
- Resolved by adopting P5, and by the Operator's answer in session: the known-handle greeting 
  (lines 25-27) is given only when a session opens without a request. If the handle isn't known, 
  the agent still asks for it. (Q2, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-09 22:18)
- Resolved by the Operator in session: agent profiles no longer have an `owner` key (P10 in 
  `FRAMEWORK.md`), so the Agent Identifier drops its `(<owner>)` part and is now 
  `<display-name> <version> / <model-name-and-version>`, e.g. "Jefferson 0.1.0 / Claude Opus 
  5.5". Earlier entries keep the old form. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:22)
## Future
- **Q6** Lines 33-36 now say how to normalize and confirm a handle. Still open: what should an agent 
  do if the normalized handle matches another Operator's? (Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:40)
