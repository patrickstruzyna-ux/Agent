"""Pytest configuration and shared fixtures for CodeMaster testing."""

import os
import sys
import tempfile
import shutil
import pytest
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
from typing import Dict, Any, List, Generator
import json
import logging

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import core modules
from src.core.refactoring import RefactoringEngine, CodeSmellDetector
from src.core.analyzer import ProjectAnalyzer
from src.core.code_generator import CodeGenerator
from src.core.interfaces import Language
from src.core.config import ConfigurationManager
from src.utils.logger import setup_logger

# Test data directory
TEST_DATA_DIR = Path(__file__).parent / "test_data"
TEST_DATA_DIR.mkdir(exist_ok=True)

# Configure logging for tests
logging.getLogger().setLevel(logging.WARNING)


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Provide path to test data directory."""
    return TEST_DATA_DIR


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    try:
        yield temp_path
    finally:
        if temp_path.exists():
            shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def temp_project_dir(temp_dir: Path) -> Path:
    """Create a temporary project directory with basic structure."""
    project_dir = temp_dir / "test_project"
    project_dir.mkdir()
    
    # Create basic project structure
    (project_dir / "src").mkdir()
    (project_dir / "tests").mkdir()
    (project_dir / "docs").mkdir()
    
    # Create basic files
    (project_dir / "README.md").write_text("# Test Project")
    (project_dir / "requirements.txt").write_text("pytest>=6.0")
    (project_dir / "setup.py").write_text(
        'from setuptools import setup\n'
        'setup(name="test_project", version="0.1.0")'
    )
    
    return project_dir


@pytest.fixture
def sample_python_code() -> str:
    """Provide sample Python code for testing."""
    return '''
def calculate_total(items):
    """Calculate total price of items."""
    total = 0
    for item in items:
        if item.get('price') and item.get('quantity'):
            total += item['price'] * item['quantity']
    return total

class ShoppingCart:
    def __init__(self):
        self.items = []
    
    def add_item(self, item):
        self.items.append(item)
    
    def get_total(self):
        return calculate_total(self.items)
'''


@pytest.fixture
def sample_javascript_code() -> str:
    """Provide sample JavaScript code for testing."""
    return '''
function calculateTotal(items) {
    let total = 0;
    for (let i = 0; i < items.length; i++) {
        if (items[i].price && items[i].quantity) {
            total += items[i].price * items[i].quantity;
        }
    }
    return total;
}

class ShoppingCart {
    constructor() {
        this.items = [];
    }
    
    addItem(item) {
        this.items.push(item);
    }
    
    getTotal() {
        return calculateTotal(this.items);
    }
}
'''


@pytest.fixture
def complex_python_code() -> str:
    """Provide complex Python code with multiple code smells."""
    return '''
def very_long_function_with_many_parameters(a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p):
    """This function has too many parameters and is too long."""
    result = 0
    
    # Nested conditions (high complexity)
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        result = a + b + c + d + e
                    else:
                        result = a + b + c + d
                else:
                    result = a + b + c
            else:
                result = a + b
        else:
            result = a
    
    # Duplicate code block 1
    temp_list = []
    for item in [f, g, h]:
        if item is not None:
            temp_list.append(item * 2)
    
    # Duplicate code block 2 (similar to above)
    temp_list2 = []
    for item in [i, j, k]:
        if item is not None:
            temp_list2.append(item * 2)
    
    # More complexity
    for x in range(100):
        for y in range(100):
            if x * y > 1000:
                result += 1
    
    return result + sum(temp_list) + sum(temp_list2)

class LargeClass:
    """A class with too many methods and responsibilities."""
    
    def __init__(self):
        self.data = {}
        self.cache = {}
        self.config = {}
        self.state = {}
    
    def method1(self): pass
    def method2(self): pass
    def method3(self): pass
    def method4(self): pass
    def method5(self): pass
    def method6(self): pass
    def method7(self): pass
    def method8(self): pass
    def method9(self): pass
    def method10(self): pass
    def method11(self): pass
    def method12(self): pass
    def method13(self): pass
    def method14(self): pass
    def method15(self): pass
    def method16(self): pass
    def method17(self): pass
    def method18(self): pass
    def method19(self): pass
    def method20(self): pass
'''


@pytest.fixture
def refactoring_engine() -> RefactoringEngine:
    """Provide a RefactoringEngine instance."""
    return RefactoringEngine()


@pytest.fixture
def code_smell_detector() -> CodeSmellDetector:
    """Provide a CodeSmellDetector instance."""
    return CodeSmellDetector()


@pytest.fixture
def project_analyzer() -> ProjectAnalyzer:
    """Provide a ProjectAnalyzer instance."""
    return ProjectAnalyzer()


@pytest.fixture
def code_generator() -> CodeGenerator:
    """Provide a CodeGenerator instance."""
    return CodeGenerator()


@pytest.fixture
def config_manager(temp_dir: Path) -> ConfigurationManager:
    """Provide a ConfigurationManager instance with temp config."""
    config_file = temp_dir / "test_config.json"
    return ConfigurationManager(str(config_file))


@pytest.fixture
def mock_file_system():
    """Mock file system operations."""
    with patch('builtins.open'), \
         patch('os.path.exists'), \
         patch('os.makedirs'), \
         patch('shutil.copy2'), \
         patch('shutil.move') as mocks:
        yield mocks


@pytest.fixture
def sample_project_structure() -> Dict[str, Any]:
    """Provide sample project structure data."""
    return {
        "name": "sample_project",
        "type": "python",
        "files": [
            "src/main.py",
            "src/utils.py",
            "tests/test_main.py",
            "requirements.txt",
            "setup.py",
            "README.md"
        ],
        "dependencies": [
            "requests",
            "click",
            "pytest"
        ],
        "metrics": {
            "lines_of_code": 1500,
            "test_coverage": 85.5,
            "complexity": 12.3
        }
    }


@pytest.fixture
def performance_test_data() -> Dict[str, List[str]]:
    """Provide test data for performance benchmarks."""
    return {
        "small_files": [f"# Small file {i}\nprint('hello')" for i in range(10)],
        "medium_files": [f"# Medium file {i}\n" + "def func(): pass\n" * 100 for i in range(5)],
        "large_files": [f"# Large file {i}\n" + "class Test: pass\n" * 1000 for i in range(2)]
    }


@pytest.fixture
def cli_runner():
    """Provide Click CLI test runner."""
    from click.testing import CliRunner
    return CliRunner()


@pytest.fixture(autouse=True)
def setup_test_environment(monkeypatch):
    """Set up test environment variables and cleanup."""
    # Set test environment variables
    monkeypatch.setenv("CODEMASTER_ENV", "test")
    monkeypatch.setenv("CODEMASTER_LOG_LEVEL", "WARNING")
    
    # Disable external API calls during tests
    monkeypatch.setenv("CODEMASTER_DISABLE_EXTERNAL_APIS", "true")
    
    yield
    
    # Cleanup is handled by pytest automatically


@pytest.fixture
def mock_logger():
    """Provide a mock logger for testing."""
    logger = Mock()
    logger.info = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    logger.debug = Mock()
    return logger


# Pytest hooks for custom behavior
def pytest_configure(config):
    """Configure pytest with custom settings."""
    # Add custom markers
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "e2e: mark test as end-to-end test"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers based on test names."""
    for item in items:
        # Add markers based on test file location
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        elif "e2e" in str(item.fspath):
            item.add_marker(pytest.mark.e2e)
        elif "performance" in str(item.fspath):
            item.add_marker(pytest.mark.performance)
        
        # Add slow marker for tests that might be slow
        if any(keyword in item.name.lower() for keyword in ["large", "complex", "benchmark"]):
            item.add_marker(pytest.mark.slow)


