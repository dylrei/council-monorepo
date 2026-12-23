.PHONY: check test test-gha complete-release setup start exec copy dispatch-on dispatch-off remove hamilton rosalind jefferson enoch

# `make remove` (AUTO R24) is guarded before anything else is read: INDEX must be exactly 99, read
# without expanding it, and no command-line SHELL or `$` in a value make expands while reading
# this file may change what it runs. Its recipe uses literal commands, so other variables cannot.
ifneq ($(filter remove,$(MAKECMDGOALS)),)
ifneq ($(value INDEX),99)
$(error make remove: only the staging devcontainer, INDEX=99, can be removed)
endif
ifeq ($(origin SHELL),command line)
$(error make remove: SHELL cannot be set; only `make remove INDEX=99` removes the staging devcontainer, 99)
endif
ifneq ($(findstring $$,$(value LOCAL)$(value STEP)$(value TASK)$(value GITHUB_BASE_REF)),)
$(error make remove: LOCAL, STEP, TASK, and GITHUB_BASE_REF cannot contain `$$`; only `make remove INDEX=99` removes the staging devcontainer, 99)
endif
endif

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
# Keep Docker Desktop hints out of every target (AUTO P72).
export DOCKER_CLI_HINTS := false
# The Task volumes every devcontainer shares, except the staging one, 99 (AUTO 0.4.0 R13).
TASK_VOLUMES = $(if $(filter 99,$(INDEX)),council-99-task,council-task)
COMPOSE = COUNCIL_INDEX=$(INDEX) COUNCIL_TASKS_VOLUME=$(TASK_VOLUMES)s \
	COUNCIL_TASK_CLONES_VOLUME=$(TASK_VOLUMES)-clones docker compose -f $(COMPOSE_LOCAL) -p council-$(INDEX)
REQUIRE_DOCKER = command -v docker >/dev/null 2>&1 \
	|| { echo "docker was not found: run make $@ on the host, with Docker installed" >&2; exit 1; }
# Fails, naming `make start`, unless devcontainer $(INDEX) is running (Requirements, "Terms"), and
# shows any error `docker compose ps` gives (AUTO 0.4.0 R4).
REQUIRE_RUNNING = $(REQUIRE_DOCKER); \
	running="$$($(COMPOSE) ps --status running --quiet devcontainer)" \
	|| { echo "make $@: docker compose ps failed, as shown above" >&2; exit 1; }; \
	test -n "$$running" \
	|| { echo "devcontainer $(INDEX) is not running; start it with: make start INDEX=$(INDEX)" >&2; exit 1; }

## start: build the image if needed and start devcontainer INDEX (default 0) (AUTO R10)
start:
	@$(REQUIRE_DOCKER)
	@test -f $(COMPOSE_LOCAL) || { echo "$(COMPOSE_LOCAL) does not exist; run make setup first" >&2; exit 1; }
	$(COMPOSE) up --detach --build devcontainer

## exec: open a shell, as council, in running devcontainer INDEX (default 0) (AUTO R14)
exec:
	@$(REQUIRE_RUNNING)
	$(COMPOSE) exec -u council devcontainer bash

## copy: put the text `/copy` last saved in running devcontainer INDEX (default 0) on this host's
## clipboard (AUTO 0.4.0 R6). Claude Code 2.1.352 saves a whole response in
## /tmp/claude-<uid>/response.md and a code block in copy.<type> beside it; the newest is copied.
copy:
	@$(REQUIRE_RUNNING)
	@command -v pbcopy >/dev/null 2>&1 \
	|| { echo "make copy supports only macOS: pbcopy was not found" >&2; exit 1; }
	@saved="$$(mktemp)" && trap 'rm -f "$$saved"' EXIT && \
	{ $(COMPOSE) exec -T -u council devcontainer \
		sh -c 'cd "/tmp/claude-$$(id -u)" && cat "$$(ls -td copy.* response.md 2>/dev/null | head -n 1)"' \
		> "$$saved" \
	|| { echo "nothing to copy: use /copy in a session in devcontainer $(INDEX) first" >&2; exit 1; }; } && \
	LC_CTYPE=UTF-8 pbcopy < "$$saved"

## dispatch-on, dispatch-off: turn Dispatch on or off in devcontainer INDEX, 0 (default) or 99. With
## off, its running session finishes, unless NOW=1 ends it and holds its Task (AUTO 0.4.0 R54, R57)
dispatch-on dispatch-off:
	@case '$(INDEX)' in 0|99) ;; \
	*) echo "Dispatch runs only in devcontainers 0 and 99, not in $(INDEX)" >&2; exit 1 ;; esac
	@$(REQUIRE_RUNNING)
	$(COMPOSE) exec -u council -w $(CLONE) devcontainer \
		council-task dispatch $(@:dispatch-%=%) $(if $(filter 1,$(NOW)),--now)

## remove: remove the staging devcontainer (INDEX=99, and no other), its clone volume, and its Tasks
## with their logs and clones, keeping its Claude login volume (AUTO R24, 0.4.0 R19, R37)
remove:
	@command -v docker >/dev/null 2>&1 \
	|| { echo "docker was not found: run make remove on the host, with Docker installed" >&2; exit 1; }
	COUNCIL_INDEX=99 docker compose -f .devcontainer/compose.local.yaml -p council-99 down
	docker volume rm council-99-clone council-99-tasks council-99-task-clones

# Agent sessions (AUTO R17-R19, R23). With LOCAL=0 (the default) a session runs in running
# devcontainer INDEX, in its clone, as council; LOCAL=1 runs it in this directory, and only
# Jefferson and Enoch may use it. COUNCIL_AGENT tells council-task who acts (AUTO 0.4.0 R18).
# Enoch always starts through the launcher (scripts/launch-agent).
LOCAL ?= 0
CLONE := /workspace/council-monorepo
AGENT_NAME_hamilton := Hamilton
AGENT_NAME_rosalind := Rosalind
AGENT_NAME_jefferson := Jefferson
AGENT_NAME_enoch := Enoch
# $(call session,<agent>,<step>): the agent's claude command line, the same on the host and in a
# devcontainer.
session = claude --name $(1) --settings .claude/$(1)-settings.json --append-system-prompt "You are $(AGENT_NAME_$(1)), a Council Agent. Before doing anything else, read council/repos/council/agents/$(1)/PROFILE.md: it defines your identity, roles, and skills.$(if $(2), This session is working on the $(2) step.)" $(if $(2),"Proceed with the $(2) step")
IN_DEVCONTAINER = $(COMPOSE) exec -u council -w $(CLONE) $(EXEC_ENV) -e COUNCIL_AGENT=$@ \
	devcontainer
# With TASK=<id>, the session works on that Task, in the Task's clone (AUTO 0.4.0 R32, R35).
CHECK_TASK = test -z '$(TASK)' || { \
	test '$(LOCAL)' != 1 \
	|| { echo "a session on a Task runs in a devcontainer, so without LOCAL=1: make $@ TASK=$(TASK)" >&2; exit 1; }; \
	test -z '$(STEP)' \
	|| { echo "use STEP or TASK, not both: a Task names its own branch" >&2; exit 1; }; }
# $(call in_devcontainer,<command line>): the session on TASK or, without one, <command line>.
in_devcontainer = $(IN_DEVCONTAINER) $(if $(TASK),council-task-session $@ '$(TASK)',$(1))
LOCAL_ONLY_FOR = echo "LOCAL=1 is only for Jefferson and Enoch; make $@ runs in a devcontainer (make start INDEX=<n>)" >&2; exit 1

hamilton rosalind:
	@$(CHECK_TASK)
	@test "$(LOCAL)" != 1 || { $(LOCAL_ONLY_FOR); }
	@$(REQUIRE_RUNNING)
	$(call in_devcontainer,$(call session,$@,$(STEP)))

jefferson:
	@$(CHECK_TASK)
ifeq ($(LOCAL),1)
	COUNCIL_AGENT=jefferson $(call session,jefferson,)
else
	@$(REQUIRE_RUNNING)
	$(call in_devcontainer,$(call session,jefferson,))
endif

# Enoch's usage cache on the host (AUTO R21), unless COUNCIL_USAGE_CACHE is already set. In a
# devcontainer, COUNCIL_USAGE_CACHE=<path> names a cache there for this one command (AUTO 0.4.0 R5).
enoch: EXEC_ENV = $(if $(value COUNCIL_USAGE_CACHE),-e COUNCIL_USAGE_CACHE)
enoch:
	@$(CHECK_TASK)
ifeq ($(LOCAL),1)
	@mkdir -p .usage-cache
	COUNCIL_USAGE_CACHE="$${COUNCIL_USAGE_CACHE:-.usage-cache/usage.json}" COUNCIL_AGENT=enoch \
	scripts/launch-agent enoch -- $(call session,enoch,)
else
	@$(REQUIRE_RUNNING)
	$(call in_devcontainer,$(CLONE)/scripts/launch-agent enoch -- $(call session,enoch,))
endif
