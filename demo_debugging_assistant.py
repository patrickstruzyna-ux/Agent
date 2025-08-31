#!/usr/bin/env python3
"""
Demo script for the Debugging Assistant functionality.
This script demonstrates how to use the debugging assistant to analyze errors and scan code.
"""

import os
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.core.debugging_assistant import DebuggingAssistant, BugSeverity, BugCategory
from src.core.interfaces import Language
from src.core.progress_reporter import get_progress_manager, create_operation
from src.core.structured_logging import get_logger, setup_logging, LoggingConfig

def create_sample_error_log():
    """Create a sample error log for demonstration."""
    log_content = """
2024-01-15 10:30:15 ERROR: Failed to connect to database
2024-01-15 10:30:16 WARNING: Retrying connection in 5 seconds
2024-01-15 10:30:21 ERROR: Connection timeout after 30 seconds
2024-01-15 10:30:22 CRITICAL: Database connection failed permanently
2024-01-15 10:30:23 INFO: Switching to backup database
2024-01-15 10:30:24 ERROR: Backup database also unreachable
2024-01-15 10:30:25 FATAL: System cannot continue without database
2024-01-15 10:31:00 ERROR: NullPointerException in UserService.java:45
2024-01-15 10:31:01 ERROR: IndexOutOfBoundsException in DataProcessor.py:123
2024-01-15 10:31:02 WARNING: Memory usage at 95%
2024-01-15 10:31:03 ERROR: OutOfMemoryError: Java heap space
"""
    
    with open('demo_error.log', 'w') as f:
        f.write(log_content)
    
    return 'demo_error.log'

def create_sample_buggy_code():
    """Create a sample Python file with common bugs for demonstration."""
    buggy_code = '''#!/usr/bin/env python3
"""
Sample Python code with intentional bugs for debugging demonstration.
"""

import os
import sys

def divide_numbers(a, b):
    # Bug: No check for division by zero
    return a / b

def process_list(items):
    # Bug: Potential index out of bounds
    first_item = items[0]
    last_item = items[len(items)]  # Should be len(items) - 1
    return first_item, last_item

def read_file(filename):
    # Bug: No exception handling
    with open(filename, 'r') as f:
        return f.read()

def unsafe_eval(user_input):
    # Bug: Security vulnerability - eval with user input
    return eval(user_input)

class DataProcessor:
    def __init__(self):
        self.data = None
    
    def process(self):
        # Bug: Using self.data without checking if it's None
        return self.data.upper()

def main():
    # Bug: Hardcoded values and no error handling
    result1 = divide_numbers(10, 0)  # Will cause ZeroDivisionError
    result2 = process_list([])  # Will cause IndexError
    result3 = read_file('nonexistent.txt')  # Will cause FileNotFoundError
    
    processor = DataProcessor()
    result4 = processor.process()  # Will cause AttributeError
    
    # Bug: Potential security issue
    user_code = input("Enter code to execute: ")
    result5 = unsafe_eval(user_code)
    
    print(f"Results: {result1}, {result2}, {result3}, {result4}, {result5}")

if __name__ == '__main__':
    main()
'''
    
    with open('demo_buggy_code.py', 'w') as f:
        f.write(buggy_code)
    
    return 'demo_buggy_code.py'

def demo_error_log_analysis():
    """Demonstrate error log analysis."""
    print("\n" + "="*60)
    print("DEMO: Error Log Analysis")
    print("="*60)
    
    # Create sample log file
    log_file = create_sample_error_log()
    print(f"Created sample error log: {log_file}")
    
    # Initialize debugging assistant
    debug_assistant = DebuggingAssistant()
    
    # Read and analyze log
    with open(log_file, 'r') as f:
        log_content = f.read()
    
    print("\nAnalyzing error log...")
    analysis = debug_assistant.analyze_error_log(log_content)
    
    print(f"\nAnalysis Results:")
    print(f"- Errors found: {analysis.get('error_count', 0)}")
    print(f"- Warnings found: {analysis.get('warning_count', 0)}")
    print(f"- Critical issues: {analysis.get('critical_count', 0)}")
    
    if analysis.get('critical_errors'):
        print("\nCritical Errors:")
        for error in analysis['critical_errors']:
            print(f"  - {error}")
    
    if analysis.get('suggestions'):
        print("\nSuggestions:")
        for suggestion in analysis['suggestions']:
            print(f"  - {suggestion}")
    
    # Clean up
    os.remove(log_file)

