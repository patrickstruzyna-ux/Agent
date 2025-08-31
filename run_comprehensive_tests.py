#!/usr/bin/env python3
"""Comprehensive test runner for CodeMaster system.

This script orchestrates the execution of all test suites including unit tests,
integration tests, end-to-end tests, performance benchmarks, and generates
comprehensive reports.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import tempfile
import shutil

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

try:
    import psutil
except ImportError:
    psutil = None


class TestResult:
    """Represents the result of a test execution."""
    
    def __init__(self, name: str, success: bool, duration: float, 
                 output: str = "", error: str = "", details: Dict = None):
        self.name = name
        self.success = success
        self.duration = duration
        self.output = output
        self.error = error
        self.details = details or {}
        self.timestamp = datetime.now().isoformat()


class TestSuite:
    """Represents a collection of related tests."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.results: List[TestResult] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
    
    @property
    def duration(self) -> float:
        """Total duration of the test suite."""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
    
    @property
    def success_rate(self) -> float:
        """Success rate as a percentage."""
        if not self.results:
            return 0.0
        successful = sum(1 for r in self.results if r.success)
        return (successful / len(self.results)) * 100
    
    @property
    def total_tests(self) -> int:
        """Total number of tests in the suite."""
        return len(self.results)
    
    @property
    def passed_tests(self) -> int:
        """Number of passed tests."""
        return sum(1 for r in self.results if r.success)
    
    @property
    def failed_tests(self) -> int:
        """Number of failed tests."""
        return sum(1 for r in self.results if not r.success)


