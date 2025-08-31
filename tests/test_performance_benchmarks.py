#!/usr/bin/env python3
"""
Performance Benchmarking Test Suite

This module provides comprehensive performance benchmarks for the CodeMaster system,
measuring execution time, memory usage, and scalability across different scenarios.
"""

import os
import sys
import time
import psutil
import tempfile
import shutil
import statistics
from pathlib import Path
from typing import Dict, List, Any, Callable
import pytest
from unittest.mock import patch

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.refactoring import RefactoringEngine, CodeSmellType
from core.analyzer import ProjectAnalyzer
from core.generator import CodeGenerator
from core.config import ConfigurationManager


class PerformanceBenchmark:
    """Performance benchmarking utilities."""
    
    def __init__(self):
        self.results = {}
        self.temp_dirs = []
        
    def cleanup(self):
        """Clean up temporary directories."""
        for temp_dir in self.temp_dirs:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                
    def create_temp_project(self, size: str = "small") -> Path:
        """Create temporary project of specified size."""
        temp_dir = tempfile.mkdtemp(prefix=f"benchmark_{size}_")
        self.temp_dirs.append(temp_dir)
        project_dir = Path(temp_dir) / "project"
        project_dir.mkdir(parents=True, exist_ok=True)
        
        if size == "small":
            self._create_small_project(project_dir)
        elif size == "medium":
            self._create_medium_project(project_dir)
        elif size == "large":
            self._create_large_project(project_dir)
        elif size == "xlarge":
            self._create_xlarge_project(project_dir)
            
        return project_dir
        
    def _create_small_project(self, project_dir: Path):
        """Create small project (5-10 files)."""
        for i in range(5):
            content = self._generate_python_file_content(i, complexity="low")
            (project_dir / f"module_{i}.py").write_text(content)
            
    def _create_medium_project(self, project_dir: Path):
        """Create medium project (20-50 files)."""
        for i in range(25):
            content = self._generate_python_file_content(i, complexity="medium")
            (project_dir / f"module_{i}.py").write_text(content)
            
        # Add some subdirectories
        for subdir in ["utils", "core", "tests"]:
            sub_path = project_dir / subdir
            sub_path.mkdir(exist_ok=True)
            for j in range(5):
                content = self._generate_python_file_content(j, complexity="medium")
                (sub_path / f"{subdir}_module_{j}.py").write_text(content)
                
    def _create_large_project(self, project_dir: Path):
        """Create large project (100-200 files)."""
        for i in range(100):
            content = self._generate_python_file_content(i, complexity="high")
            (project_dir / f"module_{i}.py").write_text(content)
            
        # Add multiple subdirectories
        for subdir in ["api", "core", "utils", "models", "views", "tests", "config"]:
            sub_path = project_dir / subdir
            sub_path.mkdir(exist_ok=True)
            for j in range(15):
                content = self._generate_python_file_content(j, complexity="high")
                (sub_path / f"{subdir}_module_{j}.py").write_text(content)
                
    def _create_xlarge_project(self, project_dir: Path):
        """Create extra large project (500+ files)."""
        for i in range(200):
            content = self._generate_python_file_content(i, complexity="very_high")
            (project_dir / f"module_{i}.py").write_text(content)
            
        # Add many subdirectories
        subdirs = ["api", "core", "utils", "models", "views", "tests", "config", 
                  "services", "handlers", "middleware", "database", "auth", "cache"]
        for subdir in subdirs:
            sub_path = project_dir / subdir
            sub_path.mkdir(exist_ok=True)
            for j in range(25):
                content = self._generate_python_file_content(j, complexity="very_high")
                (sub_path / f"{subdir}_module_{j}.py").write_text(content)
                
    def _generate_python_file_content(self, index: int, complexity: str = "medium") -> str:
        """Generate Python file content with specified complexity."""
        if complexity == "low":
            return f'''
"""Module {index}."""

class SimpleClass{index}:
    """Simple class {index}."""
    
    def __init__(self):
        self.value = {index}
        
    def get_value(self):
        return self.value
        
    def set_value(self, value):
        self.value = value
'''
        elif complexity == "medium":
            return f'''
"""Module {index} with medium complexity."""

import os
import sys
from typing import List, Dict, Any

class MediumClass{index}:
    """Medium complexity class {index}."""
    
    def __init__(self):
        self.value = {index}
        self.data = []
        self.config = {{}}
        
    def process_data(self, input_data: List[Any]) -> Dict[str, Any]:
        """Process input data."""
        result = {{}}
        for i, item in enumerate(input_data):
            if isinstance(item, str):
                result[f"string_{i}"] = item.upper()
            elif isinstance(item, (int, float)):
                result[f"number_{i}"] = item * 2
            else:
                result[f"other_{i}"] = str(item)
        return result
        
    def validate_input(self, data: Any) -> bool:
        """Validate input data."""
        if not data:
            return False
        if isinstance(data, list) and len(data) == 0:
            return False
        return True
        
    def long_method_with_smell(self):
        """Long method that should be refactored."""
        result = 0
        for i in range(50):
            if i % 2 == 0:
                result += i
            else:
                result -= i
            if i % 10 == 0:
                print(f"Processing {{i}}")
        return result

def utility_function_{index}(a, b, c, d, e):
    """Utility function with many parameters."""
    return a + b + c + d + e
'''
        elif complexity == "high":
            return f'''
"""Module {index} with high complexity and code smells."""

import os
import sys
import json
import time
from typing import List, Dict, Any, Optional, Union
from pathlib import Path

class HighComplexityClass{index}:
    """High complexity class {index} with multiple responsibilities."""
    
    def __init__(self):
        self.value = {index}
        self.data = []
        self.config = {{}}
        self.cache = {{}}
        self.stats = {{}}
        self.errors = []
        self.warnings = []
        self.debug_info = []
        self.temp_files = []
        self.connections = []
        
    def complex_processing_method(self, input_data, output_format="json", 
                                validate=True, cache_results=True,
                                send_notifications=False, log_operations=True,
                                backup_data=False, compress_output=False,
                                encrypt_sensitive=False, audit_trail=True,
                                parallel_processing=False, batch_size=100):
        """Very complex method with too many responsibilities and parameters."""
        # Input validation
        if validate:
            if not input_data:
                raise ValueError("Input data cannot be empty")
            if not isinstance(input_data, (list, dict, str)):
                raise TypeError("Invalid input data type")
                
        # Data preprocessing
        processed_data = []
        if isinstance(input_data, str):
            input_data = json.loads(input_data)
            
        # Main processing loop
        for i, item in enumerate(input_data):
            if isinstance(item, dict):
                processed_item = {{}}
                for key, value in item.items():
                    if isinstance(value, str):
                        processed_item[key] = value.strip().lower()
                    elif isinstance(value, (int, float)):
                        processed_item[key] = value * 1.1
                    elif isinstance(value, list):
                        processed_item[key] = [str(v) for v in value]
                    else:
                        processed_item[key] = str(value)
                        
                # Additional processing
                if len(processed_item) > 0:
                    processed_item["_index"] = i
                    processed_item["_timestamp"] = time.time()
                    processed_data.append(processed_item)
                    
            elif isinstance(item, (int, float)):
                processed_data.append({{
                    "value": item * 2,
                    "_index": i,
                    "_timestamp": time.time()
                }})
            else:
                processed_data.append({{
                    "value": str(item),
                    "_index": i,
                    "_timestamp": time.time()
                }})
                
        # Caching logic
        if cache_results:
            cache_key = hash(str(input_data))
            self.cache[cache_key] = processed_data
            
        # Logging
        if log_operations:
            self.debug_info.append(f"Processed {{len(processed_data)}} items")
            
        # Backup
        if backup_data:
            backup_file = f"backup_{{len(self.temp_files)}}.json"
            try:
                with open(backup_file, 'w') as f:
                    json.dump(processed_data, f)
                self.temp_files.append(backup_file)
            except Exception as e:
                self.errors.append(str(e))
                
        # Output formatting
        if output_format == "json":
            result = json.dumps(processed_data)
        elif output_format == "csv":
            if processed_data:
                headers = list(processed_data[0].keys())
                csv_lines = [",".join(headers)]
                for item in processed_data:
                    csv_lines.append(",".join(str(item.get(h, "")) for h in headers))
                result = "\n".join(csv_lines)
            else:
                result = ""
        elif output_format == "xml":
            xml_lines = ["<data>"]
            for item in processed_data:
                xml_lines.append("  <item>")
                for key, value in item.items():
                    xml_lines.append(f"    <{{key}}>{{value}}</{{key}}>")
                xml_lines.append("  </item>")
            xml_lines.append("</data>")
            result = "\n".join(xml_lines)
        else:
            result = str(processed_data)
            
        # Compression
        if compress_output:
            result = f"COMPRESSED:{{result}}"
            
        # Encryption
        if encrypt_sensitive:
            result = f"ENCRYPTED:{{result}}"
            
        # Notifications
        if send_notifications:
            try:
                print(f"Notification: Processed {{len(processed_data)}} items")
            except Exception as e:
                self.errors.append(str(e))
                
        # Audit trail
        if audit_trail:
            self.stats["last_processed"] = len(processed_data)
            self.stats["total_operations"] = self.stats.get("total_operations", 0) + 1
            self.stats["last_operation_time"] = time.time()
            
        return result
        
    def duplicate_validation_method_1(self, data):
        """Duplicate validation logic - code smell."""
        if not data:
            raise ValueError("Data cannot be empty")
        if not isinstance(data, (list, dict)):
            raise TypeError("Data must be list or dict")
        return True
        
    def duplicate_validation_method_2(self, input_data):
        """Another duplicate validation - code smell."""
        if not input_data:
            raise ValueError("Input data cannot be empty")
        if not isinstance(input_data, (list, dict)):
            raise TypeError("Input data must be list or dict")
        return True
        
    def another_long_method(self):
        """Another long method with nested conditions."""
        result = 0
        for i in range(100):
            if i % 2 == 0:
                if i % 4 == 0:
                    if i % 8 == 0:
                        result += i * 3
                    else:
                        result += i * 2
                else:
                    result += i
            else:
                if i % 3 == 0:
                    if i % 9 == 0:
                        result -= i * 2
                    else:
                        result -= i
                else:
                    result += i // 2
        return result

# Multiple utility functions with parameter smells
def utility_function_many_params_{index}(a, b, c, d, e, f, g, h, i, j, k=None, l=None):
    """Function with too many parameters."""
    return sum(filter(None, [a, b, c, d, e, f, g, h, i, j, k, l]))

def another_utility_{index}(param1, param2, param3, param4, param5, param6, param7):
    """Another function with many parameters."""
    return param1 + param2 + param3 + param4 + param5 + param6 + param7
'''
        else:  # very_high
            return f'''
"""Module {index} with very high complexity and multiple code smells."""

import os
import sys
import json
import time
import threading
import multiprocessing
from typing import List, Dict, Any, Optional, Union, Callable, Tuple
from pathlib import Path
from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum

class ProcessingMode(Enum):
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    ASYNC = "async"

@dataclass
class ProcessingConfig:
    mode: ProcessingMode
    batch_size: int
    timeout: float
    retries: int

class VeryComplexClass{index}:
    """Very complex class with many responsibilities and code smells."""
    
    def __init__(self):
        self.value = {index}
        self.data = []
        self.config = {{}}
        self.cache = {{}}
        self.stats = {{}}
        self.errors = []
        self.warnings = []
        self.debug_info = []
        self.temp_files = []
        self.connections = []
        self.subscribers = []
        self.event_handlers = {{}}
        self.middleware = []
        self.plugins = []
        self.thread_pool = None
        self.process_pool = None
        self.lock = threading.Lock()
        self.condition = threading.Condition()
        self.semaphore = threading.Semaphore(10)
        
    def mega_complex_processing_method(self, input_data, config: ProcessingConfig = None,
                                     output_format="json", validate=True, cache_results=True,
                                     send_notifications=False, log_operations=True,
                                     backup_data=False, compress_output=False,
                                     encrypt_sensitive=False, audit_trail=True,
                                     parallel_processing=False, batch_size=100,
                                     enable_plugins=True, middleware_enabled=True,
                                     event_driven=False, streaming_mode=False,
                                     memory_optimization=True, performance_monitoring=True):
        """Extremely complex method with way too many responsibilities."""
        start_time = time.time()
        
        # Configuration setup
        if config is None:
            config = ProcessingConfig(
                mode=ProcessingMode.SEQUENTIAL,
                batch_size=batch_size,
                timeout=30.0,
                retries=3
            )
            
        # Input validation with multiple checks
        if validate:
            if not input_data:
                raise ValueError("Input data cannot be empty")
            if not isinstance(input_data, (list, dict, str, bytes)):
                raise TypeError("Invalid input data type")
            if isinstance(input_data, str) and len(input_data) > 1000000:
                raise ValueError("Input string too large")
            if isinstance(input_data, list) and len(input_data) > 100000:
                raise ValueError("Input list too large")
                
        # Data preprocessing with multiple formats
        processed_data = []
        if isinstance(input_data, str):
            try:
                input_data = json.loads(input_data)
            except json.JSONDecodeError:
                input_data = input_data.split("\n")
        elif isinstance(input_data, bytes):
            input_data = input_data.decode('utf-8')
            try:
                input_data = json.loads(input_data)
            except json.JSONDecodeError:
                input_data = input_data.split("\n")
                
        # Plugin system
        if enable_plugins:
            for plugin in self.plugins:
                try:
                    input_data = plugin.preprocess(input_data)
                except Exception as e:
                    self.errors.append(f"Plugin error: {{e}}")
                    
        # Middleware processing
        if middleware_enabled:
            for middleware in self.middleware:
                try:
                    input_data = middleware.process(input_data)
                except Exception as e:
                    self.warnings.append(f"Middleware warning: {{e}}")
                    
        # Main processing with different modes
        if config.mode == ProcessingMode.SEQUENTIAL:
            processed_data = self._sequential_processing(input_data, config)
        elif config.mode == ProcessingMode.PARALLEL:
            processed_data = self._parallel_processing(input_data, config)
        elif config.mode == ProcessingMode.ASYNC:
            processed_data = self._async_processing(input_data, config)
            
        # Post-processing
        for i, item in enumerate(processed_data):
            if isinstance(item, dict):
                item["_processing_time"] = time.time() - start_time
                item["_processor_id"] = {index}
                item["_batch_index"] = i // config.batch_size
                
        # Caching with different strategies
        if cache_results:
            cache_key = hash(str(input_data))
            if memory_optimization:
                # Use weak references for large data
                import weakref
                self.cache[cache_key] = weakref.ref(processed_data)
            else:
                self.cache[cache_key] = processed_data
                
        # Event handling
        if event_driven:
            for handler_name, handler in self.event_handlers.items():
                try:
                    handler("data_processed", {{
                        "data_size": len(processed_data),
                        "processing_time": time.time() - start_time
                    }})
                except Exception as e:
                    self.errors.append(f"Event handler error: {{e}}")
                    
        # Performance monitoring
        if performance_monitoring:
            self.stats["processing_times"] = self.stats.get("processing_times", [])
            self.stats["processing_times"].append(time.time() - start_time)
            self.stats["memory_usage"] = self._get_memory_usage()
            
        # Complex output formatting
        result = self._format_output(processed_data, output_format, compress_output, encrypt_sensitive)
        
        # Audit and cleanup
        if audit_trail:
            self._update_audit_trail(len(processed_data), time.time() - start_time)
            
        return result
        
    def _sequential_processing(self, data, config):
        """Sequential processing implementation."""
        result = []
        for item in data:
            processed = self._process_single_item(item)
            result.append(processed)
        return result
        
    def _parallel_processing(self, data, config):
        """Parallel processing implementation."""
        # Mock parallel processing
        return [self._process_single_item(item) for item in data]
        
    def _async_processing(self, data, config):
        """Async processing implementation."""
        # Mock async processing
        return [self._process_single_item(item) for item in data]
        
    def _process_single_item(self, item):
        """Process a single item."""
        if isinstance(item, dict):
            return {{k: str(v).upper() if isinstance(v, str) else v for k, v in item.items()}}
        elif isinstance(item, str):
            return item.upper()
        else:
            return str(item)
            
    def _format_output(self, data, format_type, compress, encrypt):
        """Format output data."""
        if format_type == "json":
            result = json.dumps(data)
        elif format_type == "xml":
            result = self._to_xml(data)
        elif format_type == "csv":
            result = self._to_csv(data)
        else:
            result = str(data)
            
        if compress:
            result = f"COMPRESSED:{{result}}"
        if encrypt:
            result = f"ENCRYPTED:{{result}}"
            
        return result
        
    def _to_xml(self, data):
        """Convert data to XML."""
        return f"<data>{{data}}</data>"
        
    def _to_csv(self, data):
        """Convert data to CSV."""
        return ",".join(str(item) for item in data)
        
    def _get_memory_usage(self):
        """Get current memory usage."""
        import psutil
        return psutil.Process().memory_info().rss
        
    def _update_audit_trail(self, item_count, processing_time):
        """Update audit trail."""
        self.stats["last_processed"] = item_count
        self.stats["total_operations"] = self.stats.get("total_operations", 0) + 1
        self.stats["last_operation_time"] = processing_time
        
    # Multiple duplicate methods
    def validate_data_v1(self, data): pass
    def validate_data_v2(self, data): pass
    def validate_input_v1(self, data): pass
    def validate_input_v2(self, data): pass
    def process_item_v1(self, item): pass
    def process_item_v2(self, item): pass
    def format_output_v1(self, data): pass
    def format_output_v2(self, data): pass
    
# Many utility functions with parameter smells
def mega_function_{index}(a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p=None, q=None, r=None):
    """Function with way too many parameters."""
    return sum(filter(None, [a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r]))
'''
    
    def measure_execution_time(self, func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """Measure execution time of a function."""
        start_time = time.perf_counter()
        start_memory = psutil.Process().memory_info().rss
        
        try:
            result = func(*args, **kwargs)
            success = True
            error = None
        except Exception as e:
            result = None
            success = False
            error = str(e)
            
        end_time = time.perf_counter()
        end_memory = psutil.Process().memory_info().rss
        
        return {
            "execution_time": end_time - start_time,
            "memory_delta": end_memory - start_memory,
            "start_memory": start_memory,
            "end_memory": end_memory,
            "success": success,
            "error": error,
            "result": result
        }
        
    def run_multiple_times(self, func: Callable, iterations: int = 5, *args, **kwargs) -> Dict[str, Any]:
        """Run function multiple times and collect statistics."""
        results = []
        
        for i in range(iterations):
            result = self.measure_execution_time(func, *args, **kwargs)
            results.append(result)
            
        execution_times = [r["execution_time"] for r in results if r["success"]]
        memory_deltas = [r["memory_delta"] for r in results if r["success"]]
        
        if execution_times:
            return {
                "iterations": iterations,
                "successful_runs": len(execution_times),
                "failed_runs": iterations - len(execution_times),
                "avg_execution_time": statistics.mean(execution_times),
                "min_execution_time": min(execution_times),
                "max_execution_time": max(execution_times),
                "median_execution_time": statistics.median(execution_times),
                "stdev_execution_time": statistics.stdev(execution_times) if len(execution_times) > 1 else 0,
                "avg_memory_delta": statistics.mean(memory_deltas),
                "max_memory_delta": max(memory_deltas),
                "results": results
            }
        else:
            return {
                "iterations": iterations,
                "successful_runs": 0,
                "failed_runs": iterations,
                "error": "All runs failed",
                "results": results
            }


@pytest.fixture
def benchmark():
    """Fixture for performance benchmark."""
    bench = PerformanceBenchmark()
    yield bench
    bench.cleanup()


@pytest.mark.performance
@pytest.mark.benchmark
class TestAnalysisPerformance:
    """Test analysis performance across different project sizes."""
    
    def test_small_project_analysis_performance(self, benchmark):
        """Test analysis performance on small project."""
        project_dir = benchmark.create_temp_project("small")
        analyzer = ProjectAnalyzer()
        
        result = benchmark.run_multiple_times(
            analyzer.analyze_directory, 
            iterations=10,
            directory_path=str(project_dir)
        )
        
        # Performance assertions
        assert result["successful_runs"] >= 8  # At least 80% success rate
        assert result["avg_execution_time"] < 2.0  # Less than 2 seconds average
        assert result["max_execution_time"] < 5.0  # Less than 5 seconds max
        assert result["avg_memory_delta"] < 50 * 1024 * 1024  # Less than 50MB average
        
        benchmark.results["small_project_analysis"] = result
        
    def test_medium_project_analysis_performance(self, benchmark):
        """Test analysis performance on medium project."""
        project_dir = benchmark.create_temp_project("medium")
        analyzer = ProjectAnalyzer()
        
        result = benchmark.run_multiple_times(
            analyzer.analyze_directory,
            iterations=5,
            directory_path=str(project_dir)
        )
        
        # Performance assertions
        assert result["successful_runs"] >= 4  # At least 80% success rate
        assert result["avg_execution_time"] < 10.0  # Less than 10 seconds average
        assert result["max_execution_time"] < 20.0  # Less than 20 seconds max
        assert result["avg_memory_delta"] < 100 * 1024 * 1024  # Less than 100MB average
        
        benchmark.results["medium_project_analysis"] = result
        
    def test_large_project_analysis_performance(self, benchmark):
        """Test analysis performance on large project."""
        project_dir = benchmark.create_temp_project("large")
        analyzer = ProjectAnalyzer()
        
        result = benchmark.run_multiple_times(
            analyzer.analyze_directory,
            iterations=3,
            directory_path=str(project_dir)
        )
        
        # Performance assertions
        assert result["successful_runs"] >= 2  # At least 66% success rate
        assert result["avg_execution_time"] < 30.0  # Less than 30 seconds average
        assert result["max_execution_time"] < 60.0  # Less than 60 seconds max
        assert result["avg_memory_delta"] < 200 * 1024 * 1024  # Less than 200MB average
        
        benchmark.results["large_project_analysis"] = result
        
    @pytest.mark.slow
    def test_xlarge_project_analysis_performance(self, benchmark):
        """Test analysis performance on extra large project."""
        project_dir = benchmark.create_temp_project("xlarge")
        analyzer = ProjectAnalyzer()
        
        result = benchmark.run_multiple_times(
            analyzer.analyze_directory,
            iterations=2,
            directory_path=str(project_dir)
        )
        
        # Performance assertions (more lenient for very large projects)
        assert result["successful_runs"] >= 1  # At least 50% success rate
        assert result["avg_execution_time"] < 120.0  # Less than 2 minutes average
        assert result["max_execution_time"] < 300.0  # Less than 5 minutes max
        assert result["avg_memory_delta"] < 500 * 1024 * 1024  # Less than 500MB average
        
        benchmark.results["xlarge_project_analysis"] = result


@pytest.mark.performance
@pytest.mark.benchmark
class TestRefactoringPerformance:
    """Test refactoring performance."""
    
    def test_code_smell_detection_performance(self, benchmark):
        """Test code smell detection performance."""
        project_dir = benchmark.create_temp_project("medium")
        config = ConfigurationManager()
        config.load_default_config()
        engine = RefactoringEngine(config)
        
        result = benchmark.run_multiple_times(
            engine.detect_code_smells,
            iterations=5,
            directory_path=str(project_dir)
        )
        
        # Performance assertions
        assert result["successful_runs"] >= 4
        assert result["avg_execution_time"] < 15.0
        assert result["max_execution_time"] < 30.0
        
        benchmark.results["code_smell_detection"] = result
        
    def test_refactoring_plan_creation_performance(self, benchmark):
        """Test refactoring plan creation performance."""
        project_dir = benchmark.create_temp_project("small")
        config = ConfigurationManager()
        config.load_default_config()
        engine = RefactoringEngine(config)
        
        # First detect code smells
        smells = engine.detect_code_smells(str(project_dir))
        
        if smells:
            result = benchmark.run_multiple_times(
                engine.create_refactoring_plan,
                iterations=10,
                code_smells=smells
            )
            
            # Performance assertions
            assert result["successful_runs"] >= 8
            assert result["avg_execution_time"] < 5.0
            assert result["max_execution_time"] < 10.0
            
            benchmark.results["refactoring_plan_creation"] = result
        else:
            pytest.skip("No code smells detected for plan creation test")
            
    def test_plan_validation_performance(self, benchmark):
        """Test plan validation performance."""
        project_dir = benchmark.create_temp_project("small")
        config = ConfigurationManager()
        config.load_default_config()
        engine = RefactoringEngine(config)
        
        # Create a plan
        smells = engine.detect_code_smells(str(project_dir))
        if smells:
            plan = engine.create_refactoring_plan(smells)
            
            result = benchmark.run_multiple_times(
                engine.validate_plan_safety,
                iterations=20,
                plan=plan
            )
            
            # Performance assertions
            assert result["successful_runs"] >= 18
            assert result["avg_execution_time"] < 1.0
            assert result["max_execution_time"] < 3.0
            
            benchmark.results["plan_validation"] = result
        else:
            pytest.skip("No code smells detected for plan validation test")


@pytest.mark.performance
@pytest.mark.benchmark
class TestCodeGenerationPerformance:
    """Test code generation performance."""
    
    def test_class_generation_performance(self, benchmark):
        """Test class generation performance."""
        generator = CodeGenerator()
        
        class_spec = {
            "name": "TestClass",
            "methods": [f"method_{i}" for i in range(10)],
            "attributes": [f"attr_{i}" for i in range(5)]
        }
        
        result = benchmark.run_multiple_times(
            generator.generate_class,
            iterations=20,
            class_specification=class_spec
        )
        
        # Performance assertions
        assert result["successful_runs"] >= 18
        assert result["avg_execution_time"] < 0.5
        assert result["max_execution_time"] < 2.0
        
        benchmark.results["class_generation"] = result
        
    def test_function_generation_performance(self, benchmark):
        """Test function generation performance."""
        generator = CodeGenerator()
        
        function_spec = {
            "name": "test_function",
            "parameters": [f"param_{i}" for i in range(5)],
            "return_type": "str",
            "docstring": "Test function for performance testing"
        }
        
        result = benchmark.run_multiple_times(
            generator.generate_function,
            iterations=50,
            function_specification=function_spec
        )
        
        # Performance assertions
        assert result["successful_runs"] >= 45
        assert result["avg_execution_time"] < 0.1
        assert result["max_execution_time"] < 0.5
        
        benchmark.results["function_generation"] = result


@pytest.mark.performance
@pytest.mark.benchmark
class TestMemoryUsage:
    """Test memory usage patterns."""
    
    def test_memory_usage_scaling(self, benchmark):
        """Test memory usage scaling with project size."""
        sizes = ["small", "medium", "large"]
        memory_results = {}
        
        for size in sizes:
            project_dir = benchmark.create_temp_project(size)
            analyzer = ProjectAnalyzer()
            
            result = benchmark.measure_execution_time(
                analyzer.analyze_directory,
                directory_path=str(project_dir)
            )
            
            memory_results[size] = {
                "memory_delta": result["memory_delta"],
                "execution_time": result["execution_time"],
                "success": result["success"]
            }
            
        # Memory usage should scale reasonably
        if all(memory_results[size]["success"] for size in sizes):
            small_memory = memory_results["small"]["memory_delta"]
            medium_memory = memory_results["medium"]["memory_delta"]
            large_memory = memory_results["large"]["memory_delta"]
            
            # Memory should increase with project size but not exponentially
            assert medium_memory > small_memory
            assert large_memory > medium_memory
            assert large_memory < small_memory * 20  # Not more than 20x increase
            
        benchmark.results["memory_scaling"] = memory_results
        
    def test_memory_cleanup(self, benchmark):
        """Test memory cleanup after operations."""
        project_dir = benchmark.create_temp_project("medium")
        analyzer = ProjectAnalyzer()
        
        initial_memory = psutil.Process().memory_info().rss
        
        # Perform multiple analyses
        for _ in range(5):
            analyzer.analyze_directory(str(project_dir))
            
        # Force garbage collection
        import gc
        gc.collect()
        
        final_memory = psutil.Process().memory_info().rss
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB)
        assert memory_increase < 100 * 1024 * 1024
        
        benchmark.results["memory_cleanup"] = {
            "initial_memory": initial_memory,
            "final_memory": final_memory,
            "memory_increase": memory_increase
        }


