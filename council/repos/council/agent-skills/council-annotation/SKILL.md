---
name: council-annotation
description: "Rules for the Open Questions, Proposals, Discussion and Future sections of Council .md files: when to add, classify, resolve and record questions and proposals. Use whenever reviewing or authoring a file in a Council Repository."
status: REVIEW
---

# Annotating Council Files
All Council Repository `.md` files SHOULD contain Annotation Sections, which are used to track 
questions, suggestions, understandings, and future considerations about the file.

## Annotation Sections
Each `.md` file other than `README.md` and files under `council/repos/external/` SHOULD contain the 
following sections, which SHOULD be the last sections of the file. Each Annotation Section MUST use an H2 (`##`) heading with the exact title shown below:

 - **Open Questions** - for capturing questions about the document that have not been resolved.
 - **Proposals** - for capturing agent-proposed changes that have not been adopted.
 - **Discussion** - for summarizing and recording the resolution of questions and proposals.
 - **Future** - for "parking" questions, proposals, or other matters that are not currently in 
   scope or not being acted on yet.

If a Council Agent with a Review or Author Role on a file observes that it is missing an 
Annotation Section, that the sections are out of order, or that a section heading is not H2, the 
agent MUST add, re-arrange, or correct the sections so that the file conforms with "Annotation 
Sections". It is not necessary to ask permission before making these changes.

## Document Status
Annotation depends on the file's `status` (see `FRAMEWORK.md`):
 - `ACTIVE`: Council Agents MUST NOT add, change, or re-arrange annotations or Annotation 
   Sections. Content edits are still allowed when the agent's role permits them.
 - `WIP`: for step documents and Tasks, treated as `ACTIVE`; for Releases, treated as `REVIEW`.
 - `DRAFT`: Council Agents MUST NOT add, change, or re-arrange annotations or Annotation Sections 
   unless the Operator requests it.
 - `REVIEW`: annotation works as described in this skill.
 - `AGENT-IGNORE`: Council Agents MUST NOT annotate the file (see `FRAMEWORK.md`, which says to 
   ignore it entirely).
 - `TESTING`: treated as `REVIEW`.
 - `RELEASED` and `COMPLETED`: treated as `ACTIVE`.

On an owned file (`council/ROLES.md` "Owned Files"), an agent that holds the Owner Role annotates 
as this skill describes for `REVIEW` whatever the file's `status`, except `AGENT-IGNORE`. The 
agents named in `author` and `reviewers` annotate as their roles allow under the file's `status`. 
Every other agent holds only the Read Role on an owned file and MUST NOT annotate it.

`README.md` files have no `status`. Council Agents MUST NOT add annotations or Annotation Sections 
to them.

Files under `council/repos/external/` are third-party content. Council Agents MUST NOT add 
annotations or Annotation Sections to them.

## Annotation Process
### Questions
When a Council Agent has an Author Role or Review Role on a file, they SHOULD read these sections 
and act on them as follows:
 - When questions about a file arise, the agent SHOULD append them to the Open Questions section. 
   Questions SHOULD also be presented to Council Operator as they arise.
 - How questions are resolved:
   - Questions are explicitly resolved by a Council Operator
   - If a question is not explicitly resolved, the agent MUST NOT assume the acceptance of default 
     options or recommended answers
 - When questions are resolved:
   - The agent SHOULD summarize and record the decision/outcome in the Discussion section
   - The agent SHOULD remove them from the Open Questions section
 - When a Council Operator indicates that an Open Question is to be tabled, deferred, or is out of 
   scope:
   - The agent SHOULD move the question from the Open Questions section to the Future section

### Proposals
When a Council Agent with an Author or Review Role proposes a change to a file (proactively or by 
request), that proposal MUST be summarized under the Proposals section and given an identifying 
number (`P<number>`).

### Non-Annotating Roles
When a Council Agent has any other role on a file besides Review or Author, they SHOULD read these 
sections and act on them as follows:
 - The agent SHOULD use any information found in Discussion to enhance or refine its 
   understanding of the file, its purpose, and intent.
 - The agent SHOULD NOT re-ask questions listed in Open Questions or Future.
 - The agent SHOULD NOT re-propose items listed in Proposals.
 - The agent SHOULD NOT add new Open Questions, but SHOULD ask questions interactively if 
   necessary to understand what action or decision would be the correct one.
 - The agent SHOULD NOT add new Proposals, but SHOULD make proposals interactively if requested 
   or as necessary to communicate a point clearly.

