"""Test Generation System

Automatically generates unit and integration tests for existing code,
including mock generation, fixture creation, and test coverage analysis.
"""

import os
import ast
import re
import json
import inspect
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple, Union
import logging
from dataclasses import dataclass, asdict
from enum import Enum

from .interfaces import Language, ProjectType
from .analyzer import ProjectAnalyzer


class TestFramework(Enum):
    """Supported test frameworks."""
    UNITTEST = "unittest"
    PYTEST = "pytest"
    JEST = "jest"
    MOCHA = "mocha"
    JUNIT = "junit"
    NUNIT = "nunit"


class TestType(Enum):
    """Types of tests to generate."""
    UNIT = "unit"
    INTEGRATION = "integration"
    FUNCTIONAL = "functional"
    PERFORMANCE = "performance"
    SECURITY = "security"


@dataclass
class TestCase:
    """Represents a generated test case."""
    name: str
    description: str
    test_type: TestType
    target_function: str
    target_class: Optional[str]
    test_code: str
    setup_code: Optional[str] = None
    teardown_code: Optional[str] = None
    mocks_needed: List[str] = None
    fixtures_needed: List[str] = None
    edge_cases: List[str] = None

    def __post_init__(self):
        if self.mocks_needed is None:
            self.mocks_needed = []
        if self.fixtures_needed is None:
            self.fixtures_needed = []
        if self.edge_cases is None:
            self.edge_cases = []


@dataclass
class TestSuite:
    """Represents a complete test suite for a module."""
    module_path: str
    framework: TestFramework
    test_cases: List[TestCase]
    imports: List[str]
    fixtures: Dict[str, str]
    mocks: Dict[str, str]
    coverage_targets: List[str]
    estimated_coverage: float


@dataclass
class TestGenerationReport:
    """Report of test generation results."""
    project_path: str
    language: Language
    framework: TestFramework
    test_suites: List[TestSuite]
    total_test_cases: int
    total_modules: int
    estimated_coverage: float
    generation_time: float
    success: bool = True
    error_message: str = ""


