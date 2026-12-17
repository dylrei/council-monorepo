.PHONY: check test test-gha complete-release setup start exec hamilton rosalind jefferson enoch

check:
	uv run ruff check .
	uv run ruff format --check .
	uv run python -m council_monorepo.tests.scripts.frontmatter

test:
	uv run pytest


# Unimplemented requirement tests fail the CI gate, except on a pull request into a branch other than
# main: GitHub Actions sets GITHUB_BASE_REF only for pull requests.
RUNXFAIL := $(if $(filter-out main,$(GITHUB_BASE_REF)),,--runxfail)

## test-gha: CI gate (GitHub Actions): locked sync, requirement checks, pre-commit hooks, then
## tests with unimplemented requirement tests failing (--runxfail), except on a pull request into
## a branch other than main. Cheapest checks run first.
test-gha:
	uv sync --locked
	$(MAKE) check
	uv run pre-commit run --all-files
	uv run pytest $(RUNXFAIL) --cov=src --cov-report=xml


complete-release:
	@test -n "$(TAG)" || { echo "usage: make complete-release TAG=<release-tag>" >&2; exit 2; }
	uv run python -m council_monorepo.complete_release $(TAG)$(if $(WORKTREE), --worktree $(WORKTREE))

## setup: render .devcontainer/compose.local.yaml, which git ignores, from environment variables
## (AUTO R9)
setup:
	uv run python -m council_monorepo.devcontainer_setup

# Devcontainer <n> is compose project council-<n>, from the one rendered compose file (AUTO R10).
INDEX ?= 0
COMPOSE_LOCAL := .devcontainer/compose.local.yaml
COMPOSE = COUNCIL_INDEX=$(INDEX) docker compose -f $(COMPOSE_LOCAL) -p council-$(INDEX)
# Fails, naming `make start`, unless devcontainer $(INDEX) is running (Requirements, "Terms").
REQUIRE_RUNNING = test -n "$$($(COMPOSE) ps --status running --quiet devcontainer 2>/dev/null)" \
	|| { echo "devcontainer $(INDEX) is not running; start it with: make start INDEX=$(INDEX)" >&2; exit 1; }

## start: build the image if needed and start devcontainer INDEX (default 0) (AUTO R10)
start:
	@test -f $(COMPOSE_LOCAL) || { echo "$(COMPOSE_LOCAL) does not exist; run make setup first" >&2; exit 1; }
	$(COMPOSE) up --detach --build devcontainer

## exec: open a shell, as council, in running devcontainer INDEX (default 0) (AUTO R14)
exec:
	@$(REQUIRE_RUNNING)
	$(COMPOSE) exec -u council devcontainer bash

HAMILTON_PROFILE := council/repos/council/agents/hamilton/PROFILE.md

hamilton:
	claude --name hamilton --settings .claude/hamilton-settings.json --append-system-prompt "You are Hamilton, a Council Agent. Before doing anything else, read $(HAMILTON_PROFILE): it defines your identity, roles, and skills.$(if $(STEP), This session is working on the $(STEP) step.)" $(if $(STEP),"Proceed with the $(STEP) step")

ROSALIND_PROFILE := council/repos/council/agents/rosalind/PROFILE.md

rosalind:
	claude --name rosalind --settings .claude/rosalind-settings.json --append-system-prompt "You are Rosalind, a Council Agent. Before doing anything else, read $(ROSALIND_PROFILE): it defines your identity, roles, and skills.$(if $(STEP), This session is working on the $(STEP) step.)" $(if $(STEP),"Proceed with the $(STEP) step")

JEFFERSON_PROFILE := council/repos/council/agents/jefferson/PROFILE.md

jefferson:
	claude --name jefferson --settings .claude/jefferson-settings.json --append-system-prompt "You are Jefferson, a Council Agent. Before doing anything else, read $(JEFFERSON_PROFILE): it defines your identity, roles, and skills."

ENOCH_PROFILE := council/repos/council/agents/enoch/PROFILE.md

enoch:
	claude --name enoch --settings .claude/enoch-settings.json --append-system-prompt "You are Enoch, a Council Agent. Before doing anything else, read $(ENOCH_PROFILE): it defines your identity, roles, and skills."
