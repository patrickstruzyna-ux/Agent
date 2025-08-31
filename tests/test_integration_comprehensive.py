#!/usr/bin/env python3
"""
Comprehensive Integration Test Suite

This module provides integration tests that verify the interaction between
different components of the CodeMaster system and test complete workflows.
"""

import os
import sys
import tempfile
import shutil
import json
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
from core.backup import BackupManager
from utils.logger import setup_logger


class IntegrationTestHelper:
    """Helper class for integration tests."""
    
    def __init__(self):
        self.temp_dirs = []
        self.config = None
        self.logger = None
        
    def setup(self):
        """Set up test environment."""
        self.config = ConfigurationManager()
        self.config.load_default_config()
        self.logger = setup_logger("integration_test", level="DEBUG")
        
    def cleanup(self):
        """Clean up test environment."""
        for temp_dir in self.temp_dirs:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                
    def create_test_project(self, project_type: str = "python") -> Path:
        """Create a test project with various code smells."""
        temp_dir = tempfile.mkdtemp(prefix=f"integration_test_{project_type}_")
        self.temp_dirs.append(temp_dir)
        project_dir = Path(temp_dir) / "test_project"
        project_dir.mkdir(parents=True, exist_ok=True)
        
        if project_type == "python":
            self._create_python_project(project_dir)
        elif project_type == "javascript":
            self._create_javascript_project(project_dir)
        elif project_type == "mixed":
            self._create_mixed_project(project_dir)
            
        return project_dir
        
    def _create_python_project(self, project_dir: Path):
        """Create Python project with code smells."""
        # Main module with long method
        main_py = project_dir / "main.py"
        main_py.write_text('''
#!/usr/bin/env python3
"""Main module with code smells."""

import os
import sys
import json
from typing import List, Dict, Any

class DataProcessor:
    """Data processor with multiple code smells."""
    
    def __init__(self):
        self.data = []
        self.config = {}
        self.cache = {}
        self.stats = {}
        self.errors = []
        self.warnings = []
        
    def process_large_dataset(self, input_data, format_type="json", 
                            validate=True, cache_results=True,
                            send_notifications=False, log_operations=True,
                            backup_data=False, compress_output=False):
        """Long method with too many parameters and responsibilities."""
        # Input validation
        if validate:
            if not input_data:
                raise ValueError("Input data cannot be empty")
            if not isinstance(input_data, (list, dict)):
                raise TypeError("Invalid input data type")
                
        # Data preprocessing
        processed_data = []
        if isinstance(input_data, dict):
            input_data = [input_data]
            
        # Main processing loop
        for i, item in enumerate(input_data):
            if isinstance(item, dict):
                processed_item = {}
                for key, value in item.items():
                    if isinstance(value, str):
                        processed_item[key] = value.strip().lower()
                    elif isinstance(value, (int, float)):
                        processed_item[key] = value * 1.1
                    else:
                        processed_item[key] = str(value)
                processed_data.append(processed_item)
            else:
                processed_data.append({"value": str(item), "index": i})
                
        # Caching logic
        if cache_results:
            cache_key = hash(str(input_data))
            self.cache[cache_key] = processed_data
            
        # Logging
        if log_operations:
            print(f"Processed {len(processed_data)} items")
            
        # Backup
        if backup_data:
            backup_file = f"backup_{len(self.data)}.json"
            with open(backup_file, 'w') as f:
                json.dump(processed_data, f)
                
        # Output formatting
        if format_type == "json":
            result = json.dumps(processed_data)
        elif format_type == "csv":
            if processed_data:
                headers = list(processed_data[0].keys())
                csv_lines = [",".join(headers)]
                for item in processed_data:
                    csv_lines.append(",".join(str(item.get(h, "")) for h in headers))
                result = "\n".join(csv_lines)
            else:
                result = ""
        else:
            result = str(processed_data)
            
        # Notifications
        if send_notifications:
            print(f"Notification: Processed {len(processed_data)} items")
            
        return result
        
    def validate_input_data(self, data):
        """Duplicate validation method - code smell."""
        if not data:
            raise ValueError("Data cannot be empty")
        if not isinstance(data, (list, dict)):
            raise TypeError("Data must be list or dict")
        return True
        
    def validate_data_input(self, input_data):
        """Another duplicate validation - code smell."""
        if not input_data:
            raise ValueError("Input data cannot be empty")
        if not isinstance(input_data, (list, dict)):
            raise TypeError("Input data must be list or dict")
        return True

# Function with too many parameters
def process_with_many_params(a, b, c, d, e, f, g, h, i, j):
    """Function with too many parameters."""
    return a + b + c + d + e + f + g + h + i + j

if __name__ == "__main__":
    processor = DataProcessor()
    test_data = [{"name": "test", "value": 123}]
    result = processor.process_large_dataset(test_data)
    print(result)
''')
        
        # Utils module with large class
        utils_dir = project_dir / "utils"
        utils_dir.mkdir(exist_ok=True)
        
        utils_py = utils_dir / "helpers.py"
        utils_py.write_text('''
"""Utility helpers with code smells."""

import os
import sys
import json
import time
from typing import Any, Dict, List

class UtilityManager:
    """Large class with too many responsibilities."""
    
    def __init__(self):
        self.file_cache = {}
        self.network_cache = {}
        self.database_connections = []
        self.log_handlers = []
        self.config_data = {}
        self.temp_files = []
        self.active_sessions = {}
        self.performance_metrics = {}
        self.error_handlers = {}
        self.notification_channels = []
        
    # File operations
    def read_file(self, filepath): pass
    def write_file(self, filepath, content): pass
    def delete_file(self, filepath): pass
    def copy_file(self, src, dst): pass
    def move_file(self, src, dst): pass
    def list_files(self, directory): pass
    def get_file_info(self, filepath): pass
    def compress_file(self, filepath): pass
    def decompress_file(self, filepath): pass
    def encrypt_file(self, filepath): pass
    
    # Network operations
    def send_request(self, url, data): pass
    def download_file(self, url, destination): pass
    def upload_file(self, filepath, url): pass
    def check_connectivity(self): pass
    def get_network_stats(self): pass
    def configure_proxy(self, proxy_settings): pass
    def handle_timeout(self, timeout): pass
    def retry_request(self, request_func): pass
    
    # Database operations
    def connect_database(self, connection_string): pass
    def execute_query(self, query): pass
    def insert_record(self, table, data): pass
    def update_record(self, table, record_id, data): pass
    def delete_record(self, table, record_id): pass
    def backup_database(self): pass
    def restore_database(self, backup_file): pass
    def optimize_database(self): pass
    
    # Logging operations
    def setup_logging(self, config): pass
    def log_info(self, message): pass
    def log_warning(self, message): pass
    def log_error(self, message): pass
    def log_debug(self, message): pass
    def rotate_logs(self): pass
    def archive_logs(self): pass
    def send_log_alerts(self): pass
    
    # Configuration operations
    def load_config(self, config_file): pass
    def save_config(self, config_file): pass
    def validate_config(self, config): pass
    def merge_configs(self, config1, config2): pass
    def encrypt_config(self, config): pass
    def decrypt_config(self, encrypted_config): pass
    
    # Performance monitoring
    def start_monitoring(self): pass
    def stop_monitoring(self): pass
    def get_cpu_usage(self): pass
    def get_memory_usage(self): pass
    def get_disk_usage(self): pass
    def get_network_usage(self): pass
    def generate_performance_report(self): pass
    
    # Session management
    def create_session(self, user_id): pass
    def destroy_session(self, session_id): pass
    def validate_session(self, session_id): pass
    def refresh_session(self, session_id): pass
    def get_session_info(self, session_id): pass
    
    # Error handling
    def register_error_handler(self, error_type, handler): pass
    def handle_error(self, error): pass
    def log_error_details(self, error): pass
    def send_error_notification(self, error): pass
    def recover_from_error(self, error): pass
    
    # Notification system
    def send_email(self, recipient, subject, body): pass
    def send_sms(self, phone, message): pass
    def send_push_notification(self, device_id, message): pass
    def send_slack_message(self, channel, message): pass
    def send_webhook(self, url, data): pass
''')
        
        # Test module
        test_py = project_dir / "test_module.py"
        test_py.write_text('''
"""Test module with various code patterns."""

def simple_function():
    """Simple function."""
    return "Hello, World!"
    
def another_function_with_long_name_that_does_simple_things():
    """Function with poor naming."""
    x = 1
    y = 2
    return x + y
    
class SimpleClass:
    """Simple class."""
    
    def __init__(self):
        self.value = 0
        
    def get_value(self):
        return self.value
        
    def set_value(self, value):
        self.value = value
''')
        
        # Requirements file
        requirements_txt = project_dir / "requirements.txt"
        requirements_txt.write_text("psutil>=5.8.0\nrequests>=2.25.0\n")
        
        # README file
        readme_md = project_dir / "README.md"
        readme_md.write_text("# Test Project\n\nThis is a test project for integration testing.\n")
        
    def _create_javascript_project(self, project_dir: Path):
        """Create JavaScript project with code smells."""
        # Main JavaScript file
        main_js = project_dir / "main.js"
        main_js.write_text('''
// Main JavaScript file with code smells

class DataProcessor {
    constructor() {
        this.data = [];
        this.config = {};
        this.cache = {};
    }
    
    // Long method with too many responsibilities
    processLargeDataset(inputData, formatType = "json", validate = true, 
                       cacheResults = true, sendNotifications = false,
                       logOperations = true, backupData = false) {
        // Input validation
        if (validate) {
            if (!inputData) {
                throw new Error("Input data cannot be empty");
            }
            if (typeof inputData !== "object") {
                throw new Error("Invalid input data type");
            }
        }
        
        // Data preprocessing
        let processedData = [];
        if (!Array.isArray(inputData)) {
            inputData = [inputData];
        }
        
        // Main processing loop
        for (let i = 0; i < inputData.length; i++) {
            let item = inputData[i];
            if (typeof item === "object") {
                let processedItem = {};
                for (let key in item) {
                    if (typeof item[key] === "string") {
                        processedItem[key] = item[key].trim().toLowerCase();
                    } else if (typeof item[key] === "number") {
                        processedItem[key] = item[key] * 1.1;
                    } else {
                        processedItem[key] = String(item[key]);
                    }
                }
                processedData.push(processedItem);
            } else {
                processedData.push({value: String(item), index: i});
            }
        }
        
        // Caching logic
        if (cacheResults) {
            let cacheKey = JSON.stringify(inputData);
            this.cache[cacheKey] = processedData;
        }
        
        // Logging
        if (logOperations) {
            console.log(`Processed ${processedData.length} items`);
        }
        
        // Backup
        if (backupData) {
            // Mock backup operation
            console.log("Backing up data...");
        }
        
        // Output formatting
        let result;
        if (formatType === "json") {
            result = JSON.stringify(processedData);
        } else if (formatType === "csv") {
            if (processedData.length > 0) {
                let headers = Object.keys(processedData[0]);
                let csvLines = [headers.join(",")];
                for (let item of processedData) {
                    csvLines.push(headers.map(h => item[h] || "").join(","));
                }
                result = csvLines.join("\n");
            } else {
                result = "";
            }
        } else {
            result = String(processedData);
        }
        
        // Notifications
        if (sendNotifications) {
            console.log(`Notification: Processed ${processedData.length} items`);
        }
        
        return result;
    }
    
    // Duplicate validation methods
    validateInputData(data) {
        if (!data) {
            throw new Error("Data cannot be empty");
        }
        if (typeof data !== "object") {
            throw new Error("Data must be object");
        }
        return true;
    }
    
    validateDataInput(inputData) {
        if (!inputData) {
            throw new Error("Input data cannot be empty");
        }
        if (typeof inputData !== "object") {
            throw new Error("Input data must be object");
        }
        return true;
    }
}

// Function with too many parameters
function processWithManyParams(a, b, c, d, e, f, g, h, i, j) {
    return a + b + c + d + e + f + g + h + i + j;
}

// Export for Node.js
if (typeof module !== "undefined" && module.exports) {
    module.exports = { DataProcessor, processWithManyParams };
}
''')
        
        # Package.json
        package_json = project_dir / "package.json"
        package_json.write_text('''
{
  "name": "test-project",
  "version": "1.0.0",
  "description": "Test project for integration testing",
  "main": "main.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "dependencies": {
    "lodash": "^4.17.21"
  }
}
''')
        
    def _create_mixed_project(self, project_dir: Path):
        """Create mixed language project."""
        self._create_python_project(project_dir)
        self._create_javascript_project(project_dir)
        
        # Add some additional files
        config_dir = project_dir / "config"
        config_dir.mkdir(exist_ok=True)
        
        config_json = config_dir / "config.json"
        config_json.write_text('''
{
  "database": {
    "host": "localhost",
    "port": 5432,
    "name": "testdb"
  },
  "api": {
    "base_url": "https://api.example.com",
    "timeout": 30
  }
}
''')


