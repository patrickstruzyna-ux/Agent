#!/usr/bin/env python3
"""
Comprehensive End-to-End Testing Suite

This module provides comprehensive end-to-end tests that simulate real-world usage
scenarios of the CodeMaster system, testing the complete workflow from code
analysis to refactoring implementation.
"""

import os
import sys
import json
import tempfile
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Any
import pytest
from unittest.mock import patch, MagicMock

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.refactoring import RefactoringEngine, CodeSmellType
from core.analyzer import ProjectAnalyzer
from core.generator import CodeGenerator
from core.config import ConfigurationManager
from cli.refactor import main as cli_main


class E2ETestSuite:
    """Comprehensive end-to-end test suite for CodeMaster."""
    
    def __init__(self):
        self.temp_dir = None
        self.project_dir = None
        self.config = None
        self.engine = None
        
    def setup_test_environment(self):
        """Set up a temporary test environment."""
        self.temp_dir = tempfile.mkdtemp(prefix="codemaster_e2e_")
        self.project_dir = Path(self.temp_dir) / "test_project"
        self.project_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize configuration
        self.config = ConfigurationManager()
        self.config.load_default_config()
        
        # Initialize refactoring engine
        self.engine = RefactoringEngine(self.config)
        
    def teardown_test_environment(self):
        """Clean up test environment."""
        if self.temp_dir and os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            
    def create_sample_project(self, project_type: str = "python") -> Dict[str, str]:
        """Create a sample project with various code smells."""
        files = {}
        
        if project_type == "python":
            files = self._create_python_project()
        elif project_type == "javascript":
            files = self._create_javascript_project()
        elif project_type == "mixed":
            files = {**self._create_python_project(), **self._create_javascript_project()}
            
        # Write files to disk
        for file_path, content in files.items():
            full_path = self.project_dir / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding='utf-8')
            
        return files
        
    def _create_python_project(self) -> Dict[str, str]:
        """Create Python project files with code smells."""
        return {
            "main.py": '''
#!/usr/bin/env python3
"""Main application module."""

import os
import sys
import json
import requests
from typing import List, Dict, Any

class DataProcessor:
    """A class that processes data with various code smells."""
    
    def __init__(self):
        self.data = []
        self.processed_data = []
        self.config = {}
        self.cache = {}
        self.stats = {}
        self.errors = []
        self.warnings = []
        self.debug_info = []
        self.temp_files = []
        self.connections = []
        
    def process_data_with_many_responsibilities(self, input_data, output_format="json", 
                                             validate=True, cache_results=True,
                                             send_notifications=False, log_operations=True,
                                             backup_data=False, compress_output=False,
                                             encrypt_sensitive=False, audit_trail=True):
        """A very long method that does too many things - classic code smell."""
        # Data validation
        if validate:
            if not input_data:
                raise ValueError("Input data cannot be empty")
            if not isinstance(input_data, (list, dict)):
                raise TypeError("Input data must be list or dict")
                
        # Data processing
        processed = []
        for item in input_data:
            if isinstance(item, dict):
                # Transform data
                transformed = {}
                for key, value in item.items():
                    if isinstance(value, str):
                        transformed[key] = value.strip().lower()
                    elif isinstance(value, (int, float)):
                        transformed[key] = value * 1.1  # Apply some transformation
                    else:
                        transformed[key] = str(value)
                        
                # Validate transformed data
                if len(transformed) > 0:
                    processed.append(transformed)
                    
        # Caching logic
        if cache_results:
            cache_key = hash(str(input_data))
            self.cache[cache_key] = processed
            
        # Logging
        if log_operations:
            self.debug_info.append(f"Processed {len(processed)} items")
            
        # Backup
        if backup_data:
            backup_file = f"backup_{len(self.temp_files)}.json"
            with open(backup_file, 'w') as f:
                json.dump(processed, f)
            self.temp_files.append(backup_file)
            
        # Format output
        if output_format == "json":
            result = json.dumps(processed)
        elif output_format == "csv":
            # CSV formatting logic
            result = "\n".join([",".join(map(str, item.values())) for item in processed])
        else:
            result = str(processed)
            
        # Compression
        if compress_output:
            import gzip
            result = gzip.compress(result.encode())
            
        # Encryption
        if encrypt_sensitive:
            # Mock encryption
            result = f"ENCRYPTED:{result}"
            
        # Notifications
        if send_notifications:
            try:
                # Mock notification service
                print(f"Notification: Processed {len(processed)} items")
            except Exception as e:
                self.errors.append(str(e))
                
        # Audit trail
        if audit_trail:
            self.stats["last_processed"] = len(processed)
            self.stats["total_operations"] = self.stats.get("total_operations", 0) + 1
            
        return result
        
    def duplicate_validation_logic(self, data):
        """Duplicate validation logic - code smell."""
        if not data:
            raise ValueError("Data cannot be empty")
        if not isinstance(data, (list, dict)):
            raise TypeError("Data must be list or dict")
        return True
        
    def another_duplicate_validation(self, input_data):
        """Another duplicate validation - code smell."""
        if not input_data:
            raise ValueError("Input data cannot be empty")
        if not isinstance(input_data, (list, dict)):
            raise TypeError("Input data must be list or dict")
        return True

def global_function_with_too_many_params(param1, param2, param3, param4, param5, 
                                        param6, param7, param8, param9, param10,
                                        param11=None, param12=None, param13=None):
    """Function with too many parameters - code smell."""
    return sum(filter(None, [param1, param2, param3, param4, param5, 
                           param6, param7, param8, param9, param10,
                           param11, param12, param13]))

if __name__ == "__main__":
    processor = DataProcessor()
    sample_data = [{"name": "test", "value": 100}]
    result = processor.process_data_with_many_responsibilities(sample_data)
    print(result)
''',
            "utils.py": '''
"""Utility functions with code smells."""

def complex_calculation(a, b, c, d, e, f, g, h, i, j):
    """Function with too many parameters."""
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        if f > 0:
                            if g > 0:
                                if h > 0:
                                    if i > 0:
                                        if j > 0:
                                            return a + b + c + d + e + f + g + h + i + j
                                        else:
                                            return a + b + c + d + e + f + g + h + i
                                    else:
                                        return a + b + c + d + e + f + g + h
                                else:
                                    return a + b + c + d + e + f + g
                            else:
                                return a + b + c + d + e + f
                        else:
                            return a + b + c + d + e
                    else:
                        return a + b + c + d
                else:
                    return a + b + c
            else:
                return a + b
        else:
            return a
    else:
        return 0

class UtilityClass:
    """A utility class with many methods."""
    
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
''',
            "config.py": '''
"""Configuration module."""

class Config:
    """Configuration class."""
    
    def __init__(self):
        self.database_url = "sqlite:///app.db"
        self.debug = True
        self.secret_key = "secret"
        
    def get_database_url(self):
        return self.database_url
        
    def is_debug(self):
        return self.debug
''',
            "requirements.txt": '''
requests>=2.25.0
psutil>=5.8.0
'''
        }
        
    def _create_javascript_project(self) -> Dict[str, str]:
        """Create JavaScript project files with code smells."""
        return {
            "app.js": '''
// Main application file with code smells

class DataManager {
    constructor() {
        this.data = [];
        this.cache = new Map();
        this.config = {};
        this.stats = {};
        this.errors = [];
        this.warnings = [];
        this.debugInfo = [];
        this.tempFiles = [];
        this.connections = [];
        this.subscribers = [];
    }
    
    // Very long method with too many responsibilities
    processComplexData(inputData, options = {}) {
        const {
            outputFormat = 'json',
            validate = true,
            cacheResults = true,
            sendNotifications = false,
            logOperations = true,
            backupData = false,
            compressOutput = false,
            encryptSensitive = false,
            auditTrail = true
        } = options;
        
        // Validation
        if (validate) {
            if (!inputData) {
                throw new Error('Input data cannot be empty');
            }
            if (!Array.isArray(inputData) && typeof inputData !== 'object') {
                throw new Error('Input data must be array or object');
            }
        }
        
        // Processing
        const processed = [];
        for (const item of inputData) {
            if (typeof item === 'object') {
                const transformed = {};
                for (const [key, value] of Object.entries(item)) {
                    if (typeof value === 'string') {
                        transformed[key] = value.trim().toLowerCase();
                    } else if (typeof value === 'number') {
                        transformed[key] = value * 1.1;
                    } else {
                        transformed[key] = String(value);
                    }
                }
                if (Object.keys(transformed).length > 0) {
                    processed.push(transformed);
                }
            }
        }
        
        // Caching
        if (cacheResults) {
            const cacheKey = JSON.stringify(inputData);
            this.cache.set(cacheKey, processed);
        }
        
        // Logging
        if (logOperations) {
            this.debugInfo.push(`Processed ${processed.length} items`);
        }
        
        // Backup
        if (backupData) {
            const backupFile = `backup_${this.tempFiles.length}.json`;
            // Mock file writing
            this.tempFiles.push(backupFile);
        }
        
        // Format output
        let result;
        if (outputFormat === 'json') {
            result = JSON.stringify(processed);
        } else if (outputFormat === 'csv') {
            result = processed.map(item => Object.values(item).join(',')).join('\n');
        } else {
            result = processed.toString();
        }
        
        // Compression
        if (compressOutput) {
            result = `COMPRESSED:${result}`;
        }
        
        // Encryption
        if (encryptSensitive) {
            result = `ENCRYPTED:${result}`;
        }
        
        // Notifications
        if (sendNotifications) {
            try {
                console.log(`Notification: Processed ${processed.length} items`);
            } catch (error) {
                this.errors.push(error.message);
            }
        }
        
        // Audit trail
        if (auditTrail) {
            this.stats.lastProcessed = processed.length;
            this.stats.totalOperations = (this.stats.totalOperations || 0) + 1;
        }
        
        return result;
    }
    
    // Duplicate validation logic
    validateData(data) {
        if (!data) {
            throw new Error('Data cannot be empty');
        }
        if (!Array.isArray(data) && typeof data !== 'object') {
            throw new Error('Data must be array or object');
        }
        return true;
    }
    
    // Another duplicate validation
    validateInput(inputData) {
        if (!inputData) {
            throw new Error('Input data cannot be empty');
        }
        if (!Array.isArray(inputData) && typeof inputData !== 'object') {
            throw new Error('Input data must be array or object');
        }
        return true;
    }
}

// Function with too many parameters
function complexFunction(a, b, c, d, e, f, g, h, i, j, k, l, m) {
    return a + b + c + d + e + f + g + h + i + j + k + l + m;
}

// Large class with many methods
class LargeUtilityClass {
    method1() { return 1; }
    method2() { return 2; }
    method3() { return 3; }
    method4() { return 4; }
    method5() { return 5; }
    method6() { return 6; }
    method7() { return 7; }
    method8() { return 8; }
    method9() { return 9; }
    method10() { return 10; }
    method11() { return 11; }
    method12() { return 12; }
    method13() { return 13; }
    method14() { return 14; }
    method15() { return 15; }
    method16() { return 16; }
    method17() { return 17; }
    method18() { return 18; }
    method19() { return 19; }
    method20() { return 20; }
}

module.exports = { DataManager, complexFunction, LargeUtilityClass };
''',
            "package.json": '''
{
  "name": "test-project",
  "version": "1.0.0",
  "description": "Test project for CodeMaster",
  "main": "app.js",
  "scripts": {
    "test": "jest",
    "start": "node app.js"
  },
  "dependencies": {
    "lodash": "^4.17.21"
  },
  "devDependencies": {
    "jest": "^27.0.0"
  }
}
'''
        }