def demo_code_scanning():
    """Demonstrate code scanning for bugs."""
    print("\n" + "="*60)
    print("DEMO: Code Bug Scanning")
    print("="*60)
    
    # Create sample buggy code
    code_file = create_sample_buggy_code()
    print(f"Created sample buggy code: {code_file}")
    
    # Initialize debugging assistant
    debug_assistant = DebuggingAssistant()
    
    # Read and scan code
    with open(code_file, 'r') as f:
        code_content = f.read()
    
    print("\nScanning code for bugs...")
    bugs = debug_assistant.scan_code_for_bugs(code_content, Language.PYTHON, code_file)
    
    print(f"\nScan Results:")
    print(f"Issues found: {len(bugs)}")
    
    for i, bug in enumerate(bugs, 1):
        print(f"\n{i}. {bug.get('title', 'Unknown Issue')}")
        print(f"   Severity: {bug.get('severity', 'Unknown')}")
        print(f"   Category: {bug.get('category', 'Unknown')}")
        print(f"   Line: {bug.get('line_number', 'Unknown')}")
        print(f"   Description: {bug.get('description', 'No description')}")
        
        if bug.get('suggestions'):
            print("   Fix Suggestions:")
            for suggestion in bug['suggestions']:
                print(f"     - {suggestion}")
    
    # Clean up
    os.remove(code_file)

def demo_debug_session():
    """Demonstrate debug session management."""
    print("\n" + "="*60)
    print("DEMO: Debug Session Management")
    print("="*60)
    
    # Initialize debugging assistant
    debug_assistant = DebuggingAssistant()
    
    # Start debug session
    print("\nStarting debug session...")
    session_id = debug_assistant.start_debug_session("Demo Session")
    print(f"Debug session started: {session_id}")
    
    # Add some debug information
    debug_assistant.add_debug_info(session_id, "error", "Sample error occurred")
    debug_assistant.add_debug_info(session_id, "fix", "Applied potential fix")
    debug_assistant.add_debug_info(session_id, "test", "Tested fix - working")
    
    # Get session info
    session_info = debug_assistant.get_debug_session(session_id)
    print(f"\nSession Info:")
    print(f"- Session ID: {session_info.get('session_id')}")
    print(f"- Name: {session_info.get('name')}")
    print(f"- Start Time: {session_info.get('start_time')}")
    print(f"- Entries: {len(session_info.get('entries', []))}")
    
    # End session
    print("\nEnding debug session...")
    summary = debug_assistant.end_debug_session(session_id)
    print(f"\nSession Summary:")
    print(f"- Duration: {summary.get('duration')}")
    print(f"- Issues analyzed: {summary.get('issues_count', 0)}")
    print(f"- Fixes suggested: {summary.get('fixes_count', 0)}")

def main():
    """Run all debugging assistant demos."""
    print("Debugging Assistant Demo")
    print("This demo showcases the debugging assistant functionality.")
    
    # Setup logging
    config = LoggingConfig(
        console_output=True,
        show_progress=True,
        colored_output=True
    )
    setup_logging(config)
    
    try:
        # Run demos
        demo_error_log_analysis()
        demo_code_scanning()
        demo_debug_session()
        
        print("\n" + "="*60)
        print("All demos completed successfully!")
        print("="*60)
        
    except Exception as e:
        print(f"\nDemo failed with error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()