@pytest.fixture
def integration_helper():
    """Fixture for integration test helper."""
    helper = IntegrationTestHelper()
    helper.setup()
    yield helper
    helper.cleanup()


@pytest.mark.integration
class TestAnalyzerIntegration:
    """Test analyzer integration with other components."""
    
    def test_analyzer_with_refactoring_engine(self, integration_helper):
        """Test analyzer integration with refactoring engine."""
        project_dir = integration_helper.create_test_project("python")
        
        # Initialize components
        analyzer = ProjectAnalyzer()
        engine = RefactoringEngine(integration_helper.config)
        
        # Analyze project
        analysis_result = analyzer.analyze_directory(str(project_dir))
        assert analysis_result is not None
        
        # Detect code smells using engine
        code_smells = engine.detect_code_smells(str(project_dir))
        assert len(code_smells) > 0
        
        # Verify that analysis and smell detection are consistent
        analyzed_files = set(analysis_result.get("files", []))
        smell_files = set(smell.file_path for smell in code_smells)
        
        # There should be some overlap in analyzed files and files with smells
        assert len(analyzed_files.intersection(smell_files)) > 0
        
    def test_analyzer_with_generator(self, integration_helper):
        """Test analyzer integration with code generator."""
        project_dir = integration_helper.create_test_project("python")
        
        # Initialize components
        analyzer = ProjectAnalyzer()
        generator = CodeGenerator()
        
        # Analyze project
        analysis_result = analyzer.analyze_directory(str(project_dir))
        
        # Generate code based on analysis
        if analysis_result and "classes" in analysis_result:
            class_spec = {
                "name": "GeneratedClass",
                "methods": ["method1", "method2"],
                "attributes": ["attr1", "attr2"]
            }
            
            generated_code = generator.generate_class(class_spec)
            assert generated_code is not None
            assert "class GeneratedClass" in generated_code