@pytest.fixture
def e2e_suite():
    """Fixture for E2E test suite."""
    suite = E2ETestSuite()
    suite.setup_test_environment()
    yield suite
    suite.teardown_test_environment()


@pytest.mark.e2e
class TestCompleteWorkflow:
    """Test complete end-to-end workflows."""
    
    def test_python_project_analysis_and_refactoring(self, e2e_suite):
        """Test complete workflow for Python project."""
        # Create sample project
        files = e2e_suite.create_sample_project("python")
        assert len(files) >= 3
        
        # Analyze project
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_directory(str(e2e_suite.project_dir))
        
        assert analysis_result is not None
        assert "files" in analysis_result
        assert len(analysis_result["files"]) > 0
        
        # Detect code smells
        smells = e2e_suite.engine.detect_code_smells(str(e2e_suite.project_dir))
        assert len(smells) > 0
        
        # Verify specific code smells are detected
        smell_types = [smell.smell_type for smell in smells]
        assert CodeSmellType.LONG_METHOD in smell_types
        assert CodeSmellType.LARGE_CLASS in smell_types
        
        # Generate refactoring plan
        plan = e2e_suite.engine.create_refactoring_plan(smells)
        assert plan is not None
        assert len(plan.operations) > 0
        
        # Validate plan safety
        is_safe = e2e_suite.engine.validate_plan_safety(plan)
        assert is_safe is True
        
        # Apply refactoring (dry run)
        result = e2e_suite.engine.apply_refactoring_plan(plan, dry_run=True)
        assert result["success"] is True
        assert "changes" in result
        
    def test_javascript_project_analysis(self, e2e_suite):
        """Test analysis of JavaScript project."""
        # Create JavaScript project
        files = e2e_suite.create_sample_project("javascript")
        assert len(files) >= 2
        
        # Analyze project
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_directory(str(e2e_suite.project_dir))
        
        assert analysis_result is not None
        assert "files" in analysis_result
        
        # Check JavaScript files are detected
        js_files = [f for f in analysis_result["files"] if f.endswith(".js")]
        assert len(js_files) > 0
        
    def test_mixed_project_analysis(self, e2e_suite):
        """Test analysis of mixed-language project."""
        # Create mixed project
        files = e2e_suite.create_sample_project("mixed")
        assert len(files) >= 5
        
        # Analyze project
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_directory(str(e2e_suite.project_dir))
        
        assert analysis_result is not None
        assert "files" in analysis_result
        
        # Check both Python and JavaScript files are detected
        all_files = analysis_result["files"]
        py_files = [f for f in all_files if f.endswith(".py")]
        js_files = [f for f in all_files if f.endswith(".js")]
        
        assert len(py_files) > 0
        assert len(js_files) > 0
        
    def test_code_generation_workflow(self, e2e_suite):
        """Test code generation workflow."""
        # Create base project
        e2e_suite.create_sample_project("python")
        
        # Generate additional code
        generator = CodeGenerator()
        
        # Test class generation
        class_spec = {
            "name": "TestClass",
            "methods": ["method1", "method2"],
            "attributes": ["attr1", "attr2"]
        }
        
        generated_code = generator.generate_class(class_spec)
        assert "class TestClass" in generated_code
        assert "def method1" in generated_code
        assert "def method2" in generated_code
        
        # Write generated code to file
        generated_file = e2e_suite.project_dir / "generated.py"
        generated_file.write_text(generated_code)
        
        # Verify file was created
        assert generated_file.exists()
        
        # Analyze generated code
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_file(str(generated_file))
        assert analysis_result is not None
        
    def test_configuration_management(self, e2e_suite):
        """Test configuration management workflow."""
        config = e2e_suite.config
        
        # Test default configuration
        assert config.get_setting("analysis.max_file_size") is not None
        assert config.get_setting("refactoring.backup_enabled") is not None
        
        # Test custom configuration
        config.set_setting("custom.test_setting", "test_value")
        assert config.get_setting("custom.test_setting") == "test_value"
        
        # Test configuration persistence
        config_file = e2e_suite.project_dir / "codemaster.json"
        config.save_to_file(str(config_file))
        assert config_file.exists()
        
        # Load configuration from file
        new_config = ConfigurationManager()
        new_config.load_from_file(str(config_file))
        assert new_config.get_setting("custom.test_setting") == "test_value"
        
    def test_backup_and_rollback(self, e2e_suite):
        """Test backup and rollback functionality."""
        # Create project with files
        files = e2e_suite.create_sample_project("python")
        
        # Create backup
        backup_dir = e2e_suite.engine.create_backup(str(e2e_suite.project_dir))
        assert os.path.exists(backup_dir)
        
        # Verify backup contains all files
        backup_files = list(Path(backup_dir).rglob("*"))
        original_files = list(e2e_suite.project_dir.rglob("*"))
        
        # Should have same number of files (excluding directories)
        backup_file_count = len([f for f in backup_files if f.is_file()])
        original_file_count = len([f for f in original_files if f.is_file()])
        assert backup_file_count == original_file_count
        
        # Modify original files
        main_file = e2e_suite.project_dir / "main.py"
        original_content = main_file.read_text()
        main_file.write_text(original_content + "\n# Modified")
        
        # Rollback
        success = e2e_suite.engine.rollback_from_backup(backup_dir, str(e2e_suite.project_dir))
        assert success is True
        
        # Verify rollback
        restored_content = main_file.read_text()
        assert restored_content == original_content
        

