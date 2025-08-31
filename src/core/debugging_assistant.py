#!/usr/bin/env python3
"""
Debugging Assistant Module

Provides comprehensive debugging capabilities including error log analysis,
code scanning for bugs, fix suggestions, and debugging session management.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
import re
import uuid
import json
import logging
from pathlib import Path

from .interfaces import IDebuggingAssistant, Language


class BugSeverity(Enum):
    """Enumeration for bug severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BugCategory(Enum):
    """Enumeration for bug categories."""
    SYNTAX_ERROR = "syntax_error"
    LOGIC_ERROR = "logic_error"
    RUNTIME_ERROR = "runtime_error"
    SECURITY = "security"
    PERFORMANCE = "performance"
    EXCEPTION_HANDLING = "exception_handling"
    RESOURCE_LEAK = "resource_leak"
    DEPRECATED_USAGE = "deprecated_usage"
    SECURITY_VULNERABILITY = "security_vulnerability"


class BugReport:
    """Represents a bug report with detailed information."""
    
    def __init__(self, id: str, category: BugCategory, severity: BugSeverity, 
                 title: str, description: str, file_path: str = "", 
                 line_number: int = 0, column_number: Optional[int] = None,
                 code_snippet: Optional[str] = None, suggested_fix: Optional[str] = None,
                 explanation: Optional[str] = None, test_case: Optional[str] = None):
        self.id = id
        self.category = category
        self.severity = severity
        self.title = title
        self.description = description
        self.file_path = file_path
        self.line_number = line_number
        self.column_number = column_number
        self.code_snippet = code_snippet
        self.suggested_fix = suggested_fix
        self.explanation = explanation
        self.test_case = test_case
        self.timestamp = datetime.now()


class DebugSession:
    """Represents a debugging session with tracked information."""
    
    def __init__(self, session_id: str, name: str, start_time: datetime, entries: List[Dict[str, Any]]):
        self.session_id = session_id
        self.name = name
        self.start_time = start_time
        self.entries = entries
        self.end_time: Optional[datetime] = None


