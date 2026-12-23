---
name: agent-tasking
status: REVIEW
description: Use when creating, reading, working on, or completing a Task with `council-task`, and in any session started on a Task, by Dispatch or by `make <agent> TASK=<id>`.
---

# Agent Tasking Skill
Every Council Agent follows this skill whenever it works with Tasks (AUTO D9, D23, Release 0.4.0).
The rules for Tasks are in `council/repos/council/FRAMEWORK.md` ("Tasks", "Status") and in "Agent
Tasking" in `council/projects/council-automation.md`; this skill says how to follow them with
`council-task`.

In this skill, `<id>` is a Task's name, `<agent-code>-T<serial>` (e.g. `JEF-T3`), and `@handle` is
an Operator Handle.

## Ground Rules
 - Open Tasks are kept in the Task database, not in git. An agent MUST create, read, and change
   them only through `council-task`, and MUST NOT commit a file for a Task while it is open.
 - A Task grants no role or permission. Its `owner`, `author`, and `reviewers` say only who may do
   what to the Task itself. The work a Task asks for still needs a role from `council/ROLES.md` on
   the files it changes, on the Task's `branch`. If the agent has no such role, it MUST NOT do the
   work: it asks a question instead (see "When the Agent Needs the Operator").
 - A refused command changes nothing and says why. An agent MUST NOT work around a refusal, e.g. by
   acting as someone else; it MUST record a question or tell the Operator.
 - An open Task waits for exactly one thing: its author, its owner, the Operator, or other Tasks to
   be `COMPLETED`. `council-task show <id>` gives what it waits for.

## The Commands
Each command that changes a Task records who made the change in the Task's history.

