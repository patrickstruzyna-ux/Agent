#!/usr/bin/env python3
"""
Code Refactoring System

Provides automated code refactoring capabilities including code smell detection,
refactoring operation planning, code transformation, and safety validation.
"""

import os
import ast
import re
import json
import copy
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple, Union
import logging
from dataclasses import dataclass, asdict
from enum import Enum
from abc import ABC, abstractmethod

from .interfaces import Language, ProjectType
from .code_review import CodeReviewAnalyzer, CodeIssue, IssueSeverity, IssueCategory
from .analyzer import ProjectAnalyzer


class RefactoringType(Enum):
    """Types of refactoring operations."""
    EXTRACT_METHOD = "extract_method"
    EXTRACT_CLASS = "extract_class"
    RENAME_VARIABLE = "rename_variable"
    RENAME_METHOD = "rename_method"
    RENAME_CLASS = "rename_class"
    INLINE_METHOD = "inline_method"
    MOVE_METHOD = "move_method"
    REMOVE_DEAD_CODE = "remove_dead_code"
    SIMPLIFY_CONDITIONAL = "simplify_conditional"
    REDUCE_COMPLEXITY = "reduce_complexity"
    ELIMINATE_DUPLICATION = "eliminate_duplication"
    IMPROVE_NAMING = "improve_naming"
    OPTIMIZE_IMPORTS = "optimize_imports"
    FORMAT_CODE = "format_code"
    ADD_TYPE_HINTS = "add_type_hints"
    SPLIT_LARGE_CLASS = "split_large_class"
    SPLIT_LARGE_METHOD = "split_large_method"


class CodeSmellType(Enum):
    """Types of code smells that can be detected."""
    LONG_METHOD = "long_method"
    LARGE_CLASS = "large_class"
    DUPLICATE_CODE = "duplicate_code"
    DEAD_CODE = "dead_code"
    COMPLEX_CONDITIONAL = "complex_conditional"
    LONG_PARAMETER_LIST = "long_parameter_list"
    FEATURE_ENVY = "feature_envy"
    DATA_CLUMPS = "data_clumps"
    PRIMITIVE_OBSESSION = "primitive_obsession"
    SWITCH_STATEMENTS = "switch_statements"
    LAZY_CLASS = "lazy_class"
    SPECULATIVE_GENERALITY = "speculative_generality"
    TEMPORARY_FIELD = "temporary_field"
    MESSAGE_CHAINS = "message_chains"
    MIDDLE_MAN = "middle_man"
    INAPPROPRIATE_INTIMACY = "inappropriate_intimacy"
    ALTERNATIVE_CLASSES = "alternative_classes"
    INCOMPLETE_LIBRARY_CLASS = "incomplete_library_class"
    DATA_CLASS = "data_class"
    REFUSED_BEQUEST = "refused_bequest"
    COMMENTS = "comments"


@dataclass
class CodeSmell:
    """Represents a detected code smell."""
    file_path: str
    line_start: int
    line_end: int
    smell_type: CodeSmellType
    severity: IssueSeverity
    description: str
    affected_code: str
    suggested_refactoring: List[RefactoringType]
    confidence: float  # 0.0 to 1.0
    metrics: Dict[str, Any] = None


@dataclass
class RefactoringOperation:
    """Represents a planned refactoring operation."""
    operation_id: str
    refactoring_type: RefactoringType
    file_path: str
    line_start: int
    line_end: int
    description: str
    original_code: str
    refactored_code: str
    confidence: float
    impact_assessment: Dict[str, Any]
    dependencies: List[str] = None  # Other operations this depends on
    safety_checks: List[str] = None


@dataclass
class RefactoringPlan:
    """Represents a complete refactoring plan."""
    project_path: str
    operations: List[RefactoringOperation]
    estimated_impact: Dict[str, Any]
    safety_score: float
    execution_order: List[str]  # Operation IDs in execution order
    rollback_plan: List[str]


@dataclass
class RefactoringResult:
    """Result of a refactoring operation."""
    operation_id: str
    success: bool
    files_modified: List[str]
    backup_paths: List[str]
    metrics_before: Dict[str, Any]
    metrics_after: Dict[str, Any]
    error_message: str = ""
    warnings: List[str] = None


@dataclass
class RefactoringReport:
    """Comprehensive refactoring report."""
    project_path: str
    language: Language
    code_smells: List[CodeSmell]
    refactoring_plan: RefactoringPlan
    execution_results: List[RefactoringResult]
    overall_improvement: Dict[str, Any]
    timestamp: str
    success: bool = True
    error_message: str = ""


