#!/usr/bin/env python3
"""
Code Review and Analysis System

Provides comprehensive code quality analysis, security vulnerability scanning,
performance issue detection, and improvement suggestions.
"""

import os
import ast
import re
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple
import logging
from dataclasses import dataclass, asdict
from enum import Enum

from .interfaces import Language, ProjectType


class IssueSeverity(Enum):
    """Severity levels for code issues."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IssueCategory(Enum):
    """Categories of code issues."""
    CODE_QUALITY = "code_quality"
    SECURITY = "security"
    PERFORMANCE = "performance"
    MAINTAINABILITY = "maintainability"
    BEST_PRACTICES = "best_practices"
    CODE_SMELLS = "code_smells"
    DOCUMENTATION = "documentation"


@dataclass
class CodeIssue:
    """Represents a code issue found during analysis."""
    file_path: str
    line_number: int
    column: Optional[int]
    severity: IssueSeverity
    category: IssueCategory
    rule_id: str
    message: str
    description: str
    suggestion: str
    code_snippet: Optional[str] = None
    fix_suggestion: Optional[str] = None


@dataclass
class SecurityVulnerability:
    """Represents a security vulnerability."""
    file_path: str
    line_number: int
    vulnerability_type: str
    severity: IssueSeverity
    description: str
    cwe_id: Optional[str] = None
    fix_suggestion: str = ""


@dataclass
class PerformanceIssue:
    """Represents a performance issue."""
    file_path: str
    line_number: int
    issue_type: str
    severity: IssueSeverity
    description: str
    impact: str
    suggestion: str


@dataclass
class CodeMetrics:
    """Code quality metrics."""
    lines_of_code: int
    cyclomatic_complexity: float
    maintainability_index: float
    code_duplication: float
    test_coverage: float
    technical_debt_ratio: float


@dataclass
class CodeReviewReport:
    """Comprehensive code review report."""
    project_path: str
    language: Language
    metrics: CodeMetrics
    issues: List[CodeIssue]
    vulnerabilities: List[SecurityVulnerability]
    performance_issues: List[PerformanceIssue]
    suggestions: List[str]
    overall_score: float
    timestamp: str
    success: bool = True
    error_message: str = ""


class CodeReviewAnalyzer:
    """Advanced code review and analysis system."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Initialize rule sets for different languages
        self._python_rules = self._init_python_rules()
        self._javascript_rules = self._init_javascript_rules()
        self._security_rules = self._init_security_rules()
        self._performance_rules = self._init_performance_rules()
        
    def analyze_code(self, project_path: str, language: Language = None) -> CodeReviewReport:
        """Perform comprehensive code analysis."""
        try:
            self.logger.info(f"Starting code review analysis for: {project_path}")
            
            if not os.path.exists(project_path):
                return CodeReviewReport(
                    project_path=project_path,
                    language=language or Language.PYTHON,
                    metrics=CodeMetrics(0, 0, 0, 0, 0, 0),
                    issues=[],
                    vulnerabilities=[],
                    performance_issues=[],
                    suggestions=[],
                    overall_score=0.0,
                    timestamp=self._get_timestamp(),
                    success=False,
                    error_message="Project path does not exist"
                )
            
            # Auto-detect language if not provided
            if not language:
                language = self._detect_primary_language(project_path)
            
            # Calculate metrics
            metrics = self._calculate_metrics(project_path, language)
            
            # Find issues
            issues = self._analyze_code_quality(project_path, language)
            
            # Security analysis
            vulnerabilities = self._analyze_security(project_path, language)
            
            # Performance analysis
            performance_issues = self._analyze_performance(project_path, language)
            
            # Generate suggestions
            suggestions = self._generate_improvement_suggestions(
                metrics, issues, vulnerabilities, performance_issues
            )
            
            # Calculate overall score
            overall_score = self._calculate_overall_score(
                metrics, issues, vulnerabilities, performance_issues
            )
            
            return CodeReviewReport(
                project_path=project_path,
                language=language,
                metrics=metrics,
                issues=issues,
                vulnerabilities=vulnerabilities,
                performance_issues=performance_issues,
                suggestions=suggestions,
                overall_score=overall_score,
                timestamp=self._get_timestamp(),
                success=True
            )
            
        except Exception as e:
            self.logger.error(f"Error during code analysis: {e}")
            return CodeReviewReport(
                project_path=project_path,
                language=language or Language.PYTHON,
                metrics=CodeMetrics(0, 0, 0, 0, 0, 0),
                issues=[],
                vulnerabilities=[],
                performance_issues=[],
                suggestions=[],
                overall_score=0.0,
                timestamp=self._get_timestamp(),
                success=False,
                error_message=str(e)
            )
    
    def _detect_primary_language(self, project_path: str) -> Language:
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
        
        return Language.PYTHON  # Default
    
    def _calculate_metrics(self, project_path: str, language: Language) -> CodeMetrics:
        """Calculate code quality metrics."""
        lines_of_code = 0
        total_complexity = 0
        file_count = 0
        
        for root, _, files in os.walk(project_path):
            for file in files:
                if self._is_source_file(file, language):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            lines = len([line for line in content.split('\n') if line.strip()])
                            lines_of_code += lines
                            
                            # Calculate cyclomatic complexity
                            if language == Language.PYTHON:
                                complexity = self._calculate_python_complexity(content)
                            else:
                                complexity = self._estimate_complexity(content)
                            
                            total_complexity += complexity
                            file_count += 1
                    except Exception as e:
                        self.logger.warning(f"Error reading {file_path}: {e}")
        
        avg_complexity = total_complexity / max(file_count, 1)
        
        # Calculate other metrics (simplified)
        maintainability_index = max(0, 171 - 5.2 * avg_complexity - 0.23 * lines_of_code / max(file_count, 1))
        code_duplication = 0.0  # Would need more sophisticated analysis
        test_coverage = 0.0     # Would need test execution
        technical_debt_ratio = min(avg_complexity / 10.0, 1.0)
        
        return CodeMetrics(
            lines_of_code=lines_of_code,
            cyclomatic_complexity=avg_complexity,
            maintainability_index=maintainability_index,
            code_duplication=code_duplication,
            test_coverage=test_coverage,
            technical_debt_ratio=technical_debt_ratio
        )
    
    def _analyze_code_quality(self, project_path: str, language: Language) -> List[CodeIssue]:
        """Analyze code quality issues."""
        issues = []
        
        for root, _, files in os.walk(project_path):
            for file in files:
                if self._is_source_file(file, language):
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, project_path)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            lines = content.split('\n')
                            
                            if language == Language.PYTHON:
                                issues.extend(self._analyze_python_code(relative_path, content, lines))
                            elif language == Language.JAVASCRIPT:
                                issues.extend(self._analyze_javascript_code(relative_path, content, lines))
                            
                            # Common issues for all languages
                            issues.extend(self._analyze_common_issues(relative_path, content, lines))
                            
                    except Exception as e:
                        self.logger.warning(f"Error analyzing {file_path}: {e}")
        
        return issues
    
    def _analyze_security(self, project_path: str, language: Language) -> List[SecurityVulnerability]:
        """Analyze security vulnerabilities."""
        vulnerabilities = []
        
        for root, _, files in os.walk(project_path):
            for file in files:
                if self._is_source_file(file, language):
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, project_path)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            lines = content.split('\n')
                            
                            vulnerabilities.extend(self._check_security_patterns(relative_path, content, lines))
                            
                    except Exception as e:
                        self.logger.warning(f"Error analyzing security in {file_path}: {e}")
        
        return vulnerabilities
    
    def _analyze_performance(self, project_path: str, language: Language) -> List[PerformanceIssue]:
        """Analyze performance issues."""
        performance_issues = []
        
        for root, _, files in os.walk(project_path):
            for file in files:
                if self._is_source_file(file, language):
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, project_path)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            lines = content.split('\n')
                            
                            performance_issues.extend(self._check_performance_patterns(relative_path, content, lines))
                            
                    except Exception as e:
                        self.logger.warning(f"Error analyzing performance in {file_path}: {e}")
        
        return performance_issues
    
    def _extract_import_name(self, import_line: str) -> str:
        """Extract the imported module/function name from an import statement."""
        if import_line.startswith('from '):
            # from module import name
            match = re.search(r'import\s+(\w+)', import_line)
            return match.group(1) if match else ""
        elif import_line.startswith('import '):
            # import module
            match = re.search(r'import\s+(\w+)', import_line)
            return match.group(1) if match else ""
        return ""
    
    def _generate_improvement_suggestions(
        self, 
        metrics: CodeMetrics, 
        issues: List[CodeIssue], 
        vulnerabilities: List[SecurityVulnerability], 
        performance_issues: List[PerformanceIssue]
    ) -> List[str]:
        """Generate improvement suggestions based on analysis results."""
        suggestions = []
        
        # Complexity suggestions
        if metrics.cyclomatic_complexity > 10:
            suggestions.append(
                "Consider breaking down complex functions into smaller, more manageable pieces. "
                f"Average complexity is {metrics.cyclomatic_complexity:.1f}, aim for < 10."
            )
        
        # Maintainability suggestions
        if metrics.maintainability_index < 50:
            suggestions.append(
                "Code maintainability is low. Focus on reducing complexity, improving documentation, "
                "and following coding standards."
            )
        
        # Issue-based suggestions
        critical_issues = [i for i in issues if i.severity == IssueSeverity.CRITICAL]
        if critical_issues:
            suggestions.append(
                f"Fix {len(critical_issues)} critical issues immediately to ensure code functionality."
            )
        
        high_issues = [i for i in issues if i.severity == IssueSeverity.HIGH]
        if high_issues:
            suggestions.append(
                f"Address {len(high_issues)} high-priority issues to improve code quality."
            )
        
        # Security suggestions
        if vulnerabilities:
            suggestions.append(
                f"Fix {len(vulnerabilities)} security vulnerabilities to protect against potential attacks."
            )
        
        # Performance suggestions
        if performance_issues:
            suggestions.append(
                f"Optimize {len(performance_issues)} performance issues to improve application speed."
            )
        
        # Documentation suggestions
        doc_issues = [i for i in issues if i.category == IssueCategory.DOCUMENTATION]
        if doc_issues:
            suggestions.append(
                "Improve code documentation by adding docstrings and comments to enhance readability."
            )
        
        # General suggestions
        if metrics.lines_of_code > 10000:
            suggestions.append(
                "Consider modularizing the codebase as it's getting large. "
                "Break it into smaller, focused modules or packages."
            )
        
        if not suggestions:
            suggestions.append("Great job! Your code quality looks good. Keep following best practices.")
        
        return suggestions
    
    def _calculate_overall_score(
        self, 
        metrics: CodeMetrics, 
        issues: List[CodeIssue], 
        vulnerabilities: List[SecurityVulnerability], 
        performance_issues: List[PerformanceIssue]
    ) -> float:
        """Calculate an overall code quality score (0-100)."""
        base_score = 100.0
        
        # Deduct points for issues
        for issue in issues:
            if issue.severity == IssueSeverity.CRITICAL:
                base_score -= 20
            elif issue.severity == IssueSeverity.HIGH:
                base_score -= 10
            elif issue.severity == IssueSeverity.MEDIUM:
                base_score -= 5
            elif issue.severity == IssueSeverity.LOW:
                base_score -= 1
        
        # Deduct points for vulnerabilities
        for vuln in vulnerabilities:
            if vuln.severity == IssueSeverity.CRITICAL:
                base_score -= 25
            elif vuln.severity == IssueSeverity.HIGH:
                base_score -= 15
            elif vuln.severity == IssueSeverity.MEDIUM:
                base_score -= 8
            elif vuln.severity == IssueSeverity.LOW:
                base_score -= 3
        
        # Deduct points for performance issues
        for perf in performance_issues:
            if perf.severity == IssueSeverity.HIGH:
                base_score -= 8
            elif perf.severity == IssueSeverity.MEDIUM:
                base_score -= 4
            elif perf.severity == IssueSeverity.LOW:
                base_score -= 2
        
        # Factor in complexity
        if metrics.cyclomatic_complexity > 15:
            base_score -= 10
        elif metrics.cyclomatic_complexity > 10:
            base_score -= 5
        
        # Factor in maintainability
        if metrics.maintainability_index < 30:
            base_score -= 15
        elif metrics.maintainability_index < 50:
            base_score -= 8
        
        return max(0.0, min(100.0, base_score))
    
    def _get_timestamp(self) -> str:
        """Get current timestamp as string."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _init_python_rules(self) -> Dict[str, Any]:
        """Initialize Python-specific analysis rules."""
        return {
            "max_line_length": 120,
            "max_function_length": 50,
            "max_class_length": 500,
            "require_docstrings": True,
            "check_imports": True,
            "check_naming": True
        }
    
    def _init_javascript_rules(self) -> Dict[str, Any]:
        """Initialize JavaScript-specific analysis rules."""
        return {
            "max_line_length": 120,
            "prefer_const_let": True,
            "require_semicolons": True,
            "no_console_log": True,
            "check_naming": True
        }
    
    def _init_security_rules(self) -> Dict[str, Any]:
        """Initialize security analysis rules."""
        return {
            "check_hardcoded_secrets": True,
            "check_sql_injection": True,
            "check_command_injection": True,
            "check_xss": True,
            "check_path_traversal": True
        }
    
    def _init_performance_rules(self) -> Dict[str, Any]:
        """Initialize performance analysis rules."""
        return {
            "check_string_concatenation": True,
            "check_nested_loops": True,
            "check_inefficient_algorithms": True,
            "check_memory_usage": True
        }
    
    def export_report(self, report: CodeReviewReport, output_path: str, format: str = "json") -> bool:
        """Export the code review report to a file."""
        try:
            if format.lower() == "json":
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(asdict(report), f, indent=2, default=str)
            elif format.lower() == "html":
                self._export_html_report(report, output_path)
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            self.logger.info(f"Report exported to: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error exporting report: {e}")
            return False
    
    def _export_html_report(self, report: CodeReviewReport, output_path: str):
        """Export report as HTML."""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Code Review Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .metrics {{ display: flex; justify-content: space-around; margin: 20px 0; }}
        .metric {{ text-align: center; padding: 10px; background-color: #e9e9e9; border-radius: 5px; }}
        .issues {{ margin: 20px 0; }}
        .issue {{ margin: 10px 0; padding: 10px; border-left: 4px solid #ccc; }}
        .critical {{ border-left-color: #d32f2f; }}
        .high {{ border-left-color: #f57c00; }}
        .medium {{ border-left-color: #fbc02d; }}
        .low {{ border-left-color: #388e3c; }}
        .suggestions {{ background-color: #f5f5f5; padding: 15px; border-radius: 5px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Code Review Report</h1>
        <p><strong>Project:</strong> {report.project_path}</p>
        <p><strong>Language:</strong> {report.language.value}</p>
        <p><strong>Overall Score:</strong> {report.overall_score:.1f}/100</p>
        <p><strong>Generated:</strong> {report.timestamp}</p>
    </div>
    
    <div class="metrics">
        <div class="metric">
            <h3>Lines of Code</h3>
            <p>{report.metrics.lines_of_code}</p>
        </div>
        <div class="metric">
            <h3>Complexity</h3>
            <p>{report.metrics.cyclomatic_complexity:.1f}</p>
        </div>
        <div class="metric">
            <h3>Maintainability</h3>
            <p>{report.metrics.maintainability_index:.1f}</p>
        </div>
    </div>
    
    <div class="issues">
        <h2>Issues Found ({len(report.issues)})</h2>
        {''.join([f'<div class="issue {issue.severity.value}"><strong>{issue.severity.value.upper()}:</strong> {issue.message} ({issue.file_path}:{issue.line_number})</div>' for issue in report.issues])}
    </div>
    
    <div class="issues">
        <h2>Security Vulnerabilities ({len(report.vulnerabilities)})</h2>
        {''.join([f'<div class="issue {vuln.severity.value}"><strong>{vuln.vulnerability_type}:</strong> {vuln.description} ({vuln.file_path}:{vuln.line_number})</div>' for vuln in report.vulnerabilities])}
    </div>
    
    <div class="suggestions">
        <h2>Improvement Suggestions</h2>
        <ul>
            {''.join([f'<li>{suggestion}</li>' for suggestion in report.suggestions])}
        </ul>
    </div>
</body>
</html>
        """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _is_source_file(self, filename: str, language: Language) -> bool:
        """Check if file is a source code file for the given language."""
        ext = Path(filename).suffix.lower()
        
        if language == Language.PYTHON:
            return ext in ['.py', '.pyw']
        elif language == Language.JAVASCRIPT:
            return ext in ['.js', '.jsx', '.ts', '.tsx']
        elif language == Language.JAVA:
            return ext in ['.java']
        elif language == Language.CSHARP:
            return ext in ['.cs']
        
        return False
    
    def _calculate_python_complexity(self, content: str) -> int:
        """Calculate cyclomatic complexity for Python code."""
        try:
            tree = ast.parse(content)
            complexity = 1  # Base complexity
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                    complexity += 1
                elif isinstance(node, ast.ExceptHandler):
                    complexity += 1
                elif isinstance(node, (ast.And, ast.Or)):
                    complexity += 1
            
            return complexity
        except:
            return 1
    
    def _estimate_complexity(self, content: str) -> int:
        """Estimate complexity for non-Python languages."""
        complexity = 1
        
        # Count control flow statements
        patterns = [
            r'\bif\b', r'\belse\b', r'\bwhile\b', r'\bfor\b',
            r'\bswitch\b', r'\bcase\b', r'\btry\b', r'\bcatch\b',
            r'\b&&\b', r'\b\|\|\b'
        ]
        
        for pattern in patterns:
            complexity += len(re.findall(pattern, content, re.IGNORECASE))
        
        return complexity
    
    def _analyze_python_code(self, file_path: str, content: str, lines: List[str]) -> List[CodeIssue]:
        """Analyze Python-specific code issues."""
        issues = []
        
        try:
            tree = ast.parse(content)
            
            # Check for various Python issues
            for i, line in enumerate(lines, 1):
                line_stripped = line.strip()
                
                # Long lines
                if len(line) > 120:
                    issues.append(CodeIssue(
                        file_path=file_path,
                        line_number=i,
                        column=120,
                        severity=IssueSeverity.LOW,
                        category=IssueCategory.CODE_QUALITY,
                        rule_id="PY001",
                        message="Line too long",
                        description=f"Line exceeds 120 characters ({len(line)} characters)",
                        suggestion="Break long lines into multiple lines",
                        code_snippet=line[:100] + "..." if len(line) > 100 else line
                    ))
                
                # Missing docstrings for functions/classes
                if re.match(r'^(def|class)\s+\w+', line_stripped):
                    if i < len(lines) and not lines[i].strip().startswith('"""'):
                        issues.append(CodeIssue(
                            file_path=file_path,
                            line_number=i,
                            column=0,
                            severity=IssueSeverity.MEDIUM,
                            category=IssueCategory.DOCUMENTATION,
                            rule_id="PY002",
                            message="Missing docstring",
                            description="Function or class lacks documentation",
                            suggestion="Add a docstring to describe the purpose and parameters",
                            code_snippet=line_stripped
                        ))
                
                # Unused imports (simplified check)
                if line_stripped.startswith('import ') or line_stripped.startswith('from '):
                    import_name = self._extract_import_name(line_stripped)
                    if import_name and import_name not in content[content.find(line):] and import_name != line_stripped:
                        issues.append(CodeIssue(
                            file_path=file_path,
                            line_number=i,
                            column=0,
                            severity=IssueSeverity.LOW,
                            category=IssueCategory.CODE_QUALITY,
                            rule_id="PY003",
                            message="Potentially unused import",
                            description=f"Import '{import_name}' may not be used",
                            suggestion="Remove unused imports to keep code clean",
                            code_snippet=line_stripped
                        ))
        
        except SyntaxError as e:
            issues.append(CodeIssue(
                file_path=file_path,
                line_number=e.lineno or 1,
                column=e.offset,
                severity=IssueSeverity.CRITICAL,
                category=IssueCategory.CODE_QUALITY,
                rule_id="PY000",
                message="Syntax error",
                description=str(e),
                suggestion="Fix the syntax error",
                code_snippet=e.text or ""
            ))
        
        return issues
    
    def _analyze_javascript_code(self, file_path: str, content: str, lines: List[str]) -> List[CodeIssue]:
        """Analyze JavaScript-specific code issues."""
        issues = []
        
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Use of var instead of let/const
            if re.search(r'\bvar\s+\w+', line_stripped):
                issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=i,
                    column=line.find('var'),
                    severity=IssueSeverity.MEDIUM,
                    category=IssueCategory.BEST_PRACTICES,
                    rule_id="JS001",
                    message="Use let or const instead of var",
                    description="var has function scope which can lead to unexpected behavior",
                    suggestion="Replace 'var' with 'let' for variables or 'const' for constants",
                    code_snippet=line_stripped
                ))
            
            # Missing semicolons
            if (line_stripped and 
                not line_stripped.endswith((';', '{', '}', ':', ',')) and
                not line_stripped.startswith(('if', 'for', 'while', 'function', 'class', '//', '/*')) and
                not re.match(r'^\s*(import|export|return)', line_stripped)):
                issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=i,
                    column=len(line_stripped),
                    severity=IssueSeverity.LOW,
                    category=IssueCategory.CODE_QUALITY,
                    rule_id="JS002",
                    message="Missing semicolon",
                    description="Statement should end with a semicolon",
                    suggestion="Add semicolon at the end of the statement",
                    code_snippet=line_stripped
                ))
            
            # Console.log in production code
            if 'console.log' in line_stripped:
                issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=i,
                    column=line.find('console.log'),
                    severity=IssueSeverity.LOW,
                    category=IssueCategory.CODE_QUALITY,
                    rule_id="JS003",
                    message="Console.log statement found",
                    description="Debug statements should be removed from production code",
                    suggestion="Remove console.log or replace with proper logging",
                    code_snippet=line_stripped
                ))
        
        return issues
    
    def _analyze_common_issues(self, file_path: str, content: str, lines: List[str]) -> List[CodeIssue]:
        """Analyze common code issues across languages."""
        issues = []
        
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # TODO comments
            if 'TODO' in line.upper() or 'FIXME' in line.upper():
                issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=i,
                    column=0,
                    severity=IssueSeverity.LOW,
                    category=IssueCategory.MAINTAINABILITY,
                    rule_id="COM001",
                    message="TODO/FIXME comment found",
                    description="Unfinished work or known issues",
                    suggestion="Complete the TODO item or create a proper issue tracker entry",
                    code_snippet=line_stripped
                ))
            
            # Trailing whitespace
            if line.endswith(' ') or line.endswith('\t'):
                issues.append(CodeIssue(
                    file_path=file_path,
                    line_number=i,
                    column=len(line.rstrip()),
                    severity=IssueSeverity.LOW,
                    category=IssueCategory.CODE_QUALITY,
                    rule_id="COM002",
                    message="Trailing whitespace",
                    description="Line has trailing whitespace characters",
                    suggestion="Remove trailing whitespace",
                    code_snippet=repr(line)
                ))
        
        return issues
    
    def _check_security_patterns(self, file_path: str, content: str, lines: List[str]) -> List[SecurityVulnerability]:
        """Check for security vulnerability patterns."""
        vulnerabilities = []
        
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Hardcoded passwords/secrets
            if re.search(r'(password|secret|key|token)\s*=\s*["\'][^"\']{8,}["\']', line_stripped, re.IGNORECASE):
                vulnerabilities.append(SecurityVulnerability(
                    file_path=file_path,
                    line_number=i,
                    vulnerability_type="Hardcoded Secret",
                    severity=IssueSeverity.HIGH,
                    description="Potential hardcoded password or secret key",
                    cwe_id="CWE-798",
                    fix_suggestion="Use environment variables or secure configuration files"
                ))
            
            # SQL injection patterns
            if re.search(r'(execute|query)\s*\([^)]*\+[^)]*\)', line_stripped, re.IGNORECASE):
                vulnerabilities.append(SecurityVulnerability(
                    file_path=file_path,
                    line_number=i,
                    vulnerability_type="SQL Injection",
                    severity=IssueSeverity.HIGH,
                    description="Potential SQL injection vulnerability",
                    cwe_id="CWE-89",
                    fix_suggestion="Use parameterized queries or prepared statements"
                ))
            
            # Command injection patterns
            if re.search(r'(os\.system|subprocess|exec)\s*\([^)]*\+[^)]*\)', line_stripped):
                vulnerabilities.append(SecurityVulnerability(
                    file_path=file_path,
                    line_number=i,
                    vulnerability_type="Command Injection",
                    severity=IssueSeverity.HIGH,
                    description="Potential command injection vulnerability",
                    cwe_id="CWE-78",
                    fix_suggestion="Validate and sanitize input, use subprocess with shell=False"
                ))
        
        return vulnerabilities
    
    def _check_performance_patterns(self, file_path: str, content: str, lines: List[str]) -> List[PerformanceIssue]:
        """Check for performance issue patterns."""
        performance_issues = []
        
        for i, line in enumerate(lines, 1):
            line_stripped = line.strip()
            
            # Inefficient string concatenation in loops
            if re.search(r'for\s+.*:\s*\w+\s*\+=\s*["\']', line_stripped):
                performance_issues.append(PerformanceIssue(
                    file_path=file_path,
                    line_number=i,
                    issue_type="Inefficient String Concatenation",
                    severity=IssueSeverity.MEDIUM,
                    description="String concatenation in loop can be inefficient",
                    impact="O(n²) time complexity for string building",
                    suggestion="Use list.join() or string formatting methods"
                ))
            
            # Nested loops
            if re.search(r'\s+for\s+.*:\s*$', line_stripped) and i > 1:
                prev_line = lines[i-2].strip() if i > 1 else ""
                if re.search(r'for\s+.*:', prev_line):
                    performance_issues.append(PerformanceIssue(
                        file_path=file_path,
                        line_number=i,
                        issue_type="Nested Loops",
                        severity=IssueSeverity.MEDIUM,
                        description="Nested loops can impact performance",
                        impact="O(n²) or higher time complexity",
                        suggestion="Consider algorithm optimization or data structure changes"
                    ))
        
        return performance_issues