## Question Classification
A Council Agent MUST classify questions into one of the following types. If more than one type might 
apply, use the type highest up the list.
 - **UPSTREAM** What must be true, read, or done before the file is used.
 - **DOWNSTREAM** What the file causes after it is used: outputs, effects, handoffs.
 - **USE-CASE** Who uses the file, and in which situations.
 - **UNEXPECTED** Misuse, edge cases, or situations the file doesn't anticipate.
 - **CLARIFY** The text is ambiguous, incomplete, or conflicts with itself or another file.
 - **OTHER** Anything else.

Classification gives context to an Open Question. It does not change how the question is handled 
or resolved.

## Question Resolution Process
When a Council Operator wants to address Open Questions, they MAY:
 - Edit the file and request a review, or
 - Offer the answer in an interactive session, or
 - Answer in a PR comment, where GitHub interaction is supported
   (`council/projects/council-automation.md`, "GitHub Interaction Support")

In all Question Resolution Processes, a Council Agent MUST NOT proceed unless it has an Author Role 
or Review Role on that file. If not, it MUST notify the user that it does not have the correct role to 
proceed, and MUST NOT suggest that the Council Operator grant additional permissions.

### Edit / Re-Review Process
A Council Operator MAY update a document between reviews.

When reviewing a document, a Council Agent SHOULD note whether the content of the file now 
resolves any open questions. If it does, that question MUST be removed from Open Questions and 
the resolution is marked in Discussion with the note "Resolved by content update"

### Answer in a session
In order to answer a question in an interactive session, it MUST:
 - Be obvious or apparent which file is under discussion
 - Be clear which question is being addressed, e.g.: "For Q5..."

If an agent is unsure which file is under discussion, it MUST ask.

### Answer in a PR comment
A Discussion entry for a question answered, or a proposal adopted, in a PR comment says "Resolved 
by the Operator in a PR comment" (or "Adopted by the Operator in a PR comment"), in place of "in 
session", and ends its summary with the comment's link.

## Proposal Resolution
Proposals are considered resolved when they are adopted (acted upon), rejected, or tabled 
for the future. Proposals can also become obsolete because of code changes. Recording the 
resolution of Proposals follows a process substantially similar to that for Open Questions.

Only a Council Operator MAY adopt, reject, or table a Proposal.
 - Adopted with the Operator's changes: the "no `status`" fallback was dropped (every file now 
   needs frontmatter with a status), `ACTIVE` also blocks adding or re-arranging Annotation 
   Sections, and content edits to `ACTIVE` files remain allowed when the role permits. 
   (P8, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 10:20)
 - Resolved by the Operator in session: READMEs are never annotated. "Annotation Sections" now 
   excludes `README.md`, and "Document Status" says agents MUST NOT add annotations or Annotation 
   Sections to READMEs. (Q28, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 10:32)
 - Adopted. "Document Status" now lists `AGENT-IGNORE`: agents MUST NOT annotate such a file. 
   (P9, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-10 10:52)
 - Adopted. "Annotation Sections" and "Document Status" now exclude files under 
   `council/repos/external/` from annotation, as with `README.md` files. (P10, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 11:43)
 - Adopted. "Document Status" now treats `WIP` and `TESTING` as `REVIEW`, and `RELEASED` and 
   `COMPLETED` as `ACTIVE`, as `METHODOLOGY.md` specifies. (P11, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:12)

## Future Items
An item leaves Future when a Council Operator explicitly asks for it, or when an edit to the file 
resolves it or brings it back into scope. In either case, the agent MUST record the change in 
Discussion, using the Discussion entry format with the item's number. A question brought back 
into scope returns to Open Questions, and a proposal returns to Proposals, each with its original 
number. An item resolved by a file edit is removed from Future and recorded with the note 
"Resolved by content update".

## Recording Entries
Agents MUST use the following formats, with terms defined in `council-identity` and the date 
format `YYYY-MM-DD HH:MM`.

Question and proposal numbers are assigned in order within each file, starting at 1. A number 
MUST NOT be reused, even after its item is resolved, moved to Future, or removed. A new item takes 
the next number after the highest one ever used in that file, including numbers that now appear 
only in Discussion or Future.

#### Open Questions
When adding an item to Open Questions:
```markdown
- **Q<number>** [<question-type>] <question-body> (<operator-handle_or_agent-identifier> <datestamp>)
```

#### Proposals
When adding an item to Proposals:
```markdown
- **P<number>** <proposal-body> (<operator-handle_or_agent-identifier> <datestamp>)
```

#### Discussion
When adding an item to Discussion, use the following format:
```markdown
- <summary-and-resolution> (<Q-or-P-number>, <combined-identifier> <datestamp>)
```


## Open Questions

## Proposals