class IRefactoringStrategy(ABC):
    """Interface for refactoring strategies."""
    
    @abstractmethod
    def can_handle(self, smell: CodeSmell) -> bool:
        """Check if this strategy can handle the given code smell."""
        pass
    
    @abstractmethod
    def plan_refactoring(self, smell: CodeSmell, context: Dict[str, Any]) -> List[RefactoringOperation]:
        """Plan refactoring operations for the given code smell."""
        pass
    
    @abstractmethod
    def execute_refactoring(self, operation: RefactoringOperation) -> RefactoringResult:
        """Execute a refactoring operation."""
        pass


class CodeSmellDetector:
    """Detects various code smells in source code."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Thresholds for different metrics
        self.thresholds = {
            'method_length': 20,
            'class_length': 200,
            'parameter_count': 5,
            'cyclomatic_complexity': 10,
            'nesting_depth': 4,
            'duplicate_lines': 6
        }
    
    def detect_smells(self, file_path: str, language: Language) -> List[CodeSmell]:
        """Detect code smells in a file."""
        smells = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            if language == Language.PYTHON:
                smells.extend(self._detect_python_smells(file_path, content))
            elif language == Language.JAVASCRIPT:
                smells.extend(self._detect_javascript_smells(file_path, content))
            
            # Language-agnostic smells
            smells.extend(self._detect_common_smells(file_path, content))
            
        except Exception as e:
            self.logger.error(f"Error detecting smells in {file_path}: {e}")
        
        return smells
    
    def _detect_python_smells(self, file_path: str, content: str) -> List[CodeSmell]:
        """Detect Python-specific code smells."""
        smells = []
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    smells.extend(self._check_method_smells(file_path, node, content))
                elif isinstance(node, ast.ClassDef):
                    smells.extend(self._check_class_smells(file_path, node, content))
            
            # Check for duplicate code
            smells.extend(self._detect_duplicate_code(file_path, content))
            
            # Check for dead code
            smells.extend(self._detect_dead_code(file_path, tree, content))
            
        except SyntaxError as e:
            self.logger.warning(f"Syntax error in {file_path}: {e}")
        
        return smells
    
    def _check_method_smells(self, file_path: str, node: ast.FunctionDef, content: str) -> List[CodeSmell]:
        """Check for method-related code smells."""
        smells = []
        lines = content.split('\n')
        
        # Long method
        method_length = node.end_lineno - node.lineno + 1
        if method_length > self.thresholds['method_length']:
            smells.append(CodeSmell(
                file_path=file_path,
                line_start=node.lineno,
                line_end=node.end_lineno,
                smell_type=CodeSmellType.LONG_METHOD,
                severity=IssueSeverity.MEDIUM if method_length < 40 else IssueSeverity.HIGH,
                description=f"Method '{node.name}' is too long ({method_length} lines)",
                affected_code='\n'.join(lines[node.lineno-1:node.end_lineno]),
                suggested_refactoring=[RefactoringType.EXTRACT_METHOD, RefactoringType.SPLIT_LARGE_METHOD],
                confidence=0.9,
                metrics={'length': method_length, 'threshold': self.thresholds['method_length']}
            ))
        
        # Long parameter list
        param_count = len(node.args.args)
        if param_count > self.thresholds['parameter_count']:
            smells.append(CodeSmell(
                file_path=file_path,
                line_start=node.lineno,
                line_end=node.lineno,
                smell_type=CodeSmellType.LONG_PARAMETER_LIST,
                severity=IssueSeverity.MEDIUM,
                description=f"Method '{node.name}' has too many parameters ({param_count})",
                affected_code=lines[node.lineno-1] if node.lineno <= len(lines) else "",
                suggested_refactoring=[RefactoringType.EXTRACT_CLASS],
                confidence=0.8,
                metrics={'param_count': param_count, 'threshold': self.thresholds['parameter_count']}
            ))
        
        # Complex conditional logic
        complexity = self._calculate_cyclomatic_complexity(node)
        if complexity > self.thresholds['cyclomatic_complexity']:
            smells.append(CodeSmell(
                file_path=file_path,
                line_start=node.lineno,
                line_end=node.end_lineno,
                smell_type=CodeSmellType.COMPLEX_CONDITIONAL,
                severity=IssueSeverity.HIGH if complexity > 15 else IssueSeverity.MEDIUM,
                description=f"Method '{node.name}' has high cyclomatic complexity ({complexity})",
                affected_code='\n'.join(lines[node.lineno-1:node.end_lineno]),
                suggested_refactoring=[RefactoringType.SIMPLIFY_CONDITIONAL, RefactoringType.EXTRACT_METHOD],
                confidence=0.85,
                metrics={'complexity': complexity, 'threshold': self.thresholds['cyclomatic_complexity']}
            ))
        
        return smells
    
    def _check_class_smells(self, file_path: str, node: ast.ClassDef, content: str) -> List[CodeSmell]:
        """Check for class-related code smells."""
        smells = []
        lines = content.split('\n')
        
        # Large class
        class_length = node.end_lineno - node.lineno + 1
        if class_length > self.thresholds['class_length']:
            smells.append(CodeSmell(
                file_path=file_path,
                line_start=node.lineno,
                line_end=node.end_lineno,
                smell_type=CodeSmellType.LARGE_CLASS,
                severity=IssueSeverity.HIGH if class_length > 400 else IssueSeverity.MEDIUM,
                description=f"Class '{node.name}' is too large ({class_length} lines)",
                affected_code='\n'.join(lines[node.lineno-1:node.end_lineno]),
                suggested_refactoring=[RefactoringType.EXTRACT_CLASS, RefactoringType.SPLIT_LARGE_CLASS],
                confidence=0.9,
                metrics={'length': class_length, 'threshold': self.thresholds['class_length']}
            ))
        
        # Count methods to detect lazy class
        method_count = len([n for n in node.body if isinstance(n, ast.FunctionDef)])
        if method_count < 2 and class_length < 20:
            smells.append(CodeSmell(
                file_path=file_path,
                line_start=node.lineno,
                line_end=node.end_lineno,
                smell_type=CodeSmellType.LAZY_CLASS,
                severity=IssueSeverity.LOW,
                description=f"Class '{node.name}' appears to be a lazy class with minimal functionality",
                affected_code='\n'.join(lines[node.lineno-1:node.end_lineno]),
                suggested_refactoring=[RefactoringType.INLINE_METHOD],
                confidence=0.7,
                metrics={'method_count': method_count, 'length': class_length}
            ))
        
        return smells
    
    def _detect_duplicate_code(self, file_path: str, content: str) -> List[CodeSmell]:
        """Detect duplicate code blocks."""
        smells = []
        lines = content.split('\n')
        
        # Simple duplicate detection based on identical line sequences
        for i in range(len(lines) - self.thresholds['duplicate_lines']):
            for j in range(i + self.thresholds['duplicate_lines'], len(lines) - self.thresholds['duplicate_lines']):
                if self._lines_match(lines[i:i+self.thresholds['duplicate_lines']], 
                                   lines[j:j+self.thresholds['duplicate_lines']]):
                    smells.append(CodeSmell(
                        file_path=file_path,
                        line_start=i + 1,
                        line_end=i + self.thresholds['duplicate_lines'],
                        smell_type=CodeSmellType.DUPLICATE_CODE,
                        severity=IssueSeverity.MEDIUM,
                        description=f"Duplicate code block found (lines {i+1}-{i+self.thresholds['duplicate_lines']} and {j+1}-{j+self.thresholds['duplicate_lines']})",
                        affected_code='\n'.join(lines[i:i+self.thresholds['duplicate_lines']]),
                        suggested_refactoring=[RefactoringType.EXTRACT_METHOD, RefactoringType.ELIMINATE_DUPLICATION],
                        confidence=0.8,
                        metrics={'duplicate_at': j + 1}
                    ))
                    break  # Avoid multiple reports for the same block
        
        return smells
    
    def _detect_dead_code(self, file_path: str, tree: ast.AST, content: str) -> List[CodeSmell]:
        """Detect potentially dead code."""
        smells = []
        
        # Find unreachable code after return statements
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                smells.extend(self._find_unreachable_code(file_path, node, content))
        
        return smells
    
    def _find_unreachable_code(self, file_path: str, func_node: ast.FunctionDef, content: str) -> List[CodeSmell]:
        """Find unreachable code in a function."""
        smells = []
        lines = content.split('\n')
        
        for i, stmt in enumerate(func_node.body):
            if isinstance(stmt, ast.Return):
                # Check if there are more statements after this return
                if i < len(func_node.body) - 1:
                    next_stmt = func_node.body[i + 1]
                    smells.append(CodeSmell(
                        file_path=file_path,
                        line_start=next_stmt.lineno,
                        line_end=func_node.end_lineno,
                        smell_type=CodeSmellType.DEAD_CODE,
                        severity=IssueSeverity.MEDIUM,
                        description=f"Unreachable code after return statement in '{func_node.name}'",
                        affected_code='\n'.join(lines[next_stmt.lineno-1:func_node.end_lineno]),
                        suggested_refactoring=[RefactoringType.REMOVE_DEAD_CODE],
                        confidence=0.9
                    ))
                    break
        
        return smells
    
    def _detect_javascript_smells(self, file_path: str, content: str) -> List[CodeSmell]:
        """Detect JavaScript-specific code smells."""
        smells = []
        lines = content.split('\n')
        
        # Simple pattern-based detection for JavaScript
        for i, line in enumerate(lines):
            # Long line
            if len(line) > 120:
                smells.append(CodeSmell(
                    file_path=file_path,
                    line_start=i + 1,
                    line_end=i + 1,
                    smell_type=CodeSmellType.LONG_METHOD,  # Using as general "too long" indicator
                    severity=IssueSeverity.LOW,
                    description=f"Line {i+1} is too long ({len(line)} characters)",
                    affected_code=line,
                    suggested_refactoring=[RefactoringType.FORMAT_CODE],
                    confidence=0.9
                ))
        
        return smells
    
    def _detect_common_smells(self, file_path: str, content: str) -> List[CodeSmell]:
        """Detect language-agnostic code smells."""
        smells = []
        lines = content.split('\n')
        
        # Excessive comments (might indicate unclear code)
        comment_lines = 0
        total_lines = len([line for line in lines if line.strip()])
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*'):
                comment_lines += 1
        
        if total_lines > 0 and comment_lines / total_lines > 0.3:
            smells.append(CodeSmell(
                file_path=file_path,
                line_start=1,
                line_end=len(lines),
                smell_type=CodeSmellType.COMMENTS,
                severity=IssueSeverity.LOW,
                description=f"Excessive comments ({comment_lines}/{total_lines} lines, {comment_lines/total_lines:.1%})",
                affected_code="",
                suggested_refactoring=[RefactoringType.IMPROVE_NAMING],
                confidence=0.6,
                metrics={'comment_ratio': comment_lines / total_lines}
            ))
        
        return smells
    
    def _calculate_cyclomatic_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
            elif isinstance(child, (ast.And, ast.Or)):
                complexity += 1
        
        return complexity
    
    def _lines_match(self, lines1: List[str], lines2: List[str]) -> bool:
        """Check if two sets of lines are similar enough to be considered duplicates."""
        if len(lines1) != len(lines2):
            return False
        
        # Normalize lines (remove whitespace and comments)
        normalized1 = [self._normalize_line(line) for line in lines1]
        normalized2 = [self._normalize_line(line) for line in lines2]
        
        # Check if at least 80% of lines match
        matches = sum(1 for l1, l2 in zip(normalized1, normalized2) if l1 == l2)
        return matches / len(lines1) >= 0.8
    
    def _normalize_line(self, line: str) -> str:
        """Normalize a line for comparison."""
        # Remove comments and extra whitespace
        line = re.sub(r'#.*$', '', line)  # Remove Python comments
        line = re.sub(r'//.*$', '', line)  # Remove JS comments
        return line.strip()


class RefactoringEngine:
    """Main engine for code refactoring operations."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.smell_detector = CodeSmellDetector()
        self.code_reviewer = CodeReviewAnalyzer()
        self.project_analyzer = ProjectAnalyzer()
        
        # Initialize refactoring strategies
        self.strategies: List[IRefactoringStrategy] = []
        self._init_strategies()
    
    def _init_strategies(self):
        """Initialize refactoring strategies."""
        # For now, we'll implement basic strategies inline
        # In a full implementation, these would be separate classes
        pass
    
    def analyze_and_plan_refactoring(self, project_path: str, language: Language = None) -> RefactoringReport:
        """Analyze code and create a refactoring plan."""
        try:
            self.logger.info(f"Starting refactoring analysis for: {project_path}")
            
            if not os.path.exists(project_path):
                return RefactoringReport(
                    project_path=project_path,
                    language=language or Language.PYTHON,
                    code_smells=[],
                    refactoring_plan=RefactoringPlan(
                        project_path=project_path,
                        operations=[],
                        estimated_impact={},
                        safety_score=0.0,
                        execution_order=[],
                        rollback_plan=[]
                    ),
                    execution_results=[],
                    overall_improvement={},
                    timestamp=self._get_timestamp(),
                    success=False,
                    error_message="Project path does not exist"
                )
            
            # Auto-detect language if not provided
            if not language:
                language = self._detect_primary_language(project_path)
            
            # Detect code smells
            code_smells = self._detect_all_smells(project_path, language)
            
            # Create refactoring plan
            refactoring_plan = self._create_refactoring_plan(project_path, code_smells)
            
            return RefactoringReport(
                project_path=project_path,
                language=language,
                code_smells=code_smells,
                refactoring_plan=refactoring_plan,
                execution_results=[],
                overall_improvement={},
                timestamp=self._get_timestamp(),
                success=True
            )
            
        except Exception as e:
            self.logger.error(f"Error during refactoring analysis: {e}")
            return RefactoringReport(
                project_path=project_path,
                language=language or Language.PYTHON,
                code_smells=[],
                refactoring_plan=RefactoringPlan(
                    project_path=project_path,
                    operations=[],
                    estimated_impact={},
                    safety_score=0.0,
                    execution_order=[],
                    rollback_plan=[]
                ),
                execution_results=[],
                overall_improvement={},
                timestamp=self._get_timestamp(),
                success=False,
                error_message=str(e)
            )
    
    def execute_refactoring_plan(self, plan: RefactoringPlan) -> List[RefactoringResult]:
        """Execute a refactoring plan."""
        results = []
        
        try:
            # Create backups before starting
            backup_dir = self._create_backup(plan.project_path)
            
            # Execute operations in order
            for operation_id in plan.execution_order:
                operation = next((op for op in plan.operations if op.operation_id == operation_id), None)
                if operation:
                    result = self._execute_single_operation(operation, backup_dir)
                    results.append(result)
                    
                    if not result.success:
                        self.logger.error(f"Refactoring operation {operation_id} failed: {result.error_message}")
                        # Consider whether to continue or abort
                        break
            
        except Exception as e:
            self.logger.error(f"Error executing refactoring plan: {e}")
            results.append(RefactoringResult(
                operation_id="plan_execution",
                success=False,
                files_modified=[],
                backup_paths=[],
                metrics_before={},
                metrics_after={},
                error_message=str(e)
            ))
        
        return results
    
    def _detect_all_smells(self, project_path: str, language: Language) -> List[CodeSmell]:
        """Detect all code smells in the project."""
        all_smells = []
        
        for root, _, files in os.walk(project_path):
            for file in files:
                if self._is_source_file(file, language):
                    file_path = os.path.join(root, file)
                    smells = self.smell_detector.detect_smells(file_path, language)
                    all_smells.extend(smells)
        
        return all_smells
    
    def _create_refactoring_plan(self, project_path: str, smells: List[CodeSmell]) -> RefactoringPlan:
        """Create a refactoring plan based on detected smells."""
        operations = []
        
        # Group smells by file and priority
        smells_by_severity = {
            IssueSeverity.CRITICAL: [],
            IssueSeverity.HIGH: [],
            IssueSeverity.MEDIUM: [],
            IssueSeverity.LOW: []
        }
        
        for smell in smells:
            smells_by_severity[smell.severity].append(smell)
        
        # Create operations for high-priority smells first
        operation_id = 1
        for severity in [IssueSeverity.CRITICAL, IssueSeverity.HIGH, IssueSeverity.MEDIUM]:
            for smell in smells_by_severity[severity]:
                for refactoring_type in smell.suggested_refactoring:
                    operation = self._create_operation(f"op_{operation_id}", smell, refactoring_type)
                    if operation:
                        operations.append(operation)
                        operation_id += 1
        
        # Determine execution order (simple approach: by file and line number)
        execution_order = [op.operation_id for op in sorted(operations, key=lambda x: (x.file_path, x.line_start))]
        
        # Calculate safety score
        safety_score = self._calculate_safety_score(operations)
        
        return RefactoringPlan(
            project_path=project_path,
            operations=operations,
            estimated_impact=self._estimate_impact(operations),
            safety_score=safety_score,
            execution_order=execution_order,
            rollback_plan=list(reversed(execution_order))
        )
    
    def _create_operation(self, operation_id: str, smell: CodeSmell, refactoring_type: RefactoringType) -> Optional[RefactoringOperation]:
        """Create a refactoring operation for a code smell."""
        try:
            # Read the original code
            with open(smell.file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            original_code = ''.join(lines[smell.line_start-1:smell.line_end])
            
            # Generate refactored code based on type
            refactored_code = self._generate_refactored_code(original_code, refactoring_type, smell)
            
            if refactored_code and refactored_code != original_code:
                return RefactoringOperation(
                    operation_id=operation_id,
                    refactoring_type=refactoring_type,
                    file_path=smell.file_path,
                    line_start=smell.line_start,
                    line_end=smell.line_end,
                    description=f"{refactoring_type.value}: {smell.description}",
                    original_code=original_code,
                    refactored_code=refactored_code,
                    confidence=smell.confidence,
                    impact_assessment=self._assess_impact(smell, refactoring_type),
                    safety_checks=["syntax_check", "basic_functionality_check"]
                )
        
        except Exception as e:
            self.logger.error(f"Error creating operation for smell: {e}")
        
        return None
    
    def _generate_refactored_code(self, original_code: str, refactoring_type: RefactoringType, smell: CodeSmell) -> str:
        """Generate refactored code based on the refactoring type."""
        # This is a simplified implementation
        # In a full system, each refactoring type would have sophisticated logic
        
        if refactoring_type == RefactoringType.FORMAT_CODE:
            # Simple formatting improvements
            lines = original_code.split('\n')
            formatted_lines = []
            for line in lines:
                # Remove trailing whitespace
                formatted_line = line.rstrip()
                # Ensure proper indentation (simplified)
                if formatted_line.strip():
                    formatted_lines.append(formatted_line)
            return '\n'.join(formatted_lines)
        
        elif refactoring_type == RefactoringType.REMOVE_DEAD_CODE:
            # Remove unreachable code (simplified)
            lines = original_code.split('\n')
            result_lines = []
            found_return = False
            
            for line in lines:
                if 'return' in line and not line.strip().startswith('#'):
                    result_lines.append(line)
                    found_return = True
                elif not found_return:
                    result_lines.append(line)
                # Skip lines after return (dead code)
            
            return '\n'.join(result_lines)
        
        elif refactoring_type == RefactoringType.IMPROVE_NAMING:
            # Simple variable name improvements
            improved_code = original_code
            # Replace common poor variable names
            replacements = {
                r'\bx\b': 'value',
                r'\bdata\b': 'input_data',
                r'\btemp\b': 'temporary_value',
                r'\bi\b': 'index'
            }
            
            for pattern, replacement in replacements.items():
                improved_code = re.sub(pattern, replacement, improved_code)
            
            return improved_code
        
        elif refactoring_type == RefactoringType.EXTRACT_METHOD:
            # Extract method refactoring for long methods
            return self._extract_method_refactoring(original_code, smell)
        
        elif refactoring_type == RefactoringType.SPLIT_LARGE_METHOD:
            # Split large method into smaller methods
            return self._split_large_method_refactoring(original_code, smell)
        
        elif refactoring_type == RefactoringType.SIMPLIFY_CONDITIONAL:
            # Simplify complex conditional statements
            return self._simplify_conditional_refactoring(original_code)
        
        # For other refactoring types, return original for now
        return original_code
    
    def _assess_impact(self, smell: CodeSmell, refactoring_type: RefactoringType) -> Dict[str, Any]:
        """Assess the impact of a refactoring operation."""
        return {
            'complexity_reduction': 0.1 if refactoring_type in [RefactoringType.SIMPLIFY_CONDITIONAL, RefactoringType.EXTRACT_METHOD] else 0.0,
            'maintainability_improvement': 0.2 if refactoring_type in [RefactoringType.IMPROVE_NAMING, RefactoringType.FORMAT_CODE] else 0.1,
            'readability_improvement': 0.3 if refactoring_type == RefactoringType.FORMAT_CODE else 0.1,
            'risk_level': 'low' if refactoring_type in [RefactoringType.FORMAT_CODE, RefactoringType.IMPROVE_NAMING] else 'medium'
        }
    
    def _calculate_safety_score(self, operations: List[RefactoringOperation]) -> float:
        """Calculate overall safety score for the refactoring plan."""
        if not operations:
            return 1.0
        
        total_confidence = sum(op.confidence for op in operations)
        avg_confidence = total_confidence / len(operations)
        
        # Adjust based on operation types
        safe_operations = [RefactoringType.FORMAT_CODE, RefactoringType.REMOVE_DEAD_CODE, RefactoringType.IMPROVE_NAMING]
        safe_count = sum(1 for op in operations if op.refactoring_type in safe_operations)
        safety_ratio = safe_count / len(operations)
        
        return (avg_confidence + safety_ratio) / 2
    
    def _estimate_impact(self, operations: List[RefactoringOperation]) -> Dict[str, Any]:
        """Estimate the overall impact of all operations."""
        total_complexity_reduction = sum(
            op.impact_assessment.get('complexity_reduction', 0) for op in operations
        )
        total_maintainability_improvement = sum(
            op.impact_assessment.get('maintainability_improvement', 0) for op in operations
        )
        
        return {
            'files_affected': len(set(op.file_path for op in operations)),
            'total_operations': len(operations),
            'estimated_complexity_reduction': total_complexity_reduction,
            'estimated_maintainability_improvement': total_maintainability_improvement,
            'estimated_time_minutes': len(operations) * 2  # Rough estimate
        }
    
    def _execute_single_operation(self, operation: RefactoringOperation, backup_dir: str) -> RefactoringResult:
        """Execute a single refactoring operation."""
        try:
            # Create backup of the file
            backup_path = self._backup_file(operation.file_path, backup_dir)
            
            # Get metrics before
            metrics_before = self._get_file_metrics(operation.file_path)
            
            # Apply the refactoring
            self._apply_refactoring(operation)
            
            # Get metrics after
            metrics_after = self._get_file_metrics(operation.file_path)
            
            # Run safety checks
            safety_check_results = self._run_safety_checks(operation)
            
            return RefactoringResult(
                operation_id=operation.operation_id,
                success=all(safety_check_results.values()),
                files_modified=[operation.file_path],
                backup_paths=[backup_path],
                metrics_before=metrics_before,
                metrics_after=metrics_after,
                warnings=[f"Safety check failed: {check}" for check, passed in safety_check_results.items() if not passed]
            )
            
        except Exception as e:
            self.logger.error(f"Error executing operation {operation.operation_id}: {e}")
            return RefactoringResult(
                operation_id=operation.operation_id,
                success=False,
                files_modified=[],
                backup_paths=[],
                metrics_before={},
                metrics_after={},
                error_message=str(e)
            )
    
    def _apply_refactoring(self, operation: RefactoringOperation):
        """Apply the refactoring to the file."""
        with open(operation.file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Write the refactored code to the file
        with open(operation.file_path, 'w', encoding='utf-8') as f:
            f.write(operation.refactored_code)
    
    def _run_safety_checks(self, operation: RefactoringOperation) -> Dict[str, bool]:
        """Run safety checks on the refactored code."""
        results = {}
        
        # Syntax check
        try:
            with open(operation.file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if operation.file_path.endswith('.py'):
                ast.parse(content)
            
            results['syntax_check'] = True
        except SyntaxError:
            results['syntax_check'] = False
        except Exception:
            results['syntax_check'] = False
        
        # Basic functionality check (simplified)
        results['basic_functionality_check'] = True  # Would need more sophisticated testing
        
        return results
    
    def _create_backup(self, project_path: str) -> str:
        """Create a backup of the project."""
        import shutil
        import tempfile
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = os.path.join(tempfile.gettempdir(), f"refactoring_backup_{timestamp}")
        
        shutil.copytree(project_path, backup_dir)
        self.logger.info(f"Created backup at: {backup_dir}")
        
        return backup_dir
    
    def _backup_file(self, file_path: str, backup_dir: str) -> str:
        """Create a backup of a single file."""
        import shutil
        
        relative_path = os.path.relpath(file_path)
        backup_path = os.path.join(backup_dir, relative_path)
        
        os.makedirs(os.path.dirname(backup_path), exist_ok=True)
        shutil.copy2(file_path, backup_path)
        
        return backup_path
    
    def _get_file_metrics(self, file_path: str) -> Dict[str, Any]:
        """Get basic metrics for a file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
            
            return {
                'line_count': len(lines),
                'non_empty_lines': len([line for line in lines if line.strip()]),
                'character_count': len(content),
                'file_size': os.path.getsize(file_path)
            }
        except Exception:
            return {}
    
    def _detect_primary_language(self, project_path: str) -> Language:
        """Detect the primary programming language."""
        # Use the same logic as in the analyzer
        analyzer = ProjectAnalyzer()
        return analyzer._detect_primary_language(project_path)
    
    def _is_source_file(self, filename: str, language: Language) -> bool:
        """Check if a file is a source code file for the given language."""
        ext = Path(filename).suffix.lower()
        
        language_extensions = {
            Language.PYTHON: ['.py', '.pyw'],
            Language.JAVASCRIPT: ['.js', '.jsx', '.ts', '.tsx'],
            Language.JAVA: ['.java'],
            Language.CSHARP: ['.cs']
        }
        
        return ext in language_extensions.get(language, [])
    
    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _extract_method_refactoring(self, original_code: str, smell: CodeSmell) -> str:
        """Extract method refactoring for long methods."""
        lines = original_code.split('\n')
        if len(lines) < 10:  # Not worth extracting if too short
            return original_code
        
        # Find the method definition
        method_def_line = None
        for i, line in enumerate(lines):
            if 'def ' in line and ':' in line:
                method_def_line = i
                break
        
        if method_def_line is None:
            return original_code
        
        # Extract method name and parameters
        method_line = lines[method_def_line].strip()
        method_name_match = re.search(r'def\s+(\w+)\s*\(([^)]*)\)', method_line)
        if not method_name_match:
            return original_code
        
        original_method_name = method_name_match.group(1)
        params = method_name_match.group(2)
        
        # Find logical blocks to extract (simple heuristic: consecutive non-empty lines)
        blocks = []
        current_block = []
        indent_level = None
        
        for i in range(method_def_line + 1, len(lines)):
            line = lines[i]
            if line.strip() == '':
                if current_block:
                    blocks.append(current_block)
                    current_block = []
            elif line.strip().startswith('#'):  # Skip comments
                continue
            else:
                if indent_level is None and line.strip():
                    indent_level = len(line) - len(line.lstrip())
                current_block.append((i, line))
        
        if current_block:
            blocks.append(current_block)
        
        # Extract the largest block (simplified approach)
        if not blocks:
            return original_code
        
        largest_block = max(blocks, key=len)
        if len(largest_block) < 3:  # Not worth extracting small blocks
            return original_code
        
        # Generate extracted method
        extracted_method_name = f"{original_method_name}_helper"
        extracted_lines = [line for _, line in largest_block]
        
        # Create the extracted method
        if 'self' in params or method_line.strip().startswith('def ') and '(self' in method_line:
            extracted_method = f"\n    def {extracted_method_name}(self{', ' + params if params else ''}):\n"
        else:
            extracted_method = f"\ndef {extracted_method_name}({params}):\n"
        extracted_method += f"    \"\"\"Helper function extracted from {original_method_name}.\"\"\"\n"
        for line in extracted_lines:
            extracted_method += line + "\n"
        extracted_method += "\n"
        
        # Replace the extracted block with a method call
        result_lines = lines[:]
        block_start = largest_block[0][0]
        block_end = largest_block[-1][0]
        
        # Replace the block with a method call
        # Check if this is a standalone function or a method
        if 'self' in params or method_line.strip().startswith('def ') and '(self' in method_line:
            call_line = " " * indent_level + f"self.{extracted_method_name}()"
        else:
            call_line = " " * indent_level + f"{extracted_method_name}()"
        result_lines[block_start:block_end + 1] = [call_line]
        
        # Insert the extracted method before the original method
        result_lines.insert(method_def_line, extracted_method)
        
        return '\n'.join(result_lines)
    
    def _split_large_method_refactoring(self, original_code: str, smell: CodeSmell) -> str:
        """Split large method into smaller methods."""
        lines = original_code.split('\n')
        if len(lines) < 15:  # Not worth splitting if not very long
            return original_code
        
        # Find the method definition
        method_def_line = None
        for i, line in enumerate(lines):
            if 'def ' in line and ':' in line:
                method_def_line = i
                break
        
        if method_def_line is None:
            return original_code
        
        # Extract method name and parameters
        method_line = lines[method_def_line].strip()
        method_name_match = re.search(r'def\s+(\w+)\s*\(([^)]*)\)', method_line)
        if not method_name_match:
            return original_code
        
        original_method_name = method_name_match.group(1)
        params = method_name_match.group(2)
        
        # Split the method into logical sections
        method_body = lines[method_def_line + 1:]
        sections = []
        current_section = []
        
        for line in method_body:
            if line.strip() == '' and current_section:
                sections.append(current_section)
                current_section = []
            elif line.strip():
                current_section.append(line)
        
        if current_section:
            sections.append(current_section)
        
        if len(sections) < 2:
            return original_code
        
        # Create new methods for each section
        new_methods = []
        method_calls = []
        
        for i, section in enumerate(sections):
            if len(section) < 2:  # Skip very small sections
                method_calls.extend(section)
                continue
            
            section_method_name = f"{original_method_name}_step_{i + 1}"
            
            # Create the section method
            section_method = f"\n    def {section_method_name}(self{', ' + params if params else ''}):\n"
            section_method += f"        \"\"\"Step {i + 1} of {original_method_name}.\"\"\"\n"
            for line in section:
                section_method += line + "\n"
            
            new_methods.append(section_method)
            
            # Add method call
            indent = "        "  # Assuming standard indentation
            method_calls.append(f"{indent}self.{section_method_name}()")
        
        # Reconstruct the original method
        result_lines = lines[:method_def_line + 1]  # Keep method definition
        result_lines.extend(method_calls)
        
        # Add the new methods before the original method
        for method in new_methods:
            result_lines.insert(method_def_line, method)
            method_def_line += method.count('\n') + 1
        
        return '\n'.join(result_lines)
    
    def _simplify_conditional_refactoring(self, original_code: str) -> str:
        """Simplify complex conditional statements."""
        lines = original_code.split('\n')
        result_lines = []
        
        for line in lines:
            # Simplify nested if statements
            if 'if ' in line and ' and ' in line:
                # Split complex conditions
                parts = line.split(' and ')
                if len(parts) > 2:
                    indent = len(line) - len(line.lstrip())
                    base_indent = ' ' * indent
                    
                    # Create nested if statements
                    for i, part in enumerate(parts):
                        if i == 0:
                            result_lines.append(f"{base_indent}if {part.split('if ')[1].strip()}:")
                        else:
                            result_lines.append(f"{base_indent}    if {part.strip()}:")
                    continue
            
            # Simplify complex boolean expressions
            if ' or ' in line and ' and ' in line:
                # Add parentheses for clarity
                simplified = re.sub(r'(\w+\s*[<>=!]+\s*\w+)\s+and\s+(\w+\s*[<>=!]+\s*\w+)', r'(\1) and (\2)', line)
                simplified = re.sub(r'(\w+\s*[<>=!]+\s*\w+)\s+or\s+(\w+\s*[<>=!]+\s*\w+)', r'(\1) or (\2)', simplified)
                result_lines.append(simplified)
            else:
                result_lines.append(line)
        
        return '\n'.join(result_lines)


# Example usage and testing functions
def create_refactoring_demo():
    """Create a demonstration of the refactoring system."""
    engine = RefactoringEngine()
    
    # Example: analyze current project
    project_path = "."
    report = engine.analyze_and_plan_refactoring(project_path)
    
    print(f"Refactoring Analysis Report for {project_path}")
    print(f"Language: {report.language.value}")
    print(f"Code smells found: {len(report.code_smells)}")
    print(f"Refactoring operations planned: {len(report.refactoring_plan.operations)}")
    print(f"Safety score: {report.refactoring_plan.safety_score:.2f}")
    
    if report.code_smells:
        print("\nTop 5 Code Smells:")
        for i, smell in enumerate(report.code_smells[:5]):
            print(f"{i+1}. {smell.smell_type.value} in {smell.file_path}:{smell.line_start}")
            print(f"   {smell.description}")
            print(f"   Suggested: {[r.value for r in smell.suggested_refactoring]}")
    
    return report


if __name__ == "__main__":
    # Run demo
    create_refactoring_demo()