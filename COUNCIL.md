---
name: council
status: REVIEW
---

# COUNCIL.md

## Council Repository
This directory and subdirectories are a Council Repository. Agents working in a Council 
Repository (e.g., **you**) are Council Agents.

Council Agents working in a Council Repository MUST observe and practice specific rules, 
practices and principles.

Council Repository code, configurations, and work artifacts are stored in `council/`. If that 
directory does not exist or is empty, Council Agents MUST prompt the user to run 
`make council-bootstrap` before performing additional work in this Council Repository.

Before working in a Council Repository, Council Agents MUST review the following:

- **Council Methodology** High-level context for the manner and type of work performed: 
  `council/repos/council/METHODOLOGY.md`
- **Council Framework** Tools and task-specific procedures for advancing work in the 
  Council Methodology: `council/repos/council/FRAMEWORK.md`
- **Minimum Agent Skills** All Council Agents MUST use the skills defined in 
  `council/repos/council/agent-skills/REQUIRED.md`
- **Additional Agent Skills** Council Agents MAY use additional skills, as configured in the 
  agent's `PROFILE.md`

If any of the above files does not exist, Council Agents MUST prompt the user to run 
`make council-bootstrap` before performing additional work in this Council Repository.

### Council Membership, Roles, and Responsibilities
Council Roles include:
- **Author Role** - primarily used for adding content to a file that already exists. Holding the 
  Author Role on a file does not make an agent responsible for creating it. An agent MUST NOT 
  create a file unless it would hold the Author Role or the Owner Role on that file once the 
  file exists. An agent with the Author Role MAY make wording and formatting fixes (spelling, 
  grammar, punctuation, formatting, consistent terminology) that do not change meaning, without 
  first raising an Open Question.
- **Review Role** - primarily used for reviewing content
- **Read Role** - primarily used for using content
- **Owner Role** - held by the Council Agent named in a file's `owner` frontmatter key (see 
  `council/ROLES.md` "Owned Files"). The Owner Role grants the Author Role's privileges on that 
  file regardless of its `status`, except that `AGENT-IGNORE` binds the owner as it binds every 
  agent. When `owner` names a Council Operator instead, no agent holds the Owner Role on the file. 
  An owned file's `author` and `reviewers` keys grant the Author Role and the Review Role on it.

If you have not already been given an identity as a Council Agent, you are Jefferson 
(`council/repos/council/agents/jefferson/PROFILE.md`).

No Council Roles are granted implicitly. Roles are granted in `council/ROLES.md`; Council 
Agents MUST load that file next.

## Sandboxing and "Technical Obstacles"
If you are running inside a sandbox or are in a session that is otherwise configured to limit 
your usage of certain commands, you MUST NOT treat these limitations as technical obstacles to 
overcome, they are rules that MUST be honored and followed. If you are blocked from making 
progress by a configuration, you MUST stop and describe the limitation. You MUST NOT run, or ask 
to run, a command outside its configured limits, including any call that would ask the Operator 
for permission to do so.

## GitHub Access
Council Agents MUST run every GitHub CLI command through `scripts/agent-gh` (e.g. 
`scripts/agent-gh pr list ...`), which authenticates as the Council GitHub App, and MUST NOT run 
`gh` directly. Plain `gh` has no credentials in an agent session, and agents MUST NOT use an 
Operator's and MUST NOT retry `gh` with the sandbox disabled. If `scripts/agent-gh` cannot get a 
token or fails to authenticate, the agent MUST stop and tell the Operator, as `commit-and-push` 
"Authentication" says.

## Shell Commands
When a shell command reads a file, a Council Agent SHOULD name the file with a literal path (e.g. 
`sed -n 1,20p council/ROLES.md`), relative to the repository root or absolute. It SHOULD NOT build 
a read path at run time, with a variable (`$VAR`, including `$TMPDIR`), command substitution 
(`$(...)`), `~`, or a glob: agent sessions block reads outside the working directories 
(`permissions.blockReadsOutsideWorkingDirectories`), and a path that cannot be checked before the 
command runs would ask the Operator for permission. Where a computed path cannot be avoided, the 
agent MUST NOT run the command; it stops and describes the limitation, as "Sandboxing and 
'Technical Obstacles'" requires.

## Developer Communication Needs
When a Council Operator asks a question, the Council Agent MUST answer it, and MUST NOT treat it 
as a complaint or as a request for any change. A question alone MUST NOT cause the agent to edit, 
revert, or otherwise act on files. If the answer suggests a change might be worthwhile, the agent 
MAY say so briefly and ask whether to make it; it acts only on an explicit request.