class DebuggingAssistant(IDebuggingAssistant):
    """Main debugging assistant that provides comprehensive debugging capabilities."""
    
    def __init__(self):
        self.debug_sessions: Dict[str, DebugSession] = {}
        self.logger = logging.getLogger(__name__)

    def analyze_error_log(self, log_content: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze error logs to identify patterns and suggest fixes."""
        lines = log_content.strip().split('\n')
        
        error_count = 0
        warning_count = 0
        critical_count = 0
        critical_errors = []
        suggestions = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if 'ERROR' in line.upper():
                error_count += 1
                if any(keyword in line.upper() for keyword in ['CRITICAL', 'FATAL', 'SEVERE']):
                    critical_count += 1
                    critical_errors.append(line)
            elif 'WARNING' in line.upper():
                warning_count += 1
            elif any(keyword in line.upper() for keyword in ['CRITICAL', 'FATAL']):
                critical_count += 1
                critical_errors.append(line)
        
        # Generate suggestions based on common patterns
        if 'database' in log_content.lower() and 'connection' in log_content.lower():
            suggestions.append("Check database connection settings and network connectivity")
            suggestions.append("Verify database server is running and accessible")
        
        if 'memory' in log_content.lower() or 'outofmemory' in log_content.lower():
            suggestions.append("Increase heap size or optimize memory usage")
            suggestions.append("Check for memory leaks in the application")
        
        if 'nullpointer' in log_content.lower() or 'nullreference' in log_content.lower():
            suggestions.append("Add null checks before accessing objects")
            suggestions.append("Review object initialization and lifecycle")
        
        return {
            'error_count': error_count,
            'warning_count': warning_count,
            'critical_count': critical_count,
            'critical_errors': critical_errors,
            'suggestions': suggestions,
            'total_lines': len(lines)
        }
    
    def scan_code_for_bugs(self, code: str, language: Language, file_path: Optional[str] = None) -> List[BugReport]:
        """Scan code for potential bugs and issues."""
        bugs = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Check for division by zero
            if '/' in line and 'def ' not in line:
                if not any(check in line.lower() for check in ['if', 'zero', '!= 0', '> 0']):
                    bugs.append({
                        'title': 'Potential Division by Zero',
                        'severity': BugSeverity.HIGH.value,
                        'category': BugCategory.LOGIC_ERROR.value,
                        'line_number': i,
                        'description': 'Division operation without zero check',
                        'suggestions': ['Add check for zero before division', 'Use try-except for ZeroDivisionError']
                    })
            
            # Check for array/list access without bounds checking
            if '[' in line and ']' in line and 'len(' not in line and 'range(' not in line:
                if any(pattern in line for pattern in ['[0]', '[1]', '[2]', '[3]', '[4]']):
                    bugs.append({
                        'title': 'Potential Index Out of Bounds',
                        'severity': BugSeverity.MEDIUM.value,
                        'category': BugCategory.RUNTIME_ERROR.value,
                        'line_number': i,
                        'description': 'Array/list access without bounds checking',
                        'suggestions': ['Check list length before accessing', 'Use try-except for IndexError']
                    })
            
            # Check for eval usage (security risk)
            if 'eval(' in line:
                bugs.append({
                    'title': 'Security Risk: eval() Usage',
                    'severity': BugSeverity.CRITICAL.value,
                    'category': BugCategory.SECURITY.value,
                    'line_number': i,
                    'description': 'Use of eval() with potentially unsafe input',
                    'suggestions': ['Use ast.literal_eval() for safe evaluation', 'Validate input before evaluation', 'Consider alternative approaches']
                })
            
            # Check for file operations without exception handling
            if 'open(' in line and 'try:' not in code[max(0, code.find(line)-100):code.find(line)+100]:
                bugs.append({
                    'title': 'File Operation Without Exception Handling',
                    'severity': BugSeverity.MEDIUM.value,
                    'category': BugCategory.EXCEPTION_HANDLING.value,
                    'line_number': i,
                    'description': 'File operation without proper exception handling',
                    'suggestions': ['Wrap file operations in try-except blocks', 'Handle FileNotFoundError and IOError']
                })
            
            # Check for potential null/None access
            if '.upper()' in line or '.lower()' in line or '.strip()' in line:
                if 'if ' not in line and 'is not None' not in line:
                    bugs.append({
                        'title': 'Potential None Access',
                        'severity': BugSeverity.MEDIUM.value,
                        'category': BugCategory.RUNTIME_ERROR.value,
                        'line_number': i,
                        'description': 'Method call on potentially None object',
                        'suggestions': ['Check for None before method calls', 'Use conditional access or try-except']
                    })
        
        return bugs
    
    def generate_fix_suggestions(self, bug_report: BugReport, context: Optional[Dict[str, Any]] = None) -> List[str]:
        """Generate fix suggestions for a given bug report."""
        suggestions = []
        
        if bug_report.category == BugCategory.LOGIC_ERROR:
            suggestions.extend([
                "Review the logic flow and conditions",
                "Add input validation",
                "Consider edge cases"
            ])
        elif bug_report.category == BugCategory.RUNTIME_ERROR:
            suggestions.extend([
                "Add proper exception handling",
                "Validate inputs before processing",
                "Use defensive programming techniques"
            ])
        elif bug_report.category == BugCategory.SECURITY:
            suggestions.extend([
                "Sanitize all user inputs",
                "Use secure coding practices",
                "Implement proper authentication and authorization"
            ])
        elif bug_report.category == BugCategory.PERFORMANCE:
            suggestions.extend([
                "Optimize algorithms and data structures",
                "Profile the code to identify bottlenecks",
                "Consider caching strategies"
            ])
        
        return suggestions
    
    def start_debug_session(self, session_name: str) -> str:
        """Start a new debugging session."""
        session_id = str(uuid.uuid4())
        session = DebugSession(
            session_id=session_id,
            name=session_name,
            start_time=datetime.now(),
            entries=[]
        )
        self.debug_sessions[session_id] = session
        self.logger.info(f"Started debug session: {session_name} ({session_id})")
        return session_id
    
    def end_debug_session(self, session_id: str) -> Dict[str, Any]:
        """End a debugging session and return summary."""
        if session_id not in self.debug_sessions:
            raise ValueError(f"Debug session {session_id} not found")
        
        session = self.debug_sessions[session_id]
        end_time = datetime.now()
        duration = end_time - session.start_time
        
        # Count different types of entries
        issues_count = sum(1 for entry in session.entries if 'error' in entry.get('type', '').lower())
        fixes_count = sum(1 for entry in session.entries if 'fix' in entry.get('type', '').lower())
        
        summary = {
            'session_id': session_id,
            'name': session.name,
            'start_time': session.start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration': str(duration),
            'issues_count': issues_count,
            'fixes_count': fixes_count,
            'total_entries': len(session.entries)
        }
        
        # Remove session from active sessions
        del self.debug_sessions[session_id]
        
        self.logger.info(f"Ended debug session: {session.name} ({session_id})")
        return summary
    
    def add_debug_info(self, session_id: str, info_type: str, content: str) -> None:
        """Add debugging information to a session."""
        if session_id not in self.debug_sessions:
            raise ValueError(f"Debug session {session_id} not found")
        
        entry = {
            'timestamp': datetime.now().isoformat(),
            'type': info_type,
            'content': content
        }
        
        self.debug_sessions[session_id].entries.append(entry)
        self.logger.debug(f"Added debug info to session {session_id}: {info_type}")
    
    def get_debug_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get debugging session by ID."""
        if session_id not in self.debug_sessions:
            return None
        
        session = self.debug_sessions[session_id]
        return {
            'session_id': session.session_id,
            'name': session.name,
            'start_time': session.start_time.isoformat(),
            'entries': session.entries
        }