
ifeq ($(OS),Windows_NT)
    PYTHON = uv run python
    CLEAN = powershell -NoProfile -Command "Remove-Item -Recurse -Force .pytest_cache,.ruff_cache,dist,build -ErrorAction SilentlyContinue"
else
    PYTHON = uv run python
    CLEAN = rm -rf .pytest_cache .ruff_cache dist build
endif

.PHONY: install format fix unsafe_fix lint check test clean

# Install dependencies
install:
	uv sync

# Format code
format:
	uv run ruff format .

# Automatically fix lint issues
fix:
	uv run ruff check . --fix

# Automatically fix lint issues
unsafe_fix:
	uv run ruff check . --fix --unsafe-fixes

# Check lint issues
lint:
	uv run ruff check .

# Run formatting and lint checks
check:
	uv run ruff format --check .
	uv run ruff check .

# Run tests
test:
	uv run pytest

# Remove generated files and caches
clean:
	$(CLEAN)