@pytest.mark.performance
@pytest.mark.benchmark
class TestConcurrencyPerformance:
    """Test concurrent operations performance."""
    
    def test_concurrent_analysis(self, benchmark):
        """Test concurrent analysis performance."""
        import threading
        import concurrent.futures
        
        # Create multiple small projects
        project_dirs = [benchmark.create_temp_project("small") for _ in range(5)]
        
        def analyze_project(project_dir):
            analyzer = ProjectAnalyzer()
            return analyzer.analyze_directory(str(project_dir))
            
        start_time = time.perf_counter()
        
        # Run analyses concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            futures = [executor.submit(analyze_project, proj_dir) for proj_dir in project_dirs]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
            
        concurrent_time = time.perf_counter() - start_time
        
        # Run analyses sequentially for comparison
        start_time = time.perf_counter()
        sequential_results = [analyze_project(proj_dir) for proj_dir in project_dirs]
        sequential_time = time.perf_counter() - start_time
        
        # Concurrent should be faster (or at least not much slower)
        speedup = sequential_time / concurrent_time
        
        benchmark.results["concurrency"] = {
            "concurrent_time": concurrent_time,
            "sequential_time": sequential_time,
            "speedup": speedup,
            "concurrent_results_count": len(results),
            "sequential_results_count": len(sequential_results)
        }
        
        # Should have some speedup or at least not be much slower
        assert speedup > 0.8  # At least 80% of sequential performance


if __name__ == "__main__":
    # Run performance benchmarks
    pytest.main([
        __file__,
        "-v",
        "-m", "performance",
        "--tb=short",
        "--benchmark-only"
    ])