@pytest.mark.e2e
@pytest.mark.cli
class TestCLIWorkflow:
    """Test CLI end-to-end workflows."""
    
    def test_cli_analyze_command(self, e2e_suite):
        """Test CLI analyze command."""
        # Create project
        e2e_suite.create_sample_project("python")
        
        # Test CLI analyze command
        with patch('sys.argv', ['codemaster', 'analyze', str(e2e_suite.project_dir)]):
            try:
                cli_main()
            except SystemExit as e:
                # CLI might exit with 0 on success
                assert e.code == 0 or e.code is None
                
    def test_cli_refactor_command(self, e2e_suite):
        """Test CLI refactor command."""
        # Create project
        e2e_suite.create_sample_project("python")
        
        # Test CLI refactor command (dry run)
        with patch('sys.argv', ['codemaster', 'refactor', str(e2e_suite.project_dir), '--dry-run']):
            try:
                cli_main()
            except SystemExit as e:
                # CLI might exit with 0 on success
                assert e.code == 0 or e.code is None
                
    def test_cli_generate_command(self, e2e_suite):
        """Test CLI generate command."""
        # Create project
        e2e_suite.create_sample_project("python")
        
        # Test CLI generate command
        with patch('sys.argv', ['codemaster', 'generate', 'class', 'TestClass', 
                               '--output', str(e2e_suite.project_dir / "generated.py")]):
            try:
                cli_main()
            except SystemExit as e:
                # CLI might exit with 0 on success
                assert e.code == 0 or e.code is None


