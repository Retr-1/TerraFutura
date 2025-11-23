.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help message
	@echo "Terra Futura - Python Board Game Implementation"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

# Environment setup
.PHONY: setup
setup: ## Create venv and install dependencies
	uv venv
	uv pip install -e ".[dev]"

# Type checking
.PHONY: typecheck
typecheck: ## Run mypy strict type checking on src/ and test/
	uv run mypy src --strict
	uv run mypy test --strict

# Testing
.PHONY: test
test: ## Run all tests (unit + integration)
	uv run pytest -v --color=yes

.PHONY: test-unit
test-unit: ## Run only unit tests
	uv run pytest -v --color=yes test/ --ignore=test/test_integration/

.PHONY: test-integration
test-integration: ## Run only integration tests
	uv run pytest -v --color=yes test/test_integration/

.PHONY: test-cov
test-cov: ## Run tests with coverage report
	uv run pytest -v --color=yes --cov=src --cov-report=term-missing

# Combined check (legacy compatibility)
.PHONY: check_and_test
check_and_test: typecheck test ## Run typecheck + all tests (legacy)

.PHONY: check
check: typecheck test ## Run typecheck + all tests

# Code quality
.PHONY: lint
lint: ## Run pylint on src/ and test/
	uv run pylint src/
	uv run pylint test/

.PHONY: format
format: ## Auto-format code with autopep8
	uv run autopep8 -i -r src/
	uv run autopep8 -i -r test/

# Clean
.PHONY: clean
clean: ## Remove cache files and directories
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .mypy_cache
	rm -rf .pytest_cache

# Development workflow
.PHONY: dev
dev: clean typecheck test ## Full dev workflow: clean + typecheck + test

##################################################################################
# CI simulation - run exactly what GitHub Actions runs
##################################################################################
.PHONY: ci-mypy
ci-mypy: ## Run mypy checks (matches GitHub Actions mypy job)
	uv run mypy src --strict
	# uv run mypy test --strict

.PHONY: ci-lint
ci-lint: ## Run pylint checks (matches GitHub Actions lint job)
	uv run pylint src/
	# uv run pylint test/

.PHONY: ci-test
ci-test: ## Run tests (matches GitHub Actions test job)
	uv run pytest -v --color=yes

.PHONY: ci
ci: ci-mypy ci-lint ci-test ## Run all CI checks locally

.PHONY: FORCE
FORCE:
