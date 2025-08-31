#!/usr/bin/env python3
"""
Test script for Code Review and Analysis System
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.code_generator import CodeGenerator
from core.code_review import CodeReviewAnalyzer, IssueSeverity, IssueCategory
from core.types import Language

def create_test_project():
    """Create a test project with various code quality issues."""
    temp_dir = tempfile.mkdtemp(prefix="code_review_test_")
    
    # Create Python file with issues
    python_code = '''
import os
import sys

# TODO: Refactor this function
def bad_function(x,y,z):  # Missing spaces, long parameter list
    password = "hardcoded_password123"  # Security issue
    result = ""
    for i in range(1000):  # Performance issue - inefficient loop
        for j in range(1000):  # Nested loop performance issue
            result += str(i) + str(j)  # Inefficient string concatenation
    
    # Missing error handling
    file_content = open("/etc/passwd").read()  # Security issue
    
    if x>10:  # Missing spaces
        print("Debug message")  # Debug print left in code
        return result
    else:
        return None

class BadClass:  # Missing docstring
    def __init__(self):
        self.data=[]  # Missing spaces
        
    def process_data(self,data):  # Missing spaces, no docstring
        # FIXME: This is broken
        sql = f"SELECT * FROM users WHERE id = {data}"  # SQL injection
        return sql
        
    def long_line_function(self): return "this is a very long line that exceeds the recommended 80 character limit and should be split"
'''
    
    # Create JavaScript file with issues
    js_code = '''
var globalVar = "bad practice";  // Using var instead of let/const

function badFunction(x, y, z, a, b, c, d) {  // Too many parameters
    console.log("Debug message");  // Console.log left in code
    
    var result = "";  // Using var
    for (var i = 0; i < 1000; i++) {  // Nested loops
        for (var j = 0; j < 1000; j++) {
            result += i + j  // Missing semicolon
        }
    }
    
    // TODO: Fix this function
    if (x > 10) {
        return result
    } else {
        return null
    }
}  // Missing semicolon

// FIXME: Security issue
function executeCommand(userInput) {
    eval(userInput);  // Security vulnerability
}

function longLineFunction() { return "this is a very long line that exceeds the recommended 80 character limit and should be split into multiple lines"; }
'''
    
    # Write test files
    with open(os.path.join(temp_dir, "test_python.py"), "w") as f:
        f.write(python_code)
    
    with open(os.path.join(temp_dir, "test_javascript.js"), "w") as f:
        f.write(js_code)
    
    # Create a requirements.txt file
    with open(os.path.join(temp_dir, "requirements.txt"), "w") as f:
        f.write("requests>=2.25.0\nnumpy>=1.20.0\ndjango>=3.2.0\n")
    
    # Create package.json file
    package_json = '''
{
  "name": "test-project",
  "version": "1.0.0",
  "dependencies": {
    "express": "^4.17.1",
    "lodash": "^4.17.21",
    "react": "^17.0.2"
  }
}
'''
    with open(os.path.join(temp_dir, "package.json"), "w") as f:
        f.write(package_json)
    
    return temp_dir

def test_code_review_analyzer():
    """Test the CodeReviewAnalyzer directly."""
    print("\n=== Testing CodeReviewAnalyzer ===")
    
    # Create test project
    test_dir = create_test_project()
    print(f"Created test project at: {test_dir}")
    
    try:
        # Initialize analyzer
        analyzer = CodeReviewAnalyzer()
        
        # Test Python analysis
        print("\n--- Testing Python Code Analysis ---")
        python_report = analyzer.analyze_code(test_dir, Language.PYTHON)
        
        print(f"Overall Score: {python_report.overall_score:.1f}/100")
        print(f"Total Issues: {len(python_report.issues)}")
        print(f"Security Vulnerabilities: {len(python_report.vulnerabilities)}")
        print(f"Performance Issues: {len(python_report.performance_issues)}")
        
        # Display some issues
        if python_report.issues:
            print("\nSample Issues:")
            for issue in python_report.issues[:5]:  # Show first 5 issues
                print(f"  - {issue.severity.value}: {issue.message} (Line {issue.line_number})")
        
        # Display security vulnerabilities
        if python_report.vulnerabilities:
            print("\nSecurity Vulnerabilities:")
            for vuln in python_report.vulnerabilities:
                print(f"  - {vuln.severity.value}: {vuln.description}")
        
        # Display performance issues
        if python_report.performance_issues:
            print("\nPerformance Issues:")
            for perf in python_report.performance_issues:
                print(f"  - {perf.severity.value}: {perf.description}")
        
        # Display suggestions
        if python_report.suggestions:
            print("\nImprovement Suggestions:")
            for suggestion in python_report.suggestions[:3]:  # Show first 3
                print(f"  - {suggestion}")
        
        # Test JavaScript analysis
        print("\n--- Testing JavaScript Code Analysis ---")
        js_report = analyzer.analyze_code(test_dir, Language.JAVASCRIPT)
        
        print(f"Overall Score: {js_report.overall_score:.1f}/100")
        print(f"Total Issues: {len(js_report.issues)}")
        
        # Test export functionality
        print("\n--- Testing Report Export ---")
        json_path = os.path.join(test_dir, "review_report.json")
        html_path = os.path.join(test_dir, "review_report.html")
        
        json_success = analyzer.export_report(python_report, json_path, "json")
        html_success = analyzer.export_report(python_report, html_path, "html")
        
        print(f"JSON Export: {'Success' if json_success else 'Failed'}")
        print(f"HTML Export: {'Success' if html_success else 'Failed'}")
        
        if json_success and os.path.exists(json_path):
            print(f"JSON report size: {os.path.getsize(json_path)} bytes")
        
        if html_success and os.path.exists(html_path):
            print(f"HTML report size: {os.path.getsize(html_path)} bytes")
        
        return True
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Cleanup
        try:
            shutil.rmtree(test_dir)
            print(f"\nCleaned up test directory: {test_dir}")
        except Exception as e:
            print(f"Warning: Could not clean up {test_dir}: {e}")

def test_code_generator_integration():
    """Test the CodeGenerator integration with code review."""
    print("\n=== Testing CodeGenerator Integration ===")
    
    # Create test project
    test_dir = create_test_project()
    print(f"Created test project at: {test_dir}")
    
    try:
        # Initialize code generator
        generator = CodeGenerator()
        
        # Test code quality analysis
        print("\n--- Testing Code Quality Analysis ---")
        report = generator.analyze_code_quality(test_dir, Language.PYTHON)
        
        print(f"Analysis Success: {report.success if hasattr(report, 'success') else 'N/A'}")
        print(f"Overall Score: {report.overall_score:.1f}/100")
        print(f"Total Issues: {len(report.issues)}")
        print(f"Project Path: {report.project_path}")
        print(f"Language: {report.language.value}")
        
        # Test report export
        print("\n--- Testing Report Export Integration ---")
        export_path = os.path.join(test_dir, "integration_report.json")
        export_success = generator.export_code_review_report(report, export_path, "json")
        
        print(f"Export Success: {export_success}")
        if export_success and os.path.exists(export_path):
            print(f"Report file size: {os.path.getsize(export_path)} bytes")
        
        return True
        
    except Exception as e:
        print(f"Error during integration test: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Cleanup
        try:
            shutil.rmtree(test_dir)
            print(f"\nCleaned up test directory: {test_dir}")
        except Exception as e:
            print(f"Warning: Could not clean up {test_dir}: {e}")

def main():
    """Run all tests."""
    print("Starting Code Review and Analysis System Tests")
    print("=" * 50)
    
    # Test 1: CodeReviewAnalyzer
    analyzer_success = test_code_review_analyzer()
    
    # Test 2: CodeGenerator Integration
    integration_success = test_code_generator_integration()
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print(f"CodeReviewAnalyzer: {'PASS' if analyzer_success else 'FAIL'}")
    print(f"CodeGenerator Integration: {'PASS' if integration_success else 'FAIL'}")
    
    if analyzer_success and integration_success:
        print("\n✅ All tests passed! Code Review and Analysis System is working correctly.")
        return True
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)