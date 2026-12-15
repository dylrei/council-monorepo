---
name: boundaries
status: DRAFT
description: Establishes boundaries between interacting or overlapping Projects and how agents 
  apply them.
---

# Project Boundaries

## How to Use This File
A boundary says which Project owns a responsibility that more than one Project touches. 

This file is the canonical place where boundaries are recorded, though boundaries MAY be refined by 
Design Choices. When Design Choices that include boundary-refining decisions are Accepted, their 
decisions MUST be recorded in this document.

Each boundary appears once, as a heading under "Boundaries" that names the Projects it covers by 
their `code` (e.g. `INFRA / INTR`).

When working on a Project, a Council Agent:
  - MUST apply every boundary whose heading includes that Project's `code`.
  - MUST NOT plan, propose, or build work that a boundary assigns to another
    Project. If that work is needed, the agent SHOULD raise it with the Operator as a need of 
    the owning Project.
  - MUST NOT record a boundary anywhere else (except Design Choices, as noted above). If it finds 
    one in another file, it SHOULD raise it with the Operator so it can be moved here.
  - SHOULD raise with the Operator any responsibility that more than one Project touches and no
    boundary covers, as a possible new boundary, rather than deciding ownership itself.
  - MUST treat this file as authoritative if a Project file contradicts it.

## Boundaries
### INFRA / INTR 
  - INFRA owns receiving and routing events
  - INTR owns the conversation and its rules once an agent is engaged
  - INFRA owns the Slack Socket Mode connection, the Slack adapter, the Event, and the Router
    (refined by INFRA D6 and INTR D9, Release 0.1.0)
  - INTR owns posting to Slack, the Operator Handle to Slack user ID map, and the approval rules
  - INTR's `await` command is built on an INFRA Subscription