class TestGenerator:
    """Advanced test generation system."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.analyzer = ProjectAnalyzer()
        
        # Test patterns and templates
        self._test_patterns = self._init_test_patterns()
        self._framework_templates = self._init_framework_templates()
        
    def generate_tests(self, 
                      project_path: str, 
                      language: Language = None,
                      framework: TestFramework = None,
                      test_types: List[TestType] = None) -> TestGenerationReport:
        """Generate comprehensive test suite for a project."""
        import time
        start_time = time.time()
        
        try:
            self.logger.info(f"Starting test generation for: {project_path}")
            
            if not os.path.exists(project_path):
                return TestGenerationReport(
                    project_path=project_path,
                    language=language or Language.PYTHON,
                    framework=framework or TestFramework.UNITTEST,
                    test_suites=[],
                    total_test_cases=0,
                    estimated_coverage=0.0,
                    generation_time=0.0,
                    success=False,
                    error_message="Project path does not exist"
                )
            
            # Auto-detect language and framework if not provided
            if not language:
                language = self._detect_language(project_path)
            
            if not framework:
                framework = self._detect_framework(project_path, language)
            
            if not test_types:
                test_types = [TestType.UNIT, TestType.INTEGRATION]
            
            # Analyze project structure
            analysis = self.analyzer.analyze_project(project_path)
            
            if not analysis.success:
                return TestGenerationReport(
                    project_path=project_path,
                    language=language,
                    framework=framework,
                    test_suites=[],
                    total_test_cases=0,
                    estimated_coverage=0.0,
                    generation_time=time.time() - start_time,
                    success=False,
                    error_message=analysis.error_message or "Project analysis failed"
                )
            
            # Find Python files to generate tests for
            python_files = self._find_python_files(project_path)
            
            # Generate test suites for each module
            test_suites = []
            total_test_cases = 0
            
            for file_path in python_files:
                if self._should_generate_tests_for_file(file_path):
                    suite = self._generate_file_tests(
                        file_path, language, framework, test_types
                    )
                    if suite:
                        test_suites.append(suite)
                        total_test_cases += len(suite.test_cases)
            
            # Calculate estimated coverage
            estimated_coverage = self._calculate_estimated_coverage(test_suites, analysis)
            
            generation_time = time.time() - start_time
            
            return TestGenerationReport(
                project_path=project_path,
                language=language,
                framework=framework,
                test_suites=test_suites,
                total_test_cases=total_test_cases,
                total_modules=len(test_suites),
                estimated_coverage=estimated_coverage,
                generation_time=generation_time,
                success=True
            )
            
        except Exception as e:
            self.logger.error(f"Error during test generation: {e}")
            return TestGenerationReport(
                project_path=project_path,
                language=language or Language.PYTHON,
                framework=framework or TestFramework.UNITTEST,
                test_suites=[],
                total_test_cases=0,
                total_modules=0,
                estimated_coverage=0.0,
                generation_time=time.time() - start_time,
                success=False,
                error_message=str(e)
            )
    
    def write_test_files(self, report: TestGenerationReport, output_dir: str) -> bool:
        """Write generated test files to disk."""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            for suite in report.test_suites:
                test_file_path = self._get_test_file_path(suite, output_dir, report.framework)
                test_content = self._generate_test_file_content(suite, report.framework)
                
                os.makedirs(os.path.dirname(test_file_path), exist_ok=True)
                
                with open(test_file_path, 'w', encoding='utf-8') as f:
                    f.write(test_content)
                
                self.logger.info(f"Generated test file: {test_file_path}")
            
            # Generate test configuration files
            self._generate_test_config(output_dir, report.framework, report.language)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error writing test files: {e}")
            return False
    
    def _detect_language(self, project_path: str) -> Language:
        """Detect the primary programming language."""
        language_counts = {}
        
        for root, _, files in os.walk(project_path):
            for file in files:
                ext = Path(file).suffix.lower()
                
                if ext in ['.py', '.pyw']:
                    language_counts[Language.PYTHON] = language_counts.get(Language.PYTHON, 0) + 1
                elif ext in ['.js', '.jsx', '.ts', '.tsx']:
                    language_counts[Language.JAVASCRIPT] = language_counts.get(Language.JAVASCRIPT, 0) + 1
                elif ext in ['.java']:
                    language_counts[Language.JAVA] = language_counts.get(Language.JAVA, 0) + 1
                elif ext in ['.cs']:
                    language_counts[Language.CSHARP] = language_counts.get(Language.CSHARP, 0) + 1
        
        if language_counts:
            return max(language_counts, key=language_counts.get)
        
        return Language.PYTHON
    
    def _detect_framework(self, project_path: str, language: Language) -> TestFramework:
        """Detect the preferred test framework."""
        # Check for existing test files and configuration
        if language == Language.PYTHON:
            if self._file_exists_in_project(project_path, 'pytest.ini') or \
               self._file_exists_in_project(project_path, 'pyproject.toml'):
                return TestFramework.PYTEST
            return TestFramework.UNITTEST
        
        elif language == Language.JAVASCRIPT:
            if self._file_exists_in_project(project_path, 'jest.config.js'):
                return TestFramework.JEST
            return TestFramework.MOCHA
        
        elif language == Language.JAVA:
            return TestFramework.JUNIT
        
        elif language == Language.CSHARP:
            return TestFramework.NUNIT
        
        return TestFramework.UNITTEST
    
    def _file_exists_in_project(self, project_path: str, filename: str) -> bool:
        """Check if a file exists anywhere in the project."""
        for root, _, files in os.walk(project_path):
            if filename in files:
                return True
        return False
    
    def _find_python_files(self, project_path: str) -> List[str]:
        """Find all Python files in the project."""
        python_files = []
        
        for root, _, files in os.walk(project_path):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    python_files.append(file_path)
        
        return python_files
    
    def _should_generate_tests_for_file(self, file_path: str) -> bool:
        """Determine if tests should be generated for a file."""
        filename = os.path.basename(file_path)
        
        # Skip test files themselves
        if 'test' in filename.lower():
            return False
        
        # Skip __init__ files unless they have substantial code
        if filename == '__init__.py':
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Skip if file is mostly empty or just imports
                    lines = [line.strip() for line in content.split('\n') if line.strip()]
                    non_import_lines = [line for line in lines if not line.startswith('import') and not line.startswith('from')]
                    return len(non_import_lines) > 2
            except Exception:
                return False
        
        # Generate tests for Python files
        return True
    
    def _generate_file_tests(self, 
                            file_path: str, 
                            language: Language, 
                            framework: TestFramework,
                            test_types: List[TestType]) -> Optional[TestSuite]:
        """Generate test suite for a specific file."""
        try:
            # Parse the Python file to extract functions and classes
            functions, classes = self._parse_python_file(file_path)
            
            test_cases = []
            imports = self._generate_imports_for_file(file_path, framework)
            fixtures = {}
            mocks = {}
            coverage_targets = []
            
            # Generate tests for functions
            for func_name, func_info in functions.items():
                if not func_name.startswith('_'):  # Skip private functions
                    test_cases.extend(self._generate_function_tests_from_file(
                        func_name, func_info, file_path, framework, test_types
                    ))
                    coverage_targets.append(func_name)
            
            # Generate tests for classes
            for class_name, class_info in classes.items():
                if not class_name.startswith('_'):  # Skip private classes
                    test_cases.extend(self._generate_class_tests_from_file(
                        class_name, class_info, file_path, framework, test_types
                    ))
                    coverage_targets.append(class_name)
            
            # Generate fixtures and mocks
            fixtures = self._generate_fixtures_for_file(file_path, test_cases, framework)
            mocks = self._generate_mocks_for_file(file_path, test_cases, framework)
            
            # Calculate estimated coverage
            estimated_coverage = min(95.0, len(test_cases) * 15.0)  # Rough estimate
            
            return TestSuite(
                module_path=file_path,
                framework=framework,
                test_cases=test_cases,
                imports=imports,
                fixtures=fixtures,
                mocks=mocks,
                coverage_targets=coverage_targets,
                estimated_coverage=estimated_coverage
            )
            
        except Exception as e:
            self.logger.warning(f"Error generating tests for {file_path}: {e}")
            return None
    
    def _generate_module_tests(self, 
                              module_info: Any, 
                              language: Language, 
                              framework: TestFramework,
                              test_types: List[TestType]) -> Optional[TestSuite]:
        """Generate test suite for a specific module."""
        try:
            test_cases = []
            imports = self._generate_imports(module_info, framework)
            fixtures = {}
            mocks = {}
            coverage_targets = []
            
            # Generate tests for functions
            for func_info in module_info.functions:
                if not func_info.name.startswith('_'):  # Skip private functions
                    test_cases.extend(self._generate_function_tests(
                        func_info, module_info, framework, test_types
                    ))
                    coverage_targets.append(func_info.name)
            
            # Generate tests for classes
            for class_info in module_info.classes:
                if not class_info.name.startswith('_'):  # Skip private classes
                    test_cases.extend(self._generate_class_tests(
                        class_info, module_info, framework, test_types
                    ))
                    coverage_targets.append(class_info.name)
            
            # Generate fixtures and mocks
            fixtures = self._generate_fixtures(module_info, test_cases, framework)
            mocks = self._generate_mocks(module_info, test_cases, framework)
            
            # Calculate estimated coverage
            estimated_coverage = min(95.0, len(test_cases) * 15.0)  # Rough estimate
            
            return TestSuite(
                module_path=module_info.path,
                framework=framework,
                test_cases=test_cases,
                imports=imports,
                fixtures=fixtures,
                mocks=mocks,
                coverage_targets=coverage_targets,
                estimated_coverage=estimated_coverage
            )
            
        except Exception as e:
            self.logger.warning(f"Error generating tests for {module_info.name}: {e}")
            return None
    
    def _generate_function_tests(self, 
                                func_info: Any, 
                                module_info: Any, 
                                framework: TestFramework,
                                test_types: List[TestType]) -> List[TestCase]:
        """Generate test cases for a function."""
        test_cases = []
        
        # Basic functionality test
        if TestType.UNIT in test_types:
            test_cases.append(self._create_basic_function_test(
                func_info, module_info, framework
            ))
            
            # Edge cases
            test_cases.extend(self._create_edge_case_tests(
                func_info, module_info, framework
            ))
        
        # Integration tests
        if TestType.INTEGRATION in test_types:
            integration_test = self._create_integration_test(
                func_info, module_info, framework
            )
            if integration_test:
                test_cases.append(integration_test)
        
        return test_cases
    
    def _generate_class_tests(self, 
                             class_info: Any, 
                             module_info: Any, 
                             framework: TestFramework,
                             test_types: List[TestType]) -> List[TestCase]:
        """Generate test cases for a class."""
        test_cases = []
        
        # Constructor test
        if TestType.UNIT in test_types:
            test_cases.append(self._create_constructor_test(
                class_info, module_info, framework
            ))
            
            # Method tests
            for method_info in class_info.methods:
                if not method_info.name.startswith('_') or method_info.name == '__init__':
                    test_cases.extend(self._create_method_tests(
                        method_info, class_info, module_info, framework
                    ))
        
        return test_cases
    
    def _create_basic_function_test(self, 
                                   func_info: Any, 
                                   module_info: Any, 
                                   framework: TestFramework) -> TestCase:
        """Create a basic test case for a function."""
        func_name = func_info.name
        module_name = Path(module_info.path).stem
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def test_{func_name}_basic(self):
        """Test basic functionality of {func_name}."""
        # TODO: Add test parameters
        result = {module_name}.{func_name}()
        # TODO: Add assertions
        self.assertIsNotNone(result)'''
        
        elif framework == TestFramework.PYTEST:
            test_code = f'''def test_{func_name}_basic():
    """Test basic functionality of {func_name}."""
    # TODO: Add test parameters
    result = {module_name}.{func_name}()
    # TODO: Add assertions
    assert result is not None'''
        
        else:
            test_code = f'''# Test for {func_name}
# TODO: Implement test'''
        
        return TestCase(
            name=f"test_{func_name}_basic",
            description=f"Test basic functionality of {func_name}",
            test_type=TestType.UNIT,
            target_function=func_name,
            target_class=None,
            test_code=test_code
        )
    
    def _create_edge_case_tests(self, 
                               func_info: Any, 
                               module_info: Any, 
                               framework: TestFramework) -> List[TestCase]:
        """Create edge case tests for a function."""
        test_cases = []
        func_name = func_info.name
        module_name = Path(module_info.path).stem
        
        # Common edge cases
        edge_cases = [
            ("empty_input", "empty or None input"),
            ("invalid_input", "invalid input types"),
            ("boundary_values", "boundary values")
        ]
        
        for case_name, case_desc in edge_cases:
            if framework == TestFramework.UNITTEST:
                test_code = f'''def test_{func_name}_{case_name}(self):
        """Test {func_name} with {case_desc}."""
        # TODO: Implement {case_desc} test
        with self.assertRaises(Exception):
            {module_name}.{func_name}(None)'''
            
            elif framework == TestFramework.PYTEST:
                test_code = f'''def test_{func_name}_{case_name}():
    """Test {func_name} with {case_desc}."""
    # TODO: Implement {case_desc} test
    with pytest.raises(Exception):
        {module_name}.{func_name}(None)'''
            
            else:
                test_code = f'''# Edge case test for {func_name}: {case_desc}
# TODO: Implement test'''
            
            test_cases.append(TestCase(
                name=f"test_{func_name}_{case_name}",
                description=f"Test {func_name} with {case_desc}",
                test_type=TestType.UNIT,
                target_function=func_name,
                target_class=None,
                test_code=test_code,
                edge_cases=[case_desc]
            ))
        
        return test_cases
    
    def _create_integration_test(self, 
                                func_info: Any, 
                                module_info: Any, 
                                framework: TestFramework) -> Optional[TestCase]:
        """Create an integration test for a function."""
        func_name = func_info.name
        module_name = Path(module_info.path).stem
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def test_{func_name}_integration(self):
        """Test {func_name} integration with other components."""
        # TODO: Set up integration test environment
        # TODO: Test interaction with other modules/functions
        result = {module_name}.{func_name}()
        self.assertIsNotNone(result)'''
        
        elif framework == TestFramework.PYTEST:
            test_code = f'''def test_{func_name}_integration():
    """Test {func_name} integration with other components."""
    # TODO: Set up integration test environment
    # TODO: Test interaction with other modules/functions
    result = {module_name}.{func_name}()
    assert result is not None'''
        
        else:
            test_code = f'''# Integration test for {func_name}
# TODO: Implement integration test'''
        
        return TestCase(
            name=f"test_{func_name}_integration",
            description=f"Test {func_name} integration with other components",
            test_type=TestType.INTEGRATION,
            target_function=func_name,
            target_class=None,
            test_code=test_code
        )
    
    def _create_constructor_test(self, 
                                class_info: Any, 
                                module_info: Any, 
                                framework: TestFramework) -> TestCase:
        """Create a test for class constructor."""
        class_name = class_info.name
        module_name = Path(module_info.path).stem
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def test_{class_name.lower()}_constructor(self):
        """Test {class_name} constructor."""
        # TODO: Add constructor parameters
        instance = {module_name}.{class_name}()
        self.assertIsInstance(instance, {module_name}.{class_name})'''
        
        elif framework == TestFramework.PYTEST:
            test_code = f'''def test_{class_name.lower()}_constructor():
    """Test {class_name} constructor."""
    # TODO: Add constructor parameters
    instance = {module_name}.{class_name}()
    assert isinstance(instance, {module_name}.{class_name})'''
        
        else:
            test_code = f'''# Constructor test for {class_name}
# TODO: Implement constructor test'''
        
        return TestCase(
            name=f"test_{class_name.lower()}_constructor",
            description=f"Test {class_name} constructor",
            test_type=TestType.UNIT,
            target_function="__init__",
            target_class=class_name,
            test_code=test_code
        )
    
    def _create_method_tests(self, 
                            method_info: Any, 
                            class_info: Any, 
                            module_info: Any, 
                            framework: TestFramework) -> List[TestCase]:
        """Create tests for a class method."""
        test_cases = []
        method_name = method_info.name
        class_name = class_info.name
        module_name = Path(module_info.path).stem
        
        if method_name == '__init__':
            return []  # Already handled by constructor test
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def test_{class_name.lower()}_{method_name}(self):
        """Test {class_name}.{method_name} method."""
        # TODO: Create instance and test method
        instance = {module_name}.{class_name}()
        result = instance.{method_name}()
        # TODO: Add appropriate assertions
        self.assertIsNotNone(result)'''
        
        elif framework == TestFramework.PYTEST:
            test_code = f'''def test_{class_name.lower()}_{method_name}():
    """Test {class_name}.{method_name} method."""
    # TODO: Create instance and test method
    instance = {module_name}.{class_name}()
    result = instance.{method_name}()
    # TODO: Add appropriate assertions
    assert result is not None'''
        
        else:
            test_code = f'''# Method test for {class_name}.{method_name}
# TODO: Implement method test'''
        
        test_cases.append(TestCase(
            name=f"test_{class_name.lower()}_{method_name}",
            description=f"Test {class_name}.{method_name} method",
            test_type=TestType.UNIT,
            target_function=method_name,
            target_class=class_name,
            test_code=test_code
        ))
        
        return test_cases
    
    def _generate_imports(self, module_info: Any, framework: TestFramework) -> List[str]:
        """Generate import statements for test file."""
        imports = []
        module_name = Path(module_info.path).stem
        
        if framework == TestFramework.UNITTEST:
            imports.extend([
                "import unittest",
                "from unittest.mock import Mock, patch, MagicMock",
                f"import {module_name}"
            ])
        
        elif framework == TestFramework.PYTEST:
            imports.extend([
                "import pytest",
                "from unittest.mock import Mock, patch, MagicMock",
                f"import {module_name}"
            ])
        
        return imports
    
    def _generate_fixtures(self, 
                          module_info: Any, 
                          test_cases: List[TestCase], 
                          framework: TestFramework) -> Dict[str, str]:
        """Generate test fixtures."""
        fixtures = {}
        
        if framework == TestFramework.PYTEST:
            # Generate common fixtures
            fixtures["sample_data"] = '''@pytest.fixture
def sample_data():
    """Provide sample test data."""
    return {
        "test_string": "hello world",
        "test_number": 42,
        "test_list": [1, 2, 3],
        "test_dict": {"key": "value"}
    }'''
        
        return fixtures
    
    def _generate_mocks(self, 
                       module_info: Any, 
                       test_cases: List[TestCase], 
                       framework: TestFramework) -> Dict[str, str]:
        """Generate mock objects and patches."""
        mocks = {}
        
        # Generate common mocks based on detected dependencies
        if any('requests' in str(module_info.imports) for _ in [1]):
            mocks["mock_requests"] = '''@patch('requests.get')
def mock_requests_get(mock_get):
    """Mock requests.get calls."""
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"success": True}
    return mock_get'''
        
        return mocks
    
    def _calculate_estimated_coverage(self, 
                                     test_suites: List[TestSuite], 
                                     analysis: Any) -> float:
        """Calculate estimated test coverage."""
        if not test_suites:
            return 0.0
        
        total_coverage = sum(suite.estimated_coverage for suite in test_suites)
        return min(100.0, total_coverage / len(test_suites))
    
    def _get_test_file_path(self, 
                           suite: TestSuite, 
                           output_dir: str, 
                           framework: TestFramework) -> str:
        """Get the output path for a test file."""
        module_name = Path(suite.module_path).stem
        test_filename = f"test_{module_name}.py"
        return os.path.join(output_dir, test_filename)
    
    def _generate_test_file_content(self, 
                                   suite: TestSuite, 
                                   framework: TestFramework) -> str:
        """Generate the complete content of a test file."""
        content_parts = []
        
        # File header
        module_name = Path(suite.module_path).stem
        content_parts.append(f'"""Tests for {module_name} module."""\n')
        
        # Imports
        content_parts.extend(suite.imports)
        content_parts.append("\n")
        
        # Fixtures
        if suite.fixtures:
            content_parts.append("# Test Fixtures")
            for fixture_name, fixture_code in suite.fixtures.items():
                content_parts.append(fixture_code)
                content_parts.append("\n")
        
        # Mocks
        if suite.mocks:
            content_parts.append("# Mock Objects")
            for mock_name, mock_code in suite.mocks.items():
                content_parts.append(mock_code)
                content_parts.append("\n")
        
        # Test class (for unittest) or functions (for pytest)
        if framework == TestFramework.UNITTEST:
            content_parts.append(f"class Test{module_name.title()}(unittest.TestCase):")
            content_parts.append('    """Test cases for {} module."""\n'.format(module_name))
            
            content_parts.append("    def setUp(self):")
            content_parts.append('        """Set up test fixtures."""')
            content_parts.append("        pass\n")
            
            content_parts.append("    def tearDown(self):")
            content_parts.append('        """Clean up after tests."""')
            content_parts.append("        pass\n")
            
            # Add test methods
            for test_case in suite.test_cases:
                indented_code = "\n".join(f"    {line}" for line in test_case.test_code.split("\n"))
                content_parts.append(indented_code)
                content_parts.append("\n")
            
            content_parts.append("\nif __name__ == '__main__':")
            content_parts.append("    unittest.main()")
        
        elif framework == TestFramework.PYTEST:
            # Add test functions
            for test_case in suite.test_cases:
                content_parts.append(test_case.test_code)
                content_parts.append("\n")
        
        return "\n".join(content_parts)
    
    def _generate_test_config(self, 
                             output_dir: str, 
                             framework: TestFramework, 
                             language: Language):
        """Generate test configuration files."""
        if framework == TestFramework.PYTEST and language == Language.PYTHON:
            pytest_ini = '''[tool:pytest]
testpaths = .
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short --cov=. --cov-report=html'''
            
            with open(os.path.join(output_dir, "pytest.ini"), 'w') as f:
                f.write(pytest_ini)
        
        elif framework == TestFramework.JEST and language == Language.JAVASCRIPT:
            jest_config = '''module.exports = {
  testEnvironment: 'node',
  collectCoverage: true,
  coverageDirectory: 'coverage',
  testMatch: ['**/__tests__/**/*.js', '**/?(*.)+(spec|test).js']
};'''
            
            with open(os.path.join(output_dir, "jest.config.js"), 'w') as f:
                f.write(jest_config)
    
    def _init_test_patterns(self) -> Dict[str, Any]:
        """Initialize test generation patterns."""
        return {
            "edge_cases": {
                "string": ["empty string", "very long string", "special characters"],
                "number": ["zero", "negative", "very large", "float precision"],
                "list": ["empty list", "single item", "very large list"],
                "dict": ["empty dict", "nested dict", "missing keys"]
            },
            "common_exceptions": [
                "ValueError", "TypeError", "KeyError", "IndexError", "AttributeError"
            ]
        }
    
    def _parse_python_file(self, file_path: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """Parse a Python file to extract functions and classes."""
        functions = {}
        classes = {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions[node.name] = {
                        'name': node.name,
                        'args': [arg.arg for arg in node.args.args],
                        'lineno': node.lineno,
                        'docstring': ast.get_docstring(node)
                    }
                elif isinstance(node, ast.ClassDef):
                    methods = []
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            methods.append({
                                'name': item.name,
                                'args': [arg.arg for arg in item.args.args],
                                'lineno': item.lineno,
                                'docstring': ast.get_docstring(item)
                            })
                    
                    classes[node.name] = {
                        'name': node.name,
                        'methods': methods,
                        'lineno': node.lineno,
                        'docstring': ast.get_docstring(node)
                    }
        
        except Exception as e:
            self.logger.warning(f"Error parsing {file_path}: {e}")
        
        return functions, classes
    
    def _generate_imports_for_file(self, file_path: str, framework: TestFramework) -> List[str]:
        """Generate import statements for test file."""
        imports = []
        module_name = Path(file_path).stem
        
        # Calculate relative import path
        try:
            # Get relative path from current working directory
            rel_path = os.path.relpath(file_path)
            # Convert to module path
            module_path = rel_path.replace(os.sep, '.').replace('.py', '')
            if module_path.startswith('.'):
                module_path = module_path[1:]
        except Exception:
            module_path = module_name
        
        if framework == TestFramework.UNITTEST:
            imports.extend([
                "import unittest",
                "from unittest.mock import Mock, patch, MagicMock",
                f"import {module_path} as {module_name}"
            ])
        
        elif framework == TestFramework.PYTEST:
            imports.extend([
                "import pytest",
                "from unittest.mock import Mock, patch, MagicMock",
                f"import {module_path} as {module_name}"
            ])
        
        return imports
    
    def _generate_function_tests_from_file(self, 
                                          func_name: str, 
                                          func_info: Dict[str, Any], 
                                          file_path: str, 
                                          framework: TestFramework,
                                          test_types: List[TestType]) -> List[TestCase]:
        """Generate test cases for a function from file."""
        test_cases = []
        module_name = Path(file_path).stem
        
        # Basic functionality test
        if TestType.UNIT in test_types:
            test_cases.append(self._create_basic_function_test_from_file(
                func_name, func_info, module_name, framework
            ))
            
            # Edge cases
            test_cases.extend(self._create_edge_case_tests_from_file(
                func_name, func_info, module_name, framework
            ))
        
        # Integration tests
        if TestType.INTEGRATION in test_types:
            integration_test = self._create_integration_test_from_file(
                func_name, func_info, module_name, framework
            )
            if integration_test:
                test_cases.append(integration_test)
        
        return test_cases
    
    def _generate_class_tests_from_file(self, 
                                       class_name: str, 
                                       class_info: Dict[str, Any], 
                                       file_path: str, 
                                       framework: TestFramework,
                                       test_types: List[TestType]) -> List[TestCase]:
        """Generate test cases for a class from file."""
        test_cases = []
        module_name = Path(file_path).stem
        
        # Constructor test
        if TestType.UNIT in test_types:
            test_cases.append(self._create_constructor_test_from_file(
                class_name, class_info, module_name, framework
            ))
            
            # Method tests
            for method_info in class_info['methods']:
                if not method_info['name'].startswith('_') or method_info['name'] == '__init__':
                    test_cases.extend(self._create_method_tests_from_file(
                        method_info, class_name, class_info, module_name, framework
                    ))
        
        return test_cases
    
    def _generate_fixtures_for_file(self, 
                                   file_path: str, 
                                   test_cases: List[TestCase], 
                                   framework: TestFramework) -> Dict[str, str]:
        """Generate test fixtures for file."""
        fixtures = {}
        
        if framework == TestFramework.PYTEST:
            # Generate common fixtures
            fixtures["sample_data"] = '''@pytest.fixture
def sample_data():
    """Provide sample test data."""
    return {
        "test_string": "hello world",
        "test_number": 42,
        "test_list": [1, 2, 3],
        "test_dict": {"key": "value"}
    }'''
        
        return fixtures
    
    def _generate_mocks_for_file(self, 
                                file_path: str, 
                                test_cases: List[TestCase], 
                                framework: TestFramework) -> Dict[str, str]:
        """Generate mock objects for file."""
        mocks = {}
        
        # Check file content for common dependencies that need mocking
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if 'requests' in content:
                mocks["mock_requests"] = '''@patch('requests.get')
def mock_requests_get(mock_get):
    """Mock requests.get calls."""
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"success": True}
    return mock_get'''
        
        except Exception:
            pass
        
        return mocks
    
    def _create_basic_function_test_from_file(self, 
                                             func_name: str, 
                                             func_info: Dict[str, Any], 
                                             module_name: str, 
                                             framework: TestFramework) -> TestCase:
        """Create a basic test case for a function."""
        test_name = f"test_{func_name}_basic"
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def {test_name}(self):
        """Test basic functionality of {func_name}."""
        # TODO: Add test implementation
        result = {module_name}.{func_name}()
        self.assertIsNotNone(result)'''
        else:  # pytest
            test_code = f'''def {test_name}():
    """Test basic functionality of {func_name}."""
    # TODO: Add test implementation
    result = {module_name}.{func_name}()
    assert result is not None'''
        
        return TestCase(
            name=test_name,
            description=f"Basic functionality test for {func_name}",
            test_type=TestType.UNIT,
            target_function=func_name,
            target_class=None,
            test_code=test_code
        )
    
    def _create_edge_case_tests_from_file(self, 
                                         func_name: str, 
                                         func_info: Dict[str, Any], 
                                         module_name: str, 
                                         framework: TestFramework) -> List[TestCase]:
        """Create edge case tests for a function."""
        test_cases = []
        
        # Test with None input
        test_name = f"test_{func_name}_with_none"
        if framework == TestFramework.UNITTEST:
            test_code = f'''def {test_name}(self):
        """Test {func_name} with None input."""
        # TODO: Add edge case test implementation
        with self.assertRaises(Exception):
            {module_name}.{func_name}(None)'''
        else:  # pytest
            test_code = f'''def {test_name}():
    """Test {func_name} with None input."""
    # TODO: Add edge case test implementation
    with pytest.raises(Exception):
        {module_name}.{func_name}(None)'''
        
        test_cases.append(TestCase(
            name=test_name,
            description=f"Edge case test for {func_name} with None input",
            test_type=TestType.UNIT,
            target_function=func_name,
            target_class=None,
            test_code=test_code
        ))
        
        return test_cases
    
    def _create_integration_test_from_file(self, 
                                          func_name: str, 
                                          func_info: Dict[str, Any], 
                                          module_name: str, 
                                          framework: TestFramework) -> Optional[TestCase]:
        """Create an integration test for a function."""
        test_name = f"test_{func_name}_integration"
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def {test_name}(self):
        """Integration test for {func_name}."""
        # TODO: Add integration test implementation
        # Test function in context with other components
        result = {module_name}.{func_name}()
        self.assertIsNotNone(result)'''
        else:  # pytest
            test_code = f'''def {test_name}():
    """Integration test for {func_name}."""
    # TODO: Add integration test implementation
    # Test function in context with other components
    result = {module_name}.{func_name}()
    assert result is not None'''
        
        return TestCase(
            name=test_name,
            description=f"Integration test for {func_name}",
            test_type=TestType.INTEGRATION,
            target_function=func_name,
            target_class=None,
            test_code=test_code
        )
    
    def _create_constructor_test_from_file(self, 
                                          class_name: str, 
                                          class_info: Dict[str, Any], 
                                          module_name: str, 
                                          framework: TestFramework) -> TestCase:
        """Create a constructor test for a class."""
        test_name = f"test_{class_name.lower()}_constructor"
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def {test_name}(self):
        """Test {class_name} constructor."""
        # TODO: Add constructor test implementation
        instance = {module_name}.{class_name}()
        self.assertIsInstance(instance, {module_name}.{class_name})'''
        else:  # pytest
            test_code = f'''def {test_name}():
    """Test {class_name} constructor."""
    # TODO: Add constructor test implementation
    instance = {module_name}.{class_name}()
    assert isinstance(instance, {module_name}.{class_name})'''
        
        return TestCase(
            name=test_name,
            description=f"Constructor test for {class_name}",
            test_type=TestType.UNIT,
            target_function="__init__",
            target_class=class_name,
            test_code=test_code
        )
    
    def _create_method_tests_from_file(self, 
                                      method_info: Dict[str, Any], 
                                      class_name: str, 
                                      class_info: Dict[str, Any], 
                                      module_name: str, 
                                      framework: TestFramework) -> List[TestCase]:
        """Create test cases for a class method."""
        test_cases = []
        method_name = method_info['name']
        test_name = f"test_{class_name.lower()}_{method_name}"
        
        if framework == TestFramework.UNITTEST:
            test_code = f'''def {test_name}(self):
        """Test {class_name}.{method_name} method."""
        # TODO: Add method test implementation
        instance = {module_name}.{class_name}()
        result = instance.{method_name}()
        self.assertIsNotNone(result)'''
        else:  # pytest
            test_code = f'''def {test_name}():
    """Test {class_name}.{method_name} method."""
    # TODO: Add method test implementation
    instance = {module_name}.{class_name}()
    result = instance.{method_name}()
    assert result is not None'''
        
        test_cases.append(TestCase(
            name=test_name,
            description=f"Test for {class_name}.{method_name} method",
            test_type=TestType.UNIT,
            target_function=method_name,
            target_class=class_name,
            test_code=test_code
        ))
        
        return test_cases
    
    def _init_framework_templates(self) -> Dict[TestFramework, Dict[str, str]]:
        """Initialize framework-specific templates."""
        return {
            TestFramework.UNITTEST: {
                "class_template": "class Test{name}(unittest.TestCase):",
                "method_template": "def test_{name}(self):",
                "assertion": "self.assertEqual({actual}, {expected})"
            },
            TestFramework.PYTEST: {
                "function_template": "def test_{name}():",
                "assertion": "assert {actual} == {expected}"
            }
        }
    
    def export_report(self, report: TestGenerationReport, output_path: str, format: str = "json") -> bool:
        """Export the test generation report."""
        try:
            if format.lower() == "json":
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(asdict(report), f, indent=2, default=str)
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            self.logger.info(f"Test generation report exported to: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting report: {e}")
            return False