class ComprehensiveTestRunner:
    """Main test runner that orchestrates all test suites."""
    
    def __init__(self, project_root: Path, output_dir: Path = None):
        self.project_root = Path(project_root)
        self.output_dir = output_dir or (self.project_root / "test_reports")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.test_suites: List[TestSuite] = []
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        
        # System information
        self.system_info = self._collect_system_info()
        
        # Test configuration
        self.config = {
            "timeout": 300,  # 5 minutes per test suite
            "parallel": False,
            "coverage": True,
            "verbose": True,
            "benchmark": True,
            "generate_html_report": True
        }
    
    def configure(self, **kwargs):
        """Configure test runner options."""
        self.config.update(kwargs)
    
    def run_all_tests(self, test_types: List[str] = None) -> Dict[str, Any]:
        """Run all configured test suites."""
        
        if test_types is None:
            test_types = ["unit", "integration", "e2e", "performance", "cli"]
        
        self.start_time = datetime.now()
        print(f"🚀 Starting comprehensive test run at {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📁 Project root: {self.project_root}")
        print(f"📊 Output directory: {self.output_dir}")
        print(f"🔧 Test types: {', '.join(test_types)}")
        print("=" * 80)
        
        try:
            # Run each test suite
            if "unit" in test_types:
                self._run_unit_tests()
            
            if "integration" in test_types:
                self._run_integration_tests()
            
            if "e2e" in test_types:
                self._run_e2e_tests()
            
            if "performance" in test_types:
                self._run_performance_tests()
            
            if "cli" in test_types:
                self._run_cli_tests()
            
            # Additional test suites
            if "security" in test_types:
                self._run_security_tests()
            
            if "compatibility" in test_types:
                self._run_compatibility_tests()
            
        except KeyboardInterrupt:
            print("\n⚠️  Test run interrupted by user")
        except Exception as e:
            print(f"\n❌ Test run failed with error: {e}")
        finally:
            self.end_time = datetime.now()
        
        # Generate reports
        report = self._generate_comprehensive_report()
        self._save_reports(report)
        self._print_summary()
        
        return report
    
    def _run_unit_tests(self):
        """Run unit tests."""
        suite = TestSuite("Unit Tests", "Individual component testing")
        suite.start_time = datetime.now()
        
        print("\n🧪 Running Unit Tests...")
        
        # Run pytest with unit test markers
        cmd = [
            sys.executable, "-m", "pytest",
            "tests/",
            "-m", "unit or not (integration or e2e or performance)",
            "-v",
            "--tb=short",
            "--durations=10"
        ]
        
        if self.config["coverage"]:
            cmd.extend([
                "--cov=src",
                "--cov-report=html:test_reports/coverage_unit",
                "--cov-report=xml:test_reports/coverage_unit.xml"
            ])
        
        result = self._run_command(cmd, "Unit Tests")
        suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_integration_tests(self):
        """Run integration tests."""
        suite = TestSuite("Integration Tests", "Component interaction testing")
        suite.start_time = datetime.now()
        
        print("\n🔗 Running Integration Tests...")
        
        cmd = [
            sys.executable, "-m", "pytest",
            "tests/test_integration_comprehensive.py",
            "-m", "integration",
            "-v",
            "--tb=short"
        ]
        
        result = self._run_command(cmd, "Integration Tests")
        suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_e2e_tests(self):
        """Run end-to-end tests."""
        suite = TestSuite("End-to-End Tests", "Complete workflow testing")
        suite.start_time = datetime.now()
        
        print("\n🎯 Running End-to-End Tests...")
        
        cmd = [
            sys.executable, "-m", "pytest",
            "tests/test_e2e_comprehensive.py",
            "-m", "e2e",
            "-v",
            "--tb=short",
            "-s"  # Don't capture output for e2e tests
        ]
        
        result = self._run_command(cmd, "End-to-End Tests")
        suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_performance_tests(self):
        """Run performance benchmark tests."""
        suite = TestSuite("Performance Tests", "Performance and benchmark testing")
        suite.start_time = datetime.now()
        
        print("\n⚡ Running Performance Tests...")
        
        cmd = [
            sys.executable, "-m", "pytest",
            "tests/test_performance_benchmarks.py",
            "-m", "performance",
            "-v",
            "--tb=short",
            "--benchmark-only",
            "--benchmark-json=test_reports/benchmark_results.json"
        ]
        
        if self.config["benchmark"]:
            cmd.append("--benchmark-histogram=test_reports/benchmark_histogram")
        
        result = self._run_command(cmd, "Performance Tests")
        suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_cli_tests(self):
        """Run CLI interface tests."""
        suite = TestSuite("CLI Tests", "Command-line interface testing")
        suite.start_time = datetime.now()
        
        print("\n💻 Running CLI Tests...")
        
        # Test basic CLI functionality
        cli_tests = [
            ("CLI Help", [sys.executable, "-m", "src.cli", "--help"]),
            ("CLI Version", [sys.executable, "-m", "src.cli", "--version"]),
            ("CLI Analyze", [sys.executable, "-m", "src.cli", "analyze", "--help"]),
            ("CLI Refactor", [sys.executable, "-m", "src.cli", "refactor", "--help"]),
            ("CLI Generate", [sys.executable, "-m", "src.cli", "generate", "--help"])
        ]
        
        for test_name, cmd in cli_tests:
            result = self._run_command(cmd, test_name)
            suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_security_tests(self):
        """Run security-focused tests."""
        suite = TestSuite("Security Tests", "Security vulnerability testing")
        suite.start_time = datetime.now()
        
        print("\n🔒 Running Security Tests...")
        
        # Run bandit for security issues
        security_tests = [
            ("Bandit Security Scan", ["bandit", "-r", "src/", "-f", "json", "-o", "test_reports/bandit_report.json"]),
            ("Safety Check", ["safety", "check", "--json", "--output", "test_reports/safety_report.json"])
        ]
        
        for test_name, cmd in security_tests:
            result = self._run_command(cmd, test_name, ignore_errors=True)
            suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_compatibility_tests(self):
        """Run compatibility tests across different environments."""
        suite = TestSuite("Compatibility Tests", "Cross-environment compatibility testing")
        suite.start_time = datetime.now()
        
        print("\n🌐 Running Compatibility Tests...")
        
        # Test import compatibility
        compatibility_tests = [
            ("Import Test", [sys.executable, "-c", "import src.core; print('Core imports OK')"]),
            ("Dependencies Test", [sys.executable, "-c", "import sys; print(f'Python {sys.version}')"]),
        ]
        
        for test_name, cmd in compatibility_tests:
            result = self._run_command(cmd, test_name)
            suite.results.append(result)
        
        suite.end_time = datetime.now()
        self.test_suites.append(suite)
    
    def _run_command(self, cmd: List[str], test_name: str, ignore_errors: bool = False) -> TestResult:
        """Run a command and return the test result."""
        start_time = time.time()
        
        try:
            print(f"  ▶️  {test_name}...")
            
            # Change to project directory
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=self.config["timeout"]
            )
            
            duration = time.time() - start_time
            success = result.returncode == 0 or ignore_errors
            
            if success:
                print(f"    ✅ {test_name} passed ({duration:.2f}s)")
            else:
                print(f"    ❌ {test_name} failed ({duration:.2f}s)")
                if result.stderr:
                    print(f"    Error: {result.stderr[:200]}...")
            
            return TestResult(
                name=test_name,
                success=success,
                duration=duration,
                output=result.stdout,
                error=result.stderr,
                details={
                    "command": " ".join(cmd),
                    "return_code": result.returncode
                }
            )
            
        except subprocess.TimeoutExpired:
            duration = time.time() - start_time
            print(f"    ⏰ {test_name} timed out ({duration:.2f}s)")
            return TestResult(
                name=test_name,
                success=False,
                duration=duration,
                error=f"Test timed out after {self.config['timeout']} seconds",
                details={"command": " ".join(cmd), "timeout": True}
            )
        
        except Exception as e:
            duration = time.time() - start_time
            print(f"    💥 {test_name} crashed ({duration:.2f}s): {e}")
            return TestResult(
                name=test_name,
                success=False,
                duration=duration,
                error=str(e),
                details={"command": " ".join(cmd), "exception": True}
            )
    
    def _collect_system_info(self) -> Dict[str, Any]:
        """Collect system information for the report."""
        info = {
            "python_version": sys.version,
            "platform": sys.platform,
            "cwd": str(Path.cwd()),
            "timestamp": datetime.now().isoformat()
        }
        
        if psutil:
            info.update({
                "cpu_count": psutil.cpu_count(),
                "memory_total": psutil.virtual_memory().total,
                "disk_usage": psutil.disk_usage('.').total
            })
        
        return info
    
    def _generate_comprehensive_report(self) -> Dict[str, Any]:
        """Generate a comprehensive test report."""
        total_duration = (self.end_time - self.start_time).total_seconds() if self.start_time and self.end_time else 0
        
        # Calculate overall statistics
        total_tests = sum(suite.total_tests for suite in self.test_suites)
        total_passed = sum(suite.passed_tests for suite in self.test_suites)
        total_failed = sum(suite.failed_tests for suite in self.test_suites)
        overall_success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        report = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "project_root": str(self.project_root),
                "total_duration": total_duration,
                "system_info": self.system_info,
                "config": self.config
            },
            "summary": {
                "total_suites": len(self.test_suites),
                "total_tests": total_tests,
                "total_passed": total_passed,
                "total_failed": total_failed,
                "overall_success_rate": overall_success_rate,
                "status": "PASSED" if total_failed == 0 else "FAILED"
            },
            "test_suites": []
        }
        
        # Add detailed suite information
        for suite in self.test_suites:
            suite_data = {
                "name": suite.name,
                "description": suite.description,
                "duration": suite.duration,
                "total_tests": suite.total_tests,
                "passed_tests": suite.passed_tests,
                "failed_tests": suite.failed_tests,
                "success_rate": suite.success_rate,
                "results": []
            }
            
            for result in suite.results:
                suite_data["results"].append({
                    "name": result.name,
                    "success": result.success,
                    "duration": result.duration,
                    "timestamp": result.timestamp,
                    "error": result.error if result.error else None,
                    "details": result.details
                })
            
            report["test_suites"].append(suite_data)
        
        return report
    
    def _save_reports(self, report: Dict[str, Any]):
        """Save test reports in various formats."""
        
        # Save JSON report
        json_path = self.output_dir / "test_results.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        # Save HTML report if configured
        if self.config["generate_html_report"]:
            self._generate_html_report(report)
        
        # Save JUnit XML for CI integration
        self._generate_junit_xml(report)
        
        print(f"\n📄 Reports saved to: {self.output_dir}")
        print(f"  📊 JSON Report: {json_path}")
        if self.config["generate_html_report"]:
            print(f"  🌐 HTML Report: {self.output_dir / 'test_report.html'}")
        print(f"  🔧 JUnit XML: {self.output_dir / 'junit_results.xml'}")
    
    def _generate_html_report(self, report: Dict[str, Any]):
        """Generate an HTML test report."""
        html_content = f'''
<!DOCTYPE html>
<html>
<head>
    <title>CodeMaster Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .summary {{ margin: 20px 0; }}
        .suite {{ margin: 20px 0; border: 1px solid #ddd; border-radius: 5px; }}
        .suite-header {{ background: #f8f9fa; padding: 15px; font-weight: bold; }}
        .suite-content {{ padding: 15px; }}
        .test-result {{ margin: 10px 0; padding: 10px; border-radius: 3px; }}
        .passed {{ background: #d4edda; border-left: 4px solid #28a745; }}
        .failed {{ background: #f8d7da; border-left: 4px solid #dc3545; }}
        .stats {{ display: flex; gap: 20px; }}
        .stat {{ text-align: center; }}
        .stat-value {{ font-size: 2em; font-weight: bold; }}
        .stat-label {{ color: #666; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧪 CodeMaster Comprehensive Test Report</h1>
        <p>Generated: {report['metadata']['generated_at']}</p>
        <p>Duration: {report['metadata']['total_duration']:.2f} seconds</p>
        <p>Status: <strong>{report['summary']['status']}</strong></p>
    </div>
    
    <div class="summary">
        <h2>📊 Summary</h2>
        <div class="stats">
            <div class="stat">
                <div class="stat-value">{report['summary']['total_tests']}</div>
                <div class="stat-label">Total Tests</div>
            </div>
            <div class="stat">
                <div class="stat-value" style="color: #28a745;">{report['summary']['total_passed']}</div>
                <div class="stat-label">Passed</div>
            </div>
            <div class="stat">
                <div class="stat-value" style="color: #dc3545;">{report['summary']['total_failed']}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat">
                <div class="stat-value">{report['summary']['overall_success_rate']:.1f}%</div>
                <div class="stat-label">Success Rate</div>
            </div>
        </div>
    </div>
'''
        
        # Add test suites
        for suite in report['test_suites']:
            html_content += f'''
    <div class="suite">
        <div class="suite-header">
            {suite['name']} - {suite['passed_tests']}/{suite['total_tests']} passed ({suite['success_rate']:.1f}%)
        </div>
        <div class="suite-content">
            <p>{suite['description']}</p>
            <p>Duration: {suite['duration']:.2f} seconds</p>
'''
            
            for result in suite['results']:
                status_class = "passed" if result['success'] else "failed"
                status_icon = "✅" if result['success'] else "❌"
                
                html_content += f'''
            <div class="test-result {status_class}">
                <strong>{status_icon} {result['name']}</strong> ({result['duration']:.2f}s)
'''
                if result['error']:
                    html_content += f'<br><code>{result["error"][:200]}...</code>'
                
                html_content += '</div>'
            
            html_content += '</div></div>'
        
        html_content += '''
</body>
</html>
'''
        
        html_path = self.output_dir / "test_report.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _generate_junit_xml(self, report: Dict[str, Any]):
        """Generate JUnit XML for CI integration."""
        xml_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<testsuites tests="{report['summary']['total_tests']}" failures="{report['summary']['total_failed']}" time="{report['metadata']['total_duration']:.2f}">