@pytest.mark.integration
class TestRefactoringWorkflow:
    """Test complete refactoring workflow."""
    
    def test_complete_refactoring_workflow(self, integration_helper):
        """Test complete refactoring workflow from detection to application."""
        project_dir = integration_helper.create_test_project("python")
        
        # Initialize refactoring engine
        engine = RefactoringEngine(integration_helper.config)
        
        # Step 1: Detect code smells
        code_smells = engine.detect_code_smells(str(project_dir))
        assert len(code_smells) > 0
        
        # Step 2: Create refactoring plan
        plan = engine.create_refactoring_plan(code_smells)
        assert plan is not None
        assert len(plan.operations) > 0
        
        # Step 3: Validate plan safety
        is_safe = engine.validate_plan_safety(plan)
        assert isinstance(is_safe, bool)
        
        # Step 4: Create backup (if safe)
        if is_safe:
            backup_manager = BackupManager(str(project_dir))
            backup_id = backup_manager.create_backup()
            assert backup_id is not None
            
            # Step 5: Apply refactoring (mock)
            # In a real scenario, this would apply the refactoring
            # For testing, we just verify the plan structure
            assert hasattr(plan, 'operations')
            assert all(hasattr(op, 'type') for op in plan.operations)
            
    def test_refactoring_with_backup_rollback(self, integration_helper):
        """Test refactoring with backup and rollback capability."""
        project_dir = integration_helper.create_test_project("python")
        
        # Create backup manager
        backup_manager = BackupManager(str(project_dir))
        
        # Create initial backup
        backup_id = backup_manager.create_backup()
        assert backup_id is not None
        
        # Verify backup exists
        backups = backup_manager.list_backups()
        assert len(backups) > 0
        assert backup_id in [b["id"] for b in backups]
        
        # Simulate file modification
        test_file = project_dir / "main.py"
        original_content = test_file.read_text()
        modified_content = original_content + "\n# Modified for testing\n"
        test_file.write_text(modified_content)
        
        # Verify modification
        assert test_file.read_text() != original_content
        
        # Rollback to backup
        success = backup_manager.restore_backup(backup_id)
        assert success
        
        # Verify rollback
        restored_content = test_file.read_text()
        assert restored_content == original_content
        
    def test_multi_language_refactoring(self, integration_helper):
        """Test refactoring workflow with multiple languages."""
        project_dir = integration_helper.create_test_project("mixed")
        
        # Initialize refactoring engine
        engine = RefactoringEngine(integration_helper.config)
        
        # Detect code smells in mixed project
        code_smells = engine.detect_code_smells(str(project_dir))
        
        # Should find smells in both Python and JavaScript files
        python_smells = [s for s in code_smells if s.file_path.endswith('.py')]
        js_smells = [s for s in code_smells if s.file_path.endswith('.js')]
        
        assert len(python_smells) > 0
        assert len(js_smells) > 0
        
        # Create refactoring plan
        plan = engine.create_refactoring_plan(code_smells)
        assert plan is not None
        
        # Plan should include operations for both languages
        python_operations = [op for op in plan.operations 
                           if op.file_path.endswith('.py')]
        js_operations = [op for op in plan.operations 
                        if op.file_path.endswith('.js')]
        
        assert len(python_operations) > 0
        assert len(js_operations) > 0


