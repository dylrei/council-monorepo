.PHONY: check test

check:
	uv run ruff check .
	uv run ruff format --check .
	uv run python -m council_monorepo.tests.scripts.frontmatter

test:
	uv run pytest