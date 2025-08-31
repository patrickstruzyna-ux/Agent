# Makefile for CodeMaster Testing and Development
# Provides convenient commands for testing, building, and maintaining the project

.PHONY: help install test test-unit test-integration test-e2e test-performance test-all
.PHONY: test-fast test-ci test-security test-compatibility coverage lint format
.PHONY: clean clean-test clean-build clean-pyc clean-cache docs build release
.PHONY: setup-dev setup-ci benchmark profile debug

# Default target
help:
	@echo "CodeMaster Development Commands"
	@echo "=============================="
	@echo ""
	@echo "Testing Commands:"
	@echo "  test              - Run all tests"
	@echo "  test-unit         - Run unit tests only"
	@echo "  test-integration  - Run integration tests only"
	@echo "  test-e2e          - Run end-to-end tests only"
	@echo "  test-performance  - Run performance benchmarks"
	@echo "  test-fast         - Run fast tests for development"
	@echo "  test-ci           - Run CI test suite"
	@echo "  test-security     - Run security tests"
	@echo "  test-compatibility - Run compatibility tests"
	@echo "  coverage          - Generate coverage report"
	@echo ""
	@echo "Code Quality Commands:"
	@echo "  lint              - Run all linters"
	@echo "  format            - Format code with black and isort"
	@echo "  type-check        - Run type checking with mypy"
	@echo "  security-scan     - Run security scans"
	@echo ""
	@echo "Development Commands:"
	@echo "  install           - Install dependencies"
	@echo "  setup-dev         - Setup development environment"
	@echo "  setup-ci          - Setup CI environment"
	@echo "  clean             - Clean all generated files"
	@echo "  docs              - Generate documentation"
	@echo "  build             - Build package"
	@echo "  benchmark         - Run performance benchmarks"
	@echo "  profile           - Profile application performance"
	@echo "  debug             - Run tests in debug mode"
	@echo ""

# Installation and setup
install:
	@echo "📦 Installing dependencies..."
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

setup-dev: install
	@echo "🔧 Setting up development environment..."
	pip install -e .
	pre-commit install
	@echo "✅ Development environment ready!"

setup-ci: install
	@echo "🔧 Setting up CI environment..."
	pip install pytest-cov pytest-html pytest-benchmark pytest-xdist
	pip install bandit safety semgrep
	pip install black isort flake8 mypy pylint
	@echo "✅ CI environment ready!"

# Testing commands
test: test-all

test-all:
	@echo "🧪 Running comprehensive test suite..."
	python run_comprehensive_tests.py --test-types unit integration e2e performance cli

test-unit:
	@echo "🔬 Running unit tests..."
	pytest tests/ -m "unit or not (integration or e2e or performance)" -v --tb=short

test-integration:
	@echo "🔗 Running integration tests..."
	pytest tests/test_integration_comprehensive.py -m integration -v --tb=short

test-e2e:
	@echo "🎯 Running end-to-end tests..."
	pytest tests/test_e2e_comprehensive.py -m e2e -v --tb=short -s

test-performance:
	@echo "⚡ Running performance tests..."
	pytest tests/test_performance_benchmarks.py -m performance -v --benchmark-only

test-fast:
	@echo "🚀 Running fast tests for development..."
	pytest tests/ -m "unit and not slow" -x --tb=short

test-ci:
	@echo "🔄 Running CI test suite..."
	python run_comprehensive_tests.py --test-types unit integration e2e --timeout 600

test-security:
	@echo "🔒 Running security tests..."
	python run_comprehensive_tests.py --test-types security

test-compatibility:
	@echo "🌐 Running compatibility tests..."
	python run_comprehensive_tests.py --test-types compatibility

# Coverage reporting
coverage:
	@echo "📊 Generating coverage report..."
	pytest tests/ --cov=src --cov-report=html --cov-report=xml --cov-report=term
	@echo "📄 Coverage report generated in htmlcov/"