'''
        
        for suite in report['test_suites']:
            xml_content += f'  <testsuite name="{suite["name"]}" tests="{suite["total_tests"]}" failures="{suite["failed_tests"]}" time="{suite["duration"]:.2f}">\n'
            
            for result in suite['results']:
                xml_content += f'    <testcase name="{result["name"]}" time="{result["duration"]:.2f}">'
                
                if not result['success']:
                    xml_content += f'\n      <failure message="Test failed">{result["error"]}</failure>\n    '
                
                xml_content += '</testcase>\n'
            
            xml_content += '  </testsuite>\n'
        
        xml_content += '</testsuites>\n'
        
        xml_path = self.output_dir / "junit_results.xml"
        with open(xml_path, 'w', encoding='utf-8') as f:
            f.write(xml_content)
    
    def _print_summary(self):
        """Print a summary of test results."""
        print("\n" + "=" * 80)
        print("📋 TEST SUMMARY")
        print("=" * 80)
        
        total_tests = sum(suite.total_tests for suite in self.test_suites)
        total_passed = sum(suite.passed_tests for suite in self.test_suites)
        total_failed = sum(suite.failed_tests for suite in self.test_suites)
        overall_success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        print(f"🎯 Total Tests: {total_tests}")
        print(f"✅ Passed: {total_passed}")
        print(f"❌ Failed: {total_failed}")
        print(f"📊 Success Rate: {overall_success_rate:.1f}%")
        
        if self.start_time and self.end_time:
            duration = (self.end_time - self.start_time).total_seconds()
            print(f"⏱️  Total Duration: {duration:.2f} seconds")
        
        print("\n📁 Test Suites:")
        for suite in self.test_suites:
            status = "✅" if suite.failed_tests == 0 else "❌"
            print(f"  {status} {suite.name}: {suite.passed_tests}/{suite.total_tests} ({suite.success_rate:.1f}%)")
        
        overall_status = "PASSED" if total_failed == 0 else "FAILED"
        status_icon = "🎉" if total_failed == 0 else "💥"
        print(f"\n{status_icon} Overall Status: {overall_status}")
        print("=" * 80)


def main():
    """Main entry point for the test runner."""
    parser = argparse.ArgumentParser(description="Comprehensive test runner for CodeMaster")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(),
                       help="Project root directory")
    parser.add_argument("--output-dir", type=Path,
                       help="Output directory for test reports")
    parser.add_argument("--test-types", nargs="+", 
                       choices=["unit", "integration", "e2e", "performance", "cli", "security", "compatibility"],
                       default=["unit", "integration", "e2e", "performance", "cli"],
                       help="Types of tests to run")
    parser.add_argument("--timeout", type=int, default=300,
                       help="Timeout for each test suite in seconds")
    parser.add_argument("--no-coverage", action="store_true",
                       help="Disable coverage reporting")
    parser.add_argument("--no-html", action="store_true",
                       help="Disable HTML report generation")
    parser.add_argument("--parallel", action="store_true",
                       help="Run tests in parallel (experimental)")
    parser.add_argument("--verbose", action="store_true", default=True,
                       help="Verbose output")
    
    args = parser.parse_args()
    
    # Create test runner
    runner = ComprehensiveTestRunner(
        project_root=args.project_root,
        output_dir=args.output_dir
    )
    
    # Configure runner
    runner.configure(
        timeout=args.timeout,
        coverage=not args.no_coverage,
        generate_html_report=not args.no_html,
        parallel=args.parallel,
        verbose=args.verbose
    )
    
    # Run tests
    report = runner.run_all_tests(args.test_types)
    
    # Exit with appropriate code
    exit_code = 0 if report["summary"]["total_failed"] == 0 else 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()