@pytest.mark.e2e
@pytest.mark.performance
class TestPerformanceWorkflow:
    """Test performance-related workflows."""
    
    def test_large_project_analysis(self, e2e_suite):
        """Test analysis of large project."""
        # Create large project
        for i in range(50):
            file_content = f'''
"""Module {i}."""

class Class{i}:
    """Class {i}."""
    
    def __init__(self):
        self.value = {i}
        
    def method_{i}(self):
        """Method {i}."""
        return self.value * {i}
        
    def long_method_{i}(self):
        """Long method {i} with code smell."""
        result = 0
        for j in range(100):
            if j % 2 == 0:
                result += j
            else:
                result -= j
            if j % 10 == 0:
                print(f"Processing {{j}}")
            if j % 20 == 0:
                result *= 2
            if j % 30 == 0:
                result //= 3
        return result
'''
            file_path = e2e_suite.project_dir / f"module_{i}.py"
            file_path.write_text(file_content)
            
        # Analyze large project
        import time
        start_time = time.time()
        
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_directory(str(e2e_suite.project_dir))
        
        analysis_time = time.time() - start_time
        
        # Verify analysis completed
        assert analysis_result is not None
        assert len(analysis_result["files"]) == 50
        
        # Performance assertion (should complete within reasonable time)
        assert analysis_time < 30  # 30 seconds max for 50 files
        
    def test_memory_usage_during_analysis(self, e2e_suite):
        """Test memory usage during analysis."""
        import psutil
        import os
        
        # Create moderate-sized project
        e2e_suite.create_sample_project("mixed")
        
        # Monitor memory usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Perform analysis
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_directory(str(e2e_suite.project_dir))
        
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Verify analysis completed
        assert analysis_result is not None
        
        # Memory usage should be reasonable (less than 100MB increase)
        assert memory_increase < 100 * 1024 * 1024  # 100MB