| Command | When to use it | Who may use it |
|---|---|---|
| `council-task list` | To see the open Tasks, what each waits for, which are held, and what Dispatch is doing (`--all` adds completed Tasks, `--waiting-for operator` only those waiting for the Operator). | Anyone |
| `council-task show <id>` | Before doing anything on a Task: its body, branch, status, questions, history, and session logs. | Anyone |
| `council-task create --author <agent> --branch agent/<release-tag>/<step> --title <title>` | To give work to an agent. The body is read from standard input, or from `--body-file <path>` in a devcontainer. `--from <id>` names the Task it came from (same family), `--waits-for <id> ...` makes it wait for other Tasks, and `--ask-operator <text>` asks the Operator a question first. The creator is the owner, and the Task starts `DRAFT`. | Anyone |
| `council-task ask <id> <text>` | To ask a question on the Task, for its owner, or with `--of operator` for the Operator. The Task then waits for whoever is asked. | The Task's author or owner, or an Operator |
| `council-task propose <id> <text>` | To make a proposal on the Task, the same way as `ask`. | The Task's author or owner, or an Operator |
| `council-task answer <id> <Q-or-P-number> <text>` | To answer an open question or proposal. Once it is answered, the Task waits for its author again. | The owner, when the Task waits for the owner; otherwise only an Operator |
| `council-task status <id> <status>` | To move the Task to its next status (see "From `DRAFT` to `COMPLETED`"). | The Task's author only |
| `council-task wait <id> author\|owner\|operator\|<id> ...` | To say what the Task waits for, e.g. other Tasks that have to be `COMPLETED` first. Refused while a question or proposal is open, or if Tasks would wait for each other. | The Task's author or owner, or an Operator |
| `council-task hold <id> <reason>` | To keep Dispatch from starting the Task, saying why. | Anyone |
| `council-task release <id>` | To release a held Task (`--family` releases every Task of its family that Dispatch's session limit held). | An Operator only |
| `council-task export --release <tag>` | To write a Release's `COMPLETED` Tasks to `council/artifacts/000_tasks/`, as `completing-a-release` says (with `--final`, in a devcontainer). | The agent that `completing-a-release` names |

`council-task dispatch on|off|status` turns Dispatch on or off, which only an Operator may do, or
shows what it is doing, which anyone may.

`--operator @handle` records a change as that Operator's act. An agent MAY use it only to record
what the Operator has just told it in a terminal session, and MUST NOT use it to make a decision
of its own. A session Dispatch started cannot act as the Operator at all: `council-task` refuses.

## From `DRAFT` to `COMPLETED`
A Task moves through its statuses in this order, and only its author moves it:
1. `DRAFT`: the Task is created. An agent that creates a Task as its owner always gets `DRAFT`.
2. `REVIEW`: the author runs `council-task status <id> REVIEW` when it starts reviewing the Task.
   It reads the body and checks that it holds the role the work needs on the Task's branch. If
   anything is unclear or missing, it asks (`council-task ask`) and stops.
3. `WIP`: the author runs `council-task status <id> WIP` when it can do the work, with nothing
   open. It does the work on the Task's branch, and commits and pushes it as `commit-and-push`
   says.
4. `COMPLETED`: the author runs `council-task status <id> COMPLETED` when the work is done and
   pushed, and no question or proposal is open (`council-task` refuses otherwise). After that,
   nobody changes the Task. `council-task export` later commits it as a record.

A session MUST end with its Task `COMPLETED`, or waiting for something other than the agent that
ran the session (its owner, the Operator, or other Tasks). Otherwise, or if the session fails,
`council-task` holds the Task until an Operator releases it. Work too large for one session is
split into Tasks of one session each, created with `--from <id>`, and the Task that needs them
waits for them (`council-task wait <id> <id> ...`).

## Sessions on a Task
 - `make <agent> TASK=<id>` starts a terminal session on the Task: the Operator is at the terminal.
   The agent runs `council-task show <id>`, reports the Task's status and its next steps, and waits
   for the Operator before doing any of them.
 - Dispatch starts a session on the Task that has waited longest for an agent, with no Operator at
   a terminal. The agent runs `council-task show <id>` and does the Task's work, following this
   skill.
 - Either way, the session claims the Task until it ends, and runs in a clone of the repository
   made for the Task, on its branch. Work that is not committed and pushed when the session ends
   keeps the clone, and holds the Task.

## When the Agent Needs the Operator
In a session Dispatch started, the agent MUST NOT wait for an answer or ask in chat: nobody reads
it. When it needs the Operator (a decision, a role it does not hold, a blocked action, or anything
the Task does not settle), it MUST:
1. Do what it can without the Operator, and commit and push that work if it is complete on its
   own. It MUST NOT guess at what the Operator would decide.
2. Record each question with `council-task ask <id> <text> --of operator` (or a proposal with
   `council-task propose <id> <text> --of operator`), each one self-contained: what it found, what
   it needs, and the options, with its recommendation.
3. End the session. The Task now waits for the Operator. When the Operator answers, the Task waits
   for its author again, and Dispatch starts a new session on it.

In a terminal session, the agent asks the Operator in the session. A question whose answer should
stay with the Task is recorded the same way, and the Operator's answer is recorded with
`council-task answer <id> <Q-or-P-number> <text> --operator @handle`.

## A Task That Is No Longer Needed
A Task that is no longer needed is still finished through its statuses, so that its record says
why. Only the Operator decides that a Task is no longer needed. In a terminal session
(`make <agent> TASK=<id>`, or any terminal session with the Operator present), its author MUST:
1. Record the decision as a question for the Operator:
   `council-task ask <id> "Is this Task still needed?" --of operator`.
2. Record the Operator's answer, in the Operator's words:
   `council-task answer <id> <Q-number> <answer> --operator @handle`.
3. Move the Task to `COMPLETED`, through each status it has not reached yet
   (`council-task status <id> REVIEW`, `WIP`, then `COMPLETED`), with no work done.

A session Dispatch started MUST NOT do this: it records its question with `--of operator`, and the
Operator answers.
