# CodeMaster Comprehensive Testing Suite

This document provides a complete guide to the testing infrastructure for the CodeMaster project, including setup, execution, and maintenance of all test types.

## 📋 Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Test Types](#test-types)
- [Setup and Installation](#setup-and-installation)
- [Running Tests](#running-tests)
- [Test Configuration](#test-configuration)
- [Coverage Reports](#coverage-reports)
- [Performance Benchmarks](#performance-benchmarks)
- [CI/CD Integration](#cicd-integration)
- [Writing Tests](#writing-tests)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)

## 🎯 Overview

The CodeMaster testing suite provides comprehensive coverage across multiple dimensions:

- **Unit Tests**: Individual component testing
- **Integration Tests**: Component interaction testing
- **End-to-End Tests**: Complete workflow testing
- **Performance Tests**: Benchmarking and load testing
- **Security Tests**: Vulnerability scanning
- **Compatibility Tests**: Cross-platform verification
- **CLI Tests**: Command-line interface testing

### Test Statistics

```
📊 Test Coverage Overview
├── Unit Tests: 150+ tests
├── Integration Tests: 50+ tests
├── E2E Tests: 30+ tests
├── Performance Tests: 25+ benchmarks
├── Security Tests: 10+ scans
└── CLI Tests: 15+ commands
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install development dependencies
make install
# or
pip install -r requirements-dev.txt
```

### 2. Run All Tests

```bash
# Run comprehensive test suite
make test
# or
python run_comprehensive_tests.py
```

### 3. View Results

```bash
# Open HTML report
open test_reports/test_report.html
```

## 🧪 Test Types

### Unit Tests

**Purpose**: Test individual components in isolation

```bash
# Run unit tests
make test-unit
pytest tests/ -m "unit"
```

**Coverage**: Core modules, utilities, analyzers, generators

**Files**:
- `tests/test_*.py` (excluding integration/e2e/performance)
- Focus on `src/` module testing

### Integration Tests

**Purpose**: Test component interactions and workflows

```bash
# Run integration tests
make test-integration
pytest tests/test_integration_comprehensive.py
```

**Coverage**: 
- Analyzer + Refactoring Engine integration
- Configuration + Core components
- File I/O + Processing pipelines

**Key Test Classes**:
- `TestAnalyzerIntegration`
- `TestRefactoringWorkflow`
- `TestConfigurationIntegration`

### End-to-End Tests

**Purpose**: Test complete user workflows

```bash
# Run E2E tests
make test-e2e
pytest tests/test_e2e_comprehensive.py
```

**Scenarios**:
- Complete project analysis
- Full refactoring workflows
- CLI command sequences
- Error handling and recovery

### Performance Tests

**Purpose**: Benchmark performance and detect regressions

```bash
# Run performance tests
make test-performance
pytest tests/test_performance_benchmarks.py --benchmark-only
```

**Metrics**:
- Execution time
- Memory usage
- CPU utilization
- Scalability limits

### Security Tests

**Purpose**: Identify security vulnerabilities

```bash
# Run security tests
make test-security
bandit -r src/
safety check
```

**Tools**:
- Bandit (Python security linter)
- Safety (dependency vulnerability scanner)
- Custom security test cases

### CLI Tests

**Purpose**: Test command-line interface

```bash
# Run CLI tests
make test-cli
python run_comprehensive_tests.py --test-types cli
```

**Commands Tested**:
- `analyze`, `refactor`, `generate`
- Help and version commands
- Error handling and validation

## ⚙️ Setup and Installation

### Development Environment

```bash
# Complete development setup
make dev-setup
```

This command:
1. Installs all dependencies
2. Sets up pre-commit hooks
3. Configures development tools
4. Initializes test environment

### CI Environment

```bash
# CI environment setup
make setup-ci
```

### Manual Setup

```bash
# 1. Install Python dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 2. Install package in development mode
pip install -e .

# 3. Install pre-commit hooks
pre-commit install

# 4. Verify installation
pytest --version
black --version
```

## 🏃 Running Tests

### Using Make Commands

```bash
# Quick development tests
make test-fast

# Full test suite
make test-all

# Specific test types
make test-unit
make test-integration
make test-e2e
make test-performance

# With coverage
make coverage
```

### Using Pytest Directly

```bash
# Run all tests
pytest

# Run with markers
pytest -m "unit"
pytest -m "integration"
pytest -m "e2e"
pytest -m "performance"

# Run specific files
pytest tests/test_core.py
pytest tests/test_integration_comprehensive.py

# Run with options
pytest -v --tb=short
pytest -x  # Stop on first failure
pytest -s  # Don't capture output
```

### Using the Comprehensive Test Runner

```bash
# Run all test types
python run_comprehensive_tests.py

# Run specific test types
python run_comprehensive_tests.py --test-types unit integration

# Configure options
python run_comprehensive_tests.py --timeout 600 --no-coverage

# Output to specific directory
python run_comprehensive_tests.py --output-dir custom_reports
```

### Parallel Testing

```bash
# Run tests in parallel
pytest -n auto  # Auto-detect CPU cores
pytest -n 4     # Use 4 workers

# Parallel with coverage
pytest -n auto --cov=src
```

## 📊 Test Configuration

### Pytest Configuration (`pytest.ini`)

```ini
[tool:pytest]
testpaths = tests generated_tests
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
    --color=yes

markers =
    unit: Unit tests
    integration: Integration tests
    e2e: End-to-end tests
    performance: Performance tests
    slow: Slow tests
    security: Security tests
```

### Test Configuration (`test_config.yaml`)

The `test_config.yaml` file provides comprehensive configuration for:

- Test environments (development, CI, production)
- Test suite settings
- Coverage thresholds
- Performance baselines
- Reporting options

### Environment Variables

```bash
# Test environment
export TEST_ENV=development

# Coverage settings
export COVERAGE_THRESHOLD=80

# Performance settings
export PERFORMANCE_BASELINE=1.0

# Debug mode
export DEBUG_TESTS=true
```

## 📈 Coverage Reports

### Generate Coverage Reports

```bash
# HTML coverage report
make coverage
open htmlcov/index.html

# Terminal coverage report
pytest --cov=src --cov-report=term

# XML coverage report (for CI)
pytest --cov=src --cov-report=xml
```

### Coverage Thresholds

- **Unit Tests**: 90% minimum
- **Integration Tests**: 80% minimum
- **Overall**: 85% minimum

### Coverage Exclusions

```python
# Exclude from coverage
def debug_function():  # pragma: no cover
    pass

if __name__ == "__main__":  # pragma: no cover
    main()
```

## ⚡ Performance Benchmarks

### Running Benchmarks

```bash
# Run all benchmarks
make benchmark

# Run specific benchmark
pytest tests/test_performance_benchmarks.py::TestAnalysisPerformance::test_analyze_large_project --benchmark-only

# Compare with baseline
pytest --benchmark-compare=test_reports/performance_baseline.json
```

### Benchmark Results

Benchmarks are saved to:
- `test_reports/benchmark_results.json`
- `test_reports/benchmark_histogram.svg`

### Performance Baselines

```bash
# Establish baseline
make perf-baseline

# Compare against baseline
make perf-compare
```

## 🔄 CI/CD Integration

### GitHub Actions

The `.github/workflows/ci.yml` file provides:

- Multi-OS testing (Ubuntu, Windows, macOS)
- Multi-Python version testing (3.8, 3.9, 3.10, 3.11)
- Automated security scanning
- Code quality checks
- Performance regression detection

### CI Commands

```bash
# Run CI test pipeline
make ci-test

# Run CI build pipeline
make ci-build

# Quality gate checks
make quality-gate
```

### Artifacts

CI generates the following artifacts:
- Test reports (HTML, XML, JSON)
- Coverage reports
- Security scan results
- Performance benchmarks
- Build packages

## ✍️ Writing Tests

### Test Structure

```python
# tests/test_example.py
import pytest
from src.core import ExampleClass

class TestExampleClass:
    """Test suite for ExampleClass."""
    
    def setup_method(self):
        """Setup for each test method."""
        self.example = ExampleClass()
    
    def test_basic_functionality(self):
        """Test basic functionality."""
        result = self.example.process("input")
        assert result == "expected_output"
    
    @pytest.mark.parametrize("input_val,expected", [
        ("test1", "result1"),
        ("test2", "result2"),
    ])
    def test_parametrized(self, input_val, expected):
        """Test with multiple parameters."""
        result = self.example.process(input_val)
        assert result == expected
    
    @pytest.mark.slow
    def test_slow_operation(self):
        """Test that takes a long time."""
        result = self.example.slow_process()
        assert result is not None
```

### Test Markers

```python
# Mark test types
@pytest.mark.unit
@pytest.mark.integration
@pytest.mark.e2e
@pytest.mark.performance
@pytest.mark.slow
@pytest.mark.security
```

### Fixtures

```python
# Use shared fixtures from conftest.py
def test_with_temp_dir(temp_dir):
    """Test using temporary directory fixture."""
    assert temp_dir.exists()

def test_with_sample_code(sample_python_code):
    """Test using sample code fixture."""
    assert "def" in sample_python_code
```

### Mocking

```python
from unittest.mock import Mock, patch

def test_with_mock(mocker):
    """Test using pytest-mock."""
    mock_function = mocker.patch('src.core.external_function')
    mock_function.return_value = "mocked_result"
    
    result = function_under_test()
    assert result == "expected_result"
    mock_function.assert_called_once()
```

### Performance Tests

```python
def test_performance(benchmark):
    """Benchmark a function."""
    result = benchmark(function_to_benchmark, arg1, arg2)
    assert result is not None

def test_memory_usage():
    """Test memory usage."""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    memory_before = process.memory_info().rss
    
    # Run memory-intensive operation
    large_operation()
    
    memory_after = process.memory_info().rss
    memory_increase = memory_after - memory_before
    
    # Assert memory increase is within acceptable limits
    assert memory_increase < 100 * 1024 * 1024  # 100MB
```

## 🔧 Troubleshooting

### Common Issues

#### Tests Fail to Import Modules

```bash
# Ensure src is in Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"

# Or install in development mode
pip install -e .
```

#### Slow Test Execution

```bash
# Run only fast tests
pytest -m "not slow"

# Use parallel execution
pytest -n auto

# Profile test execution
pytest --durations=10
```

#### Coverage Issues

```bash
# Debug coverage
pytest --cov=src --cov-report=term-missing

# Check coverage configuration
cat .coveragerc
```

#### Memory Issues

```bash
# Monitor memory usage
pytest --memray

# Limit memory per test
pytest --maxfail=1 --tb=short
```

### Debug Mode

```bash
# Run tests in debug mode
make debug

# Debug specific test
pytest tests/test_example.py::test_function -s -vv --tb=long

# Use debugger
pytest --pdb
```

### Logging

```bash
# Enable logging
pytest --log-cli-level=DEBUG

# Capture logs
pytest --log-file=test.log
```

## 📚 Best Practices

### Test Organization

1. **Mirror source structure**: Test files should mirror the source code structure
2. **Use descriptive names**: Test names should clearly describe what is being tested
3. **Group related tests**: Use test classes to group related functionality
4. **Use fixtures**: Leverage pytest fixtures for setup and teardown

### Test Quality

1. **Test one thing**: Each test should focus on a single aspect
2. **Use assertions**: Make assertions clear and specific
3. **Handle edge cases**: Test boundary conditions and error cases
4. **Mock external dependencies**: Isolate units under test

### Performance

1. **Mark slow tests**: Use `@pytest.mark.slow` for time-consuming tests
2. **Use parallel execution**: Run independent tests in parallel
3. **Profile regularly**: Monitor test execution time
4. **Optimize fixtures**: Reuse expensive setup operations

### Maintenance

1. **Keep tests updated**: Update tests when code changes
2. **Remove obsolete tests**: Clean up tests for removed functionality
3. **Review coverage**: Regularly check and improve test coverage
4. **Document test intent**: Add docstrings to complex tests

### CI/CD

1. **Fast feedback**: Prioritize fast tests in CI
2. **Comprehensive nightly**: Run full test suite nightly
3. **Quality gates**: Enforce coverage and quality thresholds
4. **Artifact preservation**: Save test reports and logs

## 📞 Support

For questions or issues with the testing suite:

1. Check this documentation
2. Review test configuration files
3. Check CI logs for detailed error information
4. Run tests locally with debug flags
5. Create an issue with detailed reproduction steps

## 🔄 Continuous Improvement

The testing suite is continuously improved through:

- Regular review of test coverage
- Performance benchmark monitoring
- Security vulnerability scanning
- Developer feedback integration
- Best practice updates

---

**Happy Testing! 🧪✨**