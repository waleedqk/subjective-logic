# Development tasks, run through uv (https://docs.astral.sh/uv/).
# The virtual environment lives outside the repo; override with: make VENV=/path/to/venv <target>
VENV ?= $(HOME)/uv_venvs/sl_venv
export UV_PROJECT_ENVIRONMENT := $(VENV)

.PHONY: help install test format build update clean

help:  ## Show the available targets
	@grep -E '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-8s %s\n", $$1, $$2}'

install:  ## Create or sync the venv with the locked dependencies
	uv sync

test: install  ## Run the tests with coverage
	uv run pytest --cov=subjective_logic --cov-report=term-missing

format: install  ## Format the code with black
	uv run black src tests

build:  ## Build the sdist and wheel into dist/
	uv build

update:  ## Upgrade all dependencies to their latest allowed versions and re-sync
	uv lock --upgrade
	uv sync

clean:  ## Remove build and test artifacts (keeps the venv)
	rm -rf dist build .pytest_cache .coverage src/*.egg-info