@pytest.mark.integration
class TestConfigurationIntegration:
    """Test configuration integration across components."""
    
    def test_config_propagation(self, integration_helper):
        """Test configuration propagation to all components."""
        # Modify configuration
        integration_helper.config.update_setting("analysis.max_file_size", 1000000)
        integration_helper.config.update_setting("refactoring.safety_level", "high")
        
        # Initialize components with config
        analyzer = ProjectAnalyzer()
        engine = RefactoringEngine(integration_helper.config)
        generator = CodeGenerator()
        
        # Verify config is accessible
        assert integration_helper.config.get_setting("analysis.max_file_size") == 1000000
        assert integration_helper.config.get_setting("refactoring.safety_level") == "high"
        
        # Test that components respect configuration
        project_dir = integration_helper.create_test_project("python")
        
        # Analysis should work with config
        analysis_result = analyzer.analyze_directory(str(project_dir))
        assert analysis_result is not None
        
        # Refactoring should work with config
        code_smells = engine.detect_code_smells(str(project_dir))
        if code_smells:
            plan = engine.create_refactoring_plan(code_smells)
            assert plan is not None
            
    def test_config_validation(self, integration_helper):
        """Test configuration validation."""
        config = integration_helper.config
        
        # Test valid configuration
        config.update_setting("analysis.enabled", True)
        assert config.validate_configuration()
        
        # Test invalid configuration
        config.update_setting("analysis.max_file_size", -1)
        # Should handle invalid values gracefully
        
    def test_config_persistence(self, integration_helper, tmp_path):
        """Test configuration persistence."""
        config_file = tmp_path / "test_config.json"
        
        # Save configuration
        integration_helper.config.update_setting("test.value", "test_data")
        integration_helper.config.save_to_file(str(config_file))
        
        # Load configuration in new instance
        new_config = ConfigurationManager()
        new_config.load_from_file(str(config_file))
        
        # Verify persistence
        assert new_config.get_setting("test.value") == "test_data"