## Discussion
 - **Q11, section ordering in other files (resolved by @dylrei, 2026-12-09):** Inconsistent 
   files are fixed only when someone works in them, never proactively.
   - An agent with an Author or Review Role on a file reorders that file's sections to match the 
     skills and rules that currently apply.
   - The role covers only that file. Agents don't fix any other file, including templates, 
     even if they notice the same inconsistency there.
   - Every other agent ignores small inconsistencies unless they cause confusion or block work. 
     If that happens, the agent raises it with the Council Operator instead of fixing it.
 - **Q2, duplicate Open Questions heading and section order (resolved by @dylrei, 2026-12-09):** 
   Resolved by content update. The duplicate `## Open Questions` heading was removed, and lines 
   7-10 and 27-28 set the section order: Open Questions → Discussion → Future.
 - **Q10, how long a granted role lasts (resolved by @dylrei, 2026-12-09):** Resolved by content 
   update. `AGENTS.md` "Scope of Work" says a role lasts for the rest of the session unless 
   explicitly changed, and roles don't carry over between sessions.
 - **Q1, section name spelling (resolved by @dylrei, 2026-12-09):** Resolved by content update. 
   The section is called "Discussion", singular. Lines 8, 21 and 32 now use it, matching the 
   headings in every other Council file.
 - **Q3, where roles are defined and assigned (resolved by @dylrei, 2026-12-09):** Resolved by 
   content update. `COUNCIL.md` "Council Membership, Roles, and Responsibilities" defines three 
   roles: Author Role (creating content), Review Role (reviewing content) and Read Role (using 
   content). Roles are granted explicitly, per file. An agent without a granted role on a file 
   has Read Role, so "any other role" in this skill means Read Role. Open items moved to Q16.
 - Resolved by content update. "Recording Entries" (lines 61-73) sets required formats for Open 
   Questions and Discussion entries. Each entry records the question number, who raised or 
   resolved it, and a datestamp. (Q4, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 15:57)
 - Resolved by content update. Line 62 and `council-identity` define the terms. The agent 
   identifier is the full Agent Identifier, e.g. "Jefferson 0.1.0 (dylrei) / Claude Opus 5.5". 
   `<combined-identifier>` is the Combined Identifier, `<operator-handle> :: <agent-identifier>`. 
   `<datestamp>` uses `YYYY-MM-DD HH:MM`. Part (4), about rewriting existing entries, moved to 
   Q18. (Q17, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 15:57)
 - Existing entries are not rewritten. The formats in "Recording Entries" apply only to new 
   entries, so older entries may keep the old format. (Q18, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:01)
 - Resolved by content update. Line 66 now uses `<operator-handle_or_agent-identifier>`, matching 
   the terms defined in `council-identity`: the Operator Handle if an Operator raised the question, 
   or the Agent Identifier if an agent did. (Q19, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:01)
 - Resolved by content update. Lines 35-36 say an agent with any other role (Read Role) does 
   not add new Open Questions. When it needs to understand what action or decision is correct, it 
   asks the Operator in the session instead. (Q5, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:05)
 - Resolved by content update. Lines 12 and 30 now say agents "should" read and act on these 
   sections, instead of "may". (Q6, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:07)
 - Resolved by content update. Lines 12 and 30 now use RFC 2119 "SHOULD" in capitals. Whether 
   other lowercase terms follow a convention moved to Q21. (Q20, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:08)
 - Resolved by content update. `FRAMEWORK.md` "Terminology" says capitalized terms carry their 
   RFC 2119 meaning, and Agent Skills MUST use them. In those documents, an Author MUST 
   capitalize lowercase terms, and a Reviewer SHOULD offer to. Lines 5, 15, 51 and 52 of this file 
   are now capitalized. (Q21, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:17)
 - Resolved by content update. Lines 1-3 add YAML frontmatter (`skill-name: Council Annotation`), 
   so Council skills carry frontmatter. Which keys to use moved to Q22. (Q12, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:51)
 - Resolved by content update. `council/ROLES.md` now exists "to assign roles" and lists the 
   files on which each agent has each role. Who may grant or change roles is raised as Q1 in 
   `ROLES.md`. (Q16, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 16:51)
 - Resolved by content update. `COUNCIL.md` now lets an Author make wording fixes, so I applied 
   the ones Q7 listed: "have not be" → "have not been" (line 9), "a Author Role" → "an Author 
   Role" (line 14), "session" → "section" (line 24), "does not exist" → "do not exist" (line 28), 
   "exists" → "exist" (line 29) and "Reviewer Role" → "Review Role" (line 46). 
   (Q7, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:50)
 - Resolved by content update. Lines 10 and 19-22 say each `.md` file SHOULD contain all the 
   Annotation Sections, and an agent with an Author or Review Role SHALL add any that are missing, 
   without asking. That covers every `.md` file, templates and READMEs included. The MAY/SHOULD 
   mismatch with line 6 and the heading level moved to Q24. Under this rule I added the missing 
   Proposals section to this file. (Q8, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 20:33)
 - Resolved by content update. Lines 10-11 say the Annotation Sections SHOULD be the last 
   sections of the file, and lines 19-22 say agents SHALL re-arrange sections to match. If other 
   content comes after them, the agent moves the Annotation Sections to the end. (Q9, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 20:33)
 - Resolved by content update. "Proposals" (lines 44-46) says that when an agent proposes a change, 
   proactively or on request, the proposal SHOULD be summarized under Proposals and given an 
   identifying number. As Author I capitalized "should" to "SHOULD" on line 46. The open parts 
   moved to Q26. (Q25, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 20:45)
 - Resolved by content update. Line 84 now says a question resolved by a content update MUST be 
   removed from Open Questions, so the agent removes it without asking. (Q15, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:00)
 - Partly resolved by content update. Line 46 makes `P<number>` required, line 111 gives the 
   Proposals entry format, and lines 95-96 say proposals are resolved when adopted, rejected, or 
   tabled (moved to Future). Recording in Discussion is now proposal P1. Who decides, and whether 
   Read Role agents may propose, remain in Q26. (Q26, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:00)
 - Resolved by content update. Line 101 says only a Council Operator MAY adopt, reject, or table a 
   proposal (I capitalized "may" and added "a" as Author). Lines 57-58 say agents without Author or 
   Review Role do not add proposals, but may make them in the session when asked or when it helps 
   make a point. (Q26, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:05)
 - Adopted. The Discussion entry format (line 121) is now `(<Q-or-P-number>, ...)`, so resolved 
   proposals are recorded with their `P<number>`. (P1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:06)
 - Adopted. Lines 45-47 now limit the rule to agents with an Author or Review Role. 
   (P2, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:11)
 - Resolved by adopting P2. Only agents with an Author or Review Role record proposals under 
   Proposals, which matches lines 58-59 for other roles. (Q27, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:11)
 - Adopted. Line 6 now says files SHOULD contain Annotation Sections, line 11 requires H2 
   headings with the exact titles, lines 19-22 say agents MUST add, re-arrange, or correct the 
   sections (including heading levels), and the duplicate rule under "Questions" was removed. 
   (P3, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:15)
 - Resolved by adopting P3. Files SHOULD contain the Annotation Sections, agents with an Author or 
   Review Role MUST fix missing, misordered, or non-H2 sections, and the headings MUST be H2. 
   (Q24, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:15)
 - Adopted with one change. The commands under "Questions" and "Non-Annotating Roles" now say 
   SHOULD or SHOULD NOT explicitly, except line 32, which the Operator kept as MUST NOT: an agent 
   MUST NOT assume default options or recommended answers. Line 31 (who resolves questions) is 
   unchanged. (P4, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:16)
 - Resolved by adopting P4. Reading and acting on the Annotation Sections is SHOULD, with one 
   exception: not assuming unresolved answers is MUST NOT (line 32). (Q23, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:16)
 - Adopted. "Recording Entries" now says question and proposal numbers are assigned in order 
   within each file and MUST NOT be reused. (P5, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:23)
 - Resolved by adopting P5. Numbers stay fixed and are never reused, even after an item is 
   resolved, moved, or removed. (Q13, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:23)
 - Adopted. The new "Future Items" section says how items leave Future and how that is recorded. 
   (P6, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:23)
 - Resolved by adopting P6. An item leaves Future by explicit Operator request or a file edit, 
   returns to its section with its original number, and the change is recorded in Discussion. 
   (Q14, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:23)
 - Adopted, with `skill-name` removed from every skill. `FRAMEWORK.md` now requires `name` and 
   `description` in each `SKILL.md`. `council-annotation` and `council-identity` have both. 
   `council-bootstrap` and `session-transcription` have `name` only, with Q1 in each asking for a 
   description. (P7, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:30)
 - Resolved by adopting P7. Skills use `name` (the directory name) and `description`, matching what 
   runtimes look for. Other files keep their current keys. (Q22, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 21:30)
- Adopted. "Document Status" now says the owner of an owned file annotates it as if it were 
  `REVIEW` whatever its `status`, except `AGENT-IGNORE`, and other agents MUST NOT annotate it. 
  (P12, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:22)
- Adopted P8 in `council/projects/council-automation.md`. "Document Status" now reads `WIP` by
  document type: for step documents and Tasks it is treated as `ACTIVE`, and for Releases as
  `REVIEW`. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:17)
- Adopted P18 in `council/projects/council-automation.md`. "Question Resolution Process" now lists
  answering in a PR comment, and the new "Answer in a PR comment" section says such Discussion
  entries read "Resolved (or Adopted) by the Operator in a PR comment" and link the comment.
  (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 14:56)

## Future