def pytest_runtest_setup(item):
    """Setup for each test run."""
    # Skip slow tests unless explicitly requested
    if "slow" in item.keywords and not item.config.getoption("--runslow", default=False):
        pytest.skip("need --runslow option to run")


def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--runslow",
        action="store_true",
        default=False,
        help="run slow tests"
    )
    parser.addoption(
        "--benchmark",
        action="store_true",
        default=False,
        help="run performance benchmarks"
    )


# Test data creation helpers
def create_test_file(directory: Path, filename: str, content: str) -> Path:
    """Create a test file with given content."""
    file_path = directory / filename
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content)
    return file_path


def create_python_module(directory: Path, module_name: str, functions: List[str]) -> Path:
    """Create a Python module with specified functions."""
    content = "\n\n".join(f"def {func}():\n    pass" for func in functions)
    return create_test_file(directory, f"{module_name}.py", content)


def assert_file_exists(file_path: Path, message: str = None):
    """Assert that a file exists with custom message."""
    if not file_path.exists():
        raise AssertionError(message or f"File {file_path} does not exist")


def assert_file_contains(file_path: Path, content: str, message: str = None):
    """Assert that a file contains specific content."""
    if not file_path.exists():
        raise AssertionError(f"File {file_path} does not exist")
    
    file_content = file_path.read_text()
    if content not in file_content:
        raise AssertionError(message or f"File {file_path} does not contain '{content}'")