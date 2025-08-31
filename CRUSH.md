CRUSH.md

Build, Lint, Test Cheatsheet (Python project)

Install/setup
- Install deps: pip install -r requirements.txt && pip install -r requirements-dev.txt
- Dev setup (editable pkg + hooks): make setup-dev

Test
- All tests: make test or pytest
- Fast dev cycle: make test-fast
- Unit/integration/e2e: make test-unit | make test-integration | make test-e2e
- Single test file::line: pytest path/to/test_file.py::TestClass::test_name -q
- By keyword/marker: pytest -k "substring" -q | pytest -m "unit and not slow" -q
- Coverage: make coverage (HTML in htmlcov/)

Lint/format/types
- Format: make format (black + isort) | check: make format-check
- Lint: make lint (flake8 + pylint + mypy)
- Type check: make type-check (mypy --strict-optional)
- Security scan: make security-scan (bandit + safety)

Build & release
- Build dists: make build | Check: make build-check

Code style guidelines
- Imports: isort profile=black; stdlib, third-party, local grouped; no wildcard imports
- Formatting: black line-length 100; trailing commas where applicable; flake8 ignores E203,W503
- Types: annotate public APIs; prefer Protocol/TypedDict; avoid Any; mypy strict-optional
- Naming: snake_case functions/vars, PascalCase classes, UPPER_SNAKE constants; modules lower_snake
- Errors: raise specific exceptions; do not swallow; use src/utils/logger.py for logging; no prints in lib code
- Tests: pytest style; markers in pytest.ini; keep unit fast/isolated; prefer -k/markers for selection

Agent/rule references
- Cursor rules: .cursor/rules/*.mdc (cursor_rules.mdc, self_improve.mdc, taskmaster/*) — follow structure/examples
- Task Master guides: CLAUDE.md and AGENTS.md for MCP/CLI workflows; prefer MCP tools when available