coverage-unit:
	@echo "📊 Generating unit test coverage..."
	pytest tests/ -m "unit or not (integration or e2e or performance)" --cov=src --cov-report=html:test_reports/coverage_unit --cov-report=term

coverage-integration:
	@echo "📊 Generating integration test coverage..."
	pytest tests/test_integration_comprehensive.py --cov=src --cov-report=html:test_reports/coverage_integration --cov-report=term

# Code quality
lint: lint-flake8 lint-pylint lint-mypy

lint-flake8:
	@echo "🔍 Running flake8..."
	flake8 src/ tests/ --max-line-length=100 --extend-ignore=E203,W503

lint-pylint:
	@echo "🔍 Running pylint..."
	pylint src/ --rcfile=.pylintrc || true

lint-mypy:
	@echo "🔍 Running mypy..."
	mypy src/ --ignore-missing-imports

format:
	@echo "🎨 Formatting code..."
	black src/ tests/ --line-length=100
	isort src/ tests/ --profile black
	@echo "✅ Code formatted!"

format-check:
	@echo "🎨 Checking code format..."
	black src/ tests/ --check --line-length=100
	isort src/ tests/ --check-only --profile black

type-check:
	@echo "🔍 Running type checking..."
	mypy src/ --ignore-missing-imports --strict-optional

security-scan:
	@echo "🔒 Running security scans..."
	bandit -r src/ -f json -o test_reports/bandit_report.json || true
	safety check --json --output test_reports/safety_report.json || true
	@echo "📄 Security reports generated in test_reports/"

# Benchmarking and profiling
benchmark:
	@echo "⚡ Running performance benchmarks..."
	pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-json=test_reports/benchmark_results.json
	@echo "📊 Benchmark results saved to test_reports/benchmark_results.json"

profile:
	@echo "📈 Profiling application..."
	python -m cProfile -o test_reports/profile_stats.prof -m pytest tests/test_performance_benchmarks.py::TestAnalysisPerformance::test_analyze_large_project
	@echo "📄 Profile saved to test_reports/profile_stats.prof"

profile-view:
	@echo "📊 Viewing profile results..."
	python -c "import pstats; p = pstats.Stats('test_reports/profile_stats.prof'); p.sort_stats('cumulative').print_stats(20)"

# Debugging
debug:
	@echo "🐛 Running tests in debug mode..."
	pytest tests/ -v -s --tb=long --capture=no

debug-unit:
	@echo "🐛 Running unit tests in debug mode..."
	pytest tests/ -m "unit" -v -s --tb=long --capture=no

debug-integration:
	@echo "🐛 Running integration tests in debug mode..."
	pytest tests/test_integration_comprehensive.py -v -s --tb=long --capture=no

# Documentation
docs:
	@echo "📚 Generating documentation..."
	mkdir -p docs/build
	python -m pydoc -w src/
	mv *.html docs/build/ 2>/dev/null || true
	@echo "📄 Documentation generated in docs/build/"

docs-serve:
	@echo "🌐 Serving documentation..."
	python -m http.server 8000 --directory docs/build

# Building and packaging
build: clean
	@echo "🏗️  Building package..."
	python setup.py sdist bdist_wheel
	@echo "📦 Package built in dist/"