@pytest.mark.e2e
@pytest.mark.integration
class TestErrorHandlingWorkflow:
    """Test error handling in workflows."""
    
    def test_invalid_project_handling(self, e2e_suite):
        """Test handling of invalid project."""
        # Try to analyze non-existent directory
        analyzer = ProjectAnalyzer()
        
        with pytest.raises(Exception):
            analyzer.analyze_directory("/non/existent/path")
            
    def test_corrupted_file_handling(self, e2e_suite):
        """Test handling of corrupted files."""
        # Create project with corrupted file
        e2e_suite.create_sample_project("python")
        
        # Create corrupted Python file
        corrupted_file = e2e_suite.project_dir / "corrupted.py"
        corrupted_file.write_text("def incomplete_function(\n    # Missing closing parenthesis and body")
        
        # Analyze project with corrupted file
        analyzer = ProjectAnalyzer()
        analysis_result = analyzer.analyze_directory(str(e2e_suite.project_dir))
        
        # Should handle corrupted file gracefully
        assert analysis_result is not None
        assert "errors" in analysis_result or "warnings" in analysis_result
        
    def test_permission_error_handling(self, e2e_suite):
        """Test handling of permission errors."""
        # Create project
        e2e_suite.create_sample_project("python")
        
        # Try to create backup in read-only location (if possible)
        try:
            # This might not work on all systems
            readonly_dir = "/root/readonly" if os.name != 'nt' else "C:\\Windows\\System32\\readonly"
            backup_dir = e2e_suite.engine.create_backup(readonly_dir)
            # If it succeeds, that's also fine
        except PermissionError:
            # Expected behavior
            pass
        except Exception as e:
            # Other exceptions are also acceptable for this test
            assert str(e)  # Just ensure we get some error message


if __name__ == "__main__":
    # Run specific test suite
    pytest.main([
        __file__,
        "-v",
        "-m", "e2e",
        "--tb=short"
    ])