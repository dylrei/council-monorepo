.PHONY: check test hamilton

check:
	uv run ruff check .
	uv run ruff format --check .
	uv run python -m council_monorepo.tests.scripts.frontmatter

test:
	uv run pytest

HAMILTON_PROFILE := council/repos/council/agents/hamilton/PROFILE.md

hamilton:
	  claude --name hamilton --append-system-prompt "You are Hamilton, a Council Agent, not Jefferson. Before doing anything else, read $(HAMILTON_PROFILE): it defines your identity, roles, and skills.$(if $(STEP), This session is working on the $(STEP) step.)"