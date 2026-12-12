---
name: council-infrastructure
code: INFRA
status: DRAFT
description: The Project to build Council Infrastructure
---
# Council Infrastructure

## Overview
Proper Council Operations will require the use of systems and tools. This project describes 
those tools. 

## Features Needed
### GitHub Pull Request Monitoring
We need a way of "watching" GitHub pull requests targeting `agent/*` branches. 

When comments are added to a pull request or approvals added (GitHub Pull Request Events), that 
event will need to be used as input to an Agent Dispatch script.

### Slack Discussion Participation
We need a way to conduct Council Interactions over Slack.

When comments are added to a Slack channel that we are able/authorized to monitor, that 
event will need to be used as input to an Agent Dispatch script.


### Agent Dispatch
We need an Agent Dispatch Script that will "handle" GitHub Pull Request Events by using the name 
of the branch (i.e., the Methodology Step) and `ROLES.md` to determine which Agent(s) and 
Operator(s) should be engaged.

## Features In Progress

## Features Built

## Open Questions

## Proposals

## Discussion

## Future