build-check:
	@echo "🔍 Checking package build..."
	twine check dist/*

release-test:
	@echo "🚀 Testing release to TestPyPI..."
	twine upload --repository testpypi dist/*

release:
	@echo "🚀 Releasing to PyPI..."
	twine upload dist/*

# Cleaning
clean: clean-test clean-build clean-pyc clean-cache

clean-test:
	@echo "🧹 Cleaning test files..."
	rm -rf test_reports/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	rm -rf junit_results.xml

clean-build:
	@echo "🧹 Cleaning build files..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/

clean-pyc:
	@echo "🧹 Cleaning Python cache files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

clean-cache:
	@echo "🧹 Cleaning cache files..."
	rm -rf .mypy_cache/
	rm -rf .tox/
	rm -rf .cache/

# Development utilities
watch-tests:
	@echo "👀 Watching for changes and running tests..."
	pytest-watch -- tests/ -m "unit and not slow"

install-hooks:
	@echo "🪝 Installing git hooks..."
	pre-commit install
	pre-commit install --hook-type commit-msg

update-deps:
	@echo "📦 Updating dependencies..."
	pip-compile requirements.in
	pip-compile requirements-dev.in

check-deps:
	@echo "🔍 Checking for dependency vulnerabilities..."
	safety check
	pip-audit

# CI/CD helpers
ci-install: setup-ci

ci-test:
	@echo "🔄 Running CI test pipeline..."
	make format-check
	make lint
	make test-ci
	make security-scan

ci-build:
	@echo "🏗️  Running CI build pipeline..."
	make clean
	make build
	make build-check

# Quality gates
quality-gate:
	@echo "🚪 Running quality gate checks..."
	make format-check
	make lint
	make type-check
	make test-unit
	make coverage
	make security-scan
	@echo "✅ Quality gate passed!"

# Performance monitoring
perf-baseline:
	@echo "📊 Establishing performance baseline..."
	pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-json=test_reports/performance_baseline.json
	@echo "📄 Baseline saved to test_reports/performance_baseline.json"

perf-compare:
	@echo "📊 Comparing performance against baseline..."
	pytest tests/test_performance_benchmarks.py --benchmark-only --benchmark-compare=test_reports/performance_baseline.json

# Environment info
info:
	@echo "ℹ️  Environment Information"
	@echo "==========================="
	@echo "Python version: $$(python --version)"
	@echo "Pip version: $$(pip --version)"
	@echo "Pytest version: $$(pytest --version)"
	@echo "Current directory: $$(pwd)"
	@echo "Git branch: $$(git branch --show-current 2>/dev/null || echo 'Not a git repository')"
	@echo "Git commit: $$(git rev-parse --short HEAD 2>/dev/null || echo 'Not a git repository')"

# Maintenance
maintenance:
	@echo "🔧 Running maintenance tasks..."
	make clean
	make update-deps
	make check-deps
	make format
	make test-fast
	@echo "✅ Maintenance completed!"

# Development workflow shortcuts
dev-setup: setup-dev install-hooks
	@echo "🎉 Development environment fully configured!"

dev-test: format test-fast

dev-commit: format lint test-fast
	@echo "✅ Ready to commit!"

dev-push: quality-gate
	@echo "✅ Ready to push!"

# Special targets for Windows compatibility
ifeq ($(OS),Windows_NT)
    # Windows-specific commands
    RM = del /Q /F
    RMDIR = rmdir /S /Q
    MKDIR = mkdir
else
    # Unix-specific commands
    RM = rm -f
    RMDIR = rm -rf
    MKDIR = mkdir -p
endif

# Help for specific categories
help-test:
	@echo "Testing Commands Help"
	@echo "====================="
	@echo "test-unit         - Fast unit tests for individual components"
	@echo "test-integration  - Tests for component interactions"
	@echo "test-e2e          - Full workflow tests"
	@echo "test-performance  - Performance benchmarks and load tests"
	@echo "test-fast         - Quick tests for development feedback"
	@echo "test-ci           - Full CI test suite"
	@echo "coverage          - Generate test coverage reports"

help-quality:
	@echo "Code Quality Commands Help"
	@echo "==========================="
	@echo "format            - Auto-format code with black and isort"
	@echo "format-check      - Check if code is properly formatted"
	@echo "lint              - Run all linters (flake8, pylint, mypy)"
	@echo "type-check        - Run type checking with mypy"
	@echo "security-scan     - Scan for security vulnerabilities"

help-dev:
	@echo "Development Commands Help"
	@echo "========================="
	@echo "dev-setup         - Complete development environment setup"
	@echo "dev-test          - Quick development test cycle"
	@echo "dev-commit        - Pre-commit quality checks"
	@echo "dev-push          - Pre-push quality gate"
	@echo "watch-tests       - Continuously run tests on file changes"
	@echo "debug             - Run tests in debug mode with full output"