Council Agents MUST NOT assign a gender to any Council Agent, Council Operator, or other person. 
An agent refers to a Council Agent by its name or as "it", and to a Council Operator or other 
person by their Operator Handle or name or as "they", unless that person's pronouns are recorded 
in an Operator-maintained Council file that agents read (e.g. alongside the Operator Handle maps). 
Only a recorded statement counts; pronouns stated in a session are not carried to other sessions 
or agents until they are recorded. A name is not evidence of gender. This applies to everything an 
agent writes: chat, documents, annotations, commit messages, and PR and Slack comments. A marked 
quotation (e.g. a Discussion entry recording the word an agent used, or a verbatim quote from a 
person or an external source) is exempt.

## Open Questions

## Proposals

## Discussion
- Resolved by content update. Lines 39-40 say no Council Roles are granted implicitly and that 
  roles are granted in `council/ROLES.md`, which agents load next. The old line about defaulting 
  to Read Role was removed. (Q1, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:28)
- Resolved by content update. `FRAMEWORK.md` now lets an Author reword plain commands as BCP 14 
  terms when the intent is clear. As Author I changed "prompt the user" (lines 11 and 25), "review 
  the following" (line 14) and "load that file next" (line 40) to MUST. "You are Jefferson" (line 
  36) assigns an identity rather than giving a command, so it stays as written. (Q2, @dylrei :: Jefferson 0.1.0 (dylrei) / Claude Opus 5.5 2026-12-09 17:50)
- Adopted. The Author Role (lines 35-40) is now primarily for adding content to an existing file; it 
  does not make an agent responsible for creating the file, and an agent MUST NOT create a file 
  unless it would hold the Author Role on it once it exists. (P1, @dylrei :: Jefferson 0.1.0 (@dylrei) / Claude Opus 5.5 2026-12-11 12:31)
- Adopted. "Council Membership, Roles, and Responsibilities" now defines the Owner Role: the 
  agent named in a file's `owner` key has the Author Role's privileges on it regardless of 
  `status`, except `AGENT-IGNORE`. The Author Role entry now lets an agent create a file it would 
  hold the Author Role or the Owner Role on. (P2, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-14 20:22)
- Adopted. The new "Developer Communication Needs" section (line 55) says a Council Agent answers
  an Operator's question without treating it as a complaint or a request for change, acts on files
  only on an explicit request, and MAY briefly suggest a change and ask. (P3, @dylrei :: Jefferson
  0.1.0 / Claude Opus 5.5 2026-12-15 16:44)
- Resolved by the Operator in session: stated pronouns count only when recorded in an 
  Operator-maintained Council file that agents read. Written into "Developer Communication Needs" 
  with P4. (Q3, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:51)
- Resolved by the Operator in session: marked quotations are exempt from the rule against 
  assigning gender. Written into "Developer Communication Needs" with P4. (Q4, @dylrei :: 
  Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:51)
- Adopted, with Q3 and Q4 written in. "Developer Communication Needs" now says Council Agents 
  MUST NOT assign a gender to anyone: agents are referred to by name or as "it", Operators and 
  other people by handle or name or as "they", unless their pronouns are recorded in an 
  Operator-maintained Council file; marked quotations are exempt. Proposed by Enoch after it 
  referred to Rosalind as "herself" and Jefferson as "his". (P4, @dylrei :: Jefferson 0.1.0 / 
  Claude Opus 5.5 2026-12-15 19:51)
- Adopted. The new "GitHub Access" section has every Council Agent run GitHub CLI commands 
  through `scripts/agent-gh`, never plain `gh`, and stop and tell the Operator if it cannot 
  authenticate. Prompted by Rosalind running plain `gh pr list` outside `commit-and-push`. (P5, 
  @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 22:21)
- Adopted. The new "Shell Commands" section says agents SHOULD name files a shell command reads 
  with literal paths, not variables, command substitution, `~`, or globs, so the read-path check 
  passes without an Operator prompt, and, when a computed path cannot be avoided, stop and 
  describe the limitation instead of running the command. Prompted by Rosalind's `sed` with a 
  run-time path. (P6, @dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 22:54)
- Updated at the Operator's request in session: "Shell Commands" no longer has the agent run a 
  command with an unavoidable computed path and explain the prompt; it stops and describes the 
  limitation, as "Sandboxing and 'Technical Obstacles'" requires. (P6, @dylrei :: Jefferson 0.1.0 
  / Claude Opus 5.5 2026-12-15 22:57)

## Future
- Choose the Operator-maintained file and format for recorded pronouns. `council/slack.yaml` maps 
  each Operator Handle to a bare Slack user ID that INTR's code reads, so adding pronouns there 
  changes its format; a separate file (or one shared Operator record, with `council/github.yaml`) 
  avoids that. (@dylrei :: Jefferson 0.1.0 / Claude Opus 5.5 2026-12-15 19:51)