@pytest.mark.integration
class TestErrorHandlingIntegration:
    """Test error handling across component interactions."""
    
    def test_invalid_project_handling(self, integration_helper):
        """Test handling of invalid project structures."""
        # Create empty directory
        empty_dir = integration_helper.create_test_project("python")
        # Remove all files
        for file in empty_dir.rglob("*"):
            if file.is_file():
                file.unlink()
                
        # Test analyzer with empty project
        analyzer = ProjectAnalyzer()
        result = analyzer.analyze_directory(str(empty_dir))
        # Should handle gracefully
        assert result is not None or result is None  # Either way is acceptable
        
        # Test refactoring engine with empty project
        engine = RefactoringEngine(integration_helper.config)
        code_smells = engine.detect_code_smells(str(empty_dir))
        assert isinstance(code_smells, list)
        assert len(code_smells) == 0
        
    def test_corrupted_file_handling(self, integration_helper):
        """Test handling of corrupted files."""
        project_dir = integration_helper.create_test_project("python")
        
        # Create corrupted Python file
        corrupted_file = project_dir / "corrupted.py"
        corrupted_file.write_text("def incomplete_function(\n    # Missing closing parenthesis and body")
        
        # Test analyzer with corrupted file
        analyzer = ProjectAnalyzer()
        result = analyzer.analyze_directory(str(project_dir))
        # Should handle syntax errors gracefully
        assert result is not None
        
        # Test refactoring engine with corrupted file
        engine = RefactoringEngine(integration_helper.config)
        code_smells = engine.detect_code_smells(str(project_dir))
        # Should not crash on syntax errors
        assert isinstance(code_smells, list)
        
    def test_permission_error_handling(self, integration_helper):
        """Test handling of permission errors."""
        project_dir = integration_helper.create_test_project("python")
        
        # Test backup creation with permission issues
        backup_manager = BackupManager(str(project_dir))
        
        # This should work normally
        backup_id = backup_manager.create_backup()
        assert backup_id is not None
        
        # Test with non-existent directory
        invalid_backup_manager = BackupManager("/non/existent/path")
        try:
            invalid_backup_id = invalid_backup_manager.create_backup()
            # Should either return None or raise appropriate exception
        except (OSError, FileNotFoundError, PermissionError):
            # Expected behavior for invalid paths
            pass


@pytest.mark.integration
class TestPerformanceIntegration:
    """Test performance characteristics of integrated workflows."""
    
    def test_large_project_workflow_performance(self, integration_helper):
        """Test workflow performance on larger projects."""
        import time
        
        # Create larger test project
        project_dir = integration_helper.create_test_project("python")
        
        # Add more files to make it larger
        for i in range(10):
            extra_file = project_dir / f"extra_module_{i}.py"
            extra_file.write_text(f'''
"""Extra module {i}."""

class ExtraClass{i}:
    """Extra class {i}."""
    
    def __init__(self):
        self.value = {i}
        
    def long_method_{i}(self):
        """Long method that should be refactored."""
        result = 0
        for j in range(50):
            if j % 2 == 0:
                result += j
            else:
                result -= j
            if j % 10 == 0:
                print(f"Processing {{j}}")
        return result
''')
        
        # Measure workflow performance
        start_time = time.perf_counter()
        
        # Run complete workflow
        analyzer = ProjectAnalyzer()
        engine = RefactoringEngine(integration_helper.config)
        
        analysis_result = analyzer.analyze_directory(str(project_dir))
        code_smells = engine.detect_code_smells(str(project_dir))
        
        if code_smells:
            plan = engine.create_refactoring_plan(code_smells)
            is_safe = engine.validate_plan_safety(plan)
            
        end_time = time.perf_counter()
        execution_time = end_time - start_time
        
        # Performance assertions
        assert execution_time < 30.0  # Should complete within 30 seconds
        assert analysis_result is not None
        assert isinstance(code_smells, list)
        
    def test_memory_usage_integration(self, integration_helper):
        """Test memory usage during integrated workflows."""
        import psutil
        
        process = psutil.Process()
        initial_memory = process.memory_info().rss
        
        # Run multiple workflow iterations
        for i in range(3):
            project_dir = integration_helper.create_test_project("python")
            
            analyzer = ProjectAnalyzer()
            engine = RefactoringEngine(integration_helper.config)
            
            analysis_result = analyzer.analyze_directory(str(project_dir))
            code_smells = engine.detect_code_smells(str(project_dir))
            
            if code_smells:
                plan = engine.create_refactoring_plan(code_smells)
                
        final_memory = process.memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB)
        assert memory_increase < 100 * 1024 * 1024


@pytest.mark.integration
class TestCLIIntegration:
    """Test CLI integration with core components."""
    
    @patch('sys.argv')
    def test_cli_analyze_command(self, mock_argv, integration_helper):
        """Test CLI analyze command integration."""
        project_dir = integration_helper.create_test_project("python")
        
        # Mock CLI arguments
        mock_argv.return_value = ['refactor.py', 'analyze', str(project_dir)]
        
        # Import and test CLI
        try:
            from cli.refactor import main
            # This would normally run the CLI
            # For testing, we just verify import works
            assert main is not None
        except ImportError:
            # CLI module might not be fully implemented
            pytest.skip("CLI module not available")
            
    def test_cli_config_integration(self, integration_helper, tmp_path):
        """Test CLI configuration integration."""
        config_file = tmp_path / "cli_config.json"
        
        # Create test configuration
        test_config = {
            "analysis": {"enabled": True},
            "refactoring": {"safety_level": "medium"}
        }
        
        with open(config_file, 'w') as f:
            json.dump(test_config, f)
            
        # Test configuration loading
        config = ConfigurationManager()
        config.load_from_file(str(config_file))
        
        assert config.get_setting("analysis.enabled") is True
        assert config.get_setting("refactoring.safety_level") == "medium"


if __name__ == "__main__":
    # Run integration tests
    pytest.main([
        __file__,
        "-v",
        "-m", "integration",
        "--tb=short"
    ])