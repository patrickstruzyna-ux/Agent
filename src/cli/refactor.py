#!/usr/bin/env python3
"""
Refactoring CLI Command

Provides command-line interface for the code refactoring system.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Optional

# Add the parent directory to the path to import core modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core.refactoring import (
    RefactoringEngine, RefactoringReport, RefactoringPlan,
    CodeSmell, RefactoringOperation, RefactoringResult,
    CodeSmellType, RefactoringType
)
from core.interfaces import Language
from utils.logger import setup_logger
from utils.output import OutputFormatter, OutputFormat


class RefactoringCLI:
    """Command-line interface for code refactoring."""
    
    def __init__(self):
        self.engine = RefactoringEngine()
        self.logger = setup_logger(__name__)
        self.formatter = OutputFormatter()
    
    def analyze(self, args):
        """Analyze code and generate refactoring plan."""
        try:
            project_path = os.path.abspath(args.path)
            
            if not os.path.exists(project_path):
                self.logger.error(f"Path does not exist: {project_path}")
                return 1
            
            # Detect or use specified language
            language = None
            if args.language:
                try:
                    language = Language(args.language.lower())
                except ValueError:
                    self.logger.error(f"Unsupported language: {args.language}")
                    return 1
            
            self.logger.info(f"Analyzing project: {project_path}")
            
            # Perform analysis
            report = self.engine.analyze_and_plan_refactoring(project_path, language)
            
            if not report.success:
                self.logger.error(f"Analysis failed: {report.error_message}")
                return 1
            
            # Output results
            self._output_analysis_report(report, args)
            
            # Save report if requested
            if args.output:
                self._save_report(report, args.output)
                self.logger.info(f"Report saved to: {args.output}")
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Error during analysis: {e}")
            return 1
    
    def execute(self, args):
        """Execute a refactoring plan."""
        try:
            if not os.path.exists(args.plan):
                self.logger.error(f"Plan file does not exist: {args.plan}")
                return 1
            
            # Load the refactoring plan
            with open(args.plan, 'r', encoding='utf-8') as f:
                plan_data = json.load(f)
            
            plan = self._deserialize_plan(plan_data)
            
            if not plan:
                self.logger.error("Failed to load refactoring plan")
                return 1
            
            # Confirm execution if not in auto mode
            if not args.auto:
                if not self._confirm_execution(plan):
                    self.logger.info("Refactoring cancelled by user")
                    return 0
            
            self.logger.info(f"Executing refactoring plan with {len(plan.operations)} operations")
            
            # Execute the plan
            results = self.engine.execute_refactoring_plan(plan)
            
            # Output results
            self._output_execution_results(results, args)
            
            # Check for failures
            failed_operations = [r for r in results if not r.success]
            if failed_operations:
                self.logger.warning(f"{len(failed_operations)} operations failed")
                return 1
            
            self.logger.info("Refactoring completed successfully")
            return 0
            
        except Exception as e:
            self.logger.error(f"Error during execution: {e}")
            return 1
    
    def list_smells(self, args):
        """List detected code smells."""
        try:
            project_path = os.path.abspath(args.path)
            
            if not os.path.exists(project_path):
                self.logger.error(f"Path does not exist: {project_path}")
                return 1
            
            # Detect language
            language = None
            if args.language:
                try:
                    language = Language(args.language.lower())
                except ValueError:
                    self.logger.error(f"Unsupported language: {args.language}")
                    return 1
            
            # Perform analysis
            report = self.engine.analyze_and_plan_refactoring(project_path, language)
            
            if not report.success:
                self.logger.error(f"Analysis failed: {report.error_message}")
                return 1
            
            # Filter smells if requested
            smells = report.code_smells
            if args.type:
                try:
                    smell_type = CodeSmellType(args.type.lower())
                    smells = [s for s in smells if s.smell_type == smell_type]
                except ValueError:
                    self.logger.error(f"Unknown smell type: {args.type}")
                    return 1
            
            if args.severity:
                from core.code_review import IssueSeverity
                try:
                    severity = IssueSeverity(args.severity.upper())
                    smells = [s for s in smells if s.severity == severity]
                except ValueError:
                    self.logger.error(f"Unknown severity: {args.severity}")
                    return 1
            
            # Output smells
            self._output_smells(smells, args)
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Error listing smells: {e}")
            return 1
    
    def validate_plan(self, args):
        """Validate a refactoring plan."""
        try:
            if not os.path.exists(args.plan):
                self.logger.error(f"Plan file does not exist: {args.plan}")
                return 1
            
            # Load and validate the plan
            with open(args.plan, 'r', encoding='utf-8') as f:
                plan_data = json.load(f)
            
            plan = self._deserialize_plan(plan_data)
            
            if not plan:
                self.logger.error("Invalid refactoring plan format")
                return 1
            
            # Perform validation
            validation_results = self._validate_plan(plan)
            
            # Output validation results
            self._output_validation_results(validation_results, args)
            
            if validation_results['valid']:
                self.logger.info("Refactoring plan is valid")
                return 0
            else:
                self.logger.error("Refactoring plan has validation errors")
                return 1
            
        except Exception as e:
            self.logger.error(f"Error validating plan: {e}")
            return 1
    
    def _output_analysis_report(self, report: RefactoringReport, args):
        """Output the analysis report."""
        if args.format == 'json':
            print(json.dumps(self._serialize_report(report), indent=2))
        else:
            # Text format
            print(f"\n=== Refactoring Analysis Report ===")
            print(f"Project: {report.project_path}")
            print(f"Language: {report.language.value}")
            print(f"Timestamp: {report.timestamp}")
            print(f"\nCode Smells Found: {len(report.code_smells)}")
            
            if report.code_smells:
                # Group by severity
                from core.code_review import IssueSeverity
                by_severity = {}
                for smell in report.code_smells:
                    if smell.severity not in by_severity:
                        by_severity[smell.severity] = []
                    by_severity[smell.severity].append(smell)
                
                for severity in [IssueSeverity.CRITICAL, IssueSeverity.HIGH, IssueSeverity.MEDIUM, IssueSeverity.LOW]:
                    if severity in by_severity:
                        print(f"\n{severity.value.upper()}: {len(by_severity[severity])}")
                        for smell in by_severity[severity][:5]:  # Show top 5
                            print(f"  - {smell.smell_type.value} in {os.path.basename(smell.file_path)}:{smell.line_start}")
                            print(f"    {smell.description}")
            
            print(f"\nRefactoring Plan:")
            print(f"  Operations: {len(report.refactoring_plan.operations)}")
            print(f"  Safety Score: {report.refactoring_plan.safety_score:.2f}")
            print(f"  Estimated Impact: {report.refactoring_plan.estimated_impact}")
    
    def _output_smells(self, smells: list, args):
        """Output code smells list."""
        if args.format == 'json':
            smell_data = [self._serialize_smell(smell) for smell in smells]
            print(json.dumps(smell_data, indent=2))
        else:
            print(f"\n=== Code Smells ({len(smells)} found) ===")
            
            for i, smell in enumerate(smells, 1):
                print(f"\n{i}. {smell.smell_type.value.replace('_', ' ').title()}")
                print(f"   File: {smell.file_path}")
                print(f"   Lines: {smell.line_start}-{smell.line_end}")
                print(f"   Severity: {smell.severity.value}")
                print(f"   Description: {smell.description}")
                print(f"   Confidence: {smell.confidence:.1%}")
                if smell.suggested_refactoring:
                    suggestions = [r.value.replace('_', ' ').title() for r in smell.suggested_refactoring]
                    print(f"   Suggested: {', '.join(suggestions)}")
    
    def _output_execution_results(self, results: list, args):
        """Output execution results."""
        if args.format == 'json':
            result_data = [self._serialize_result(result) for result in results]
            print(json.dumps(result_data, indent=2))
        else:
            print(f"\n=== Execution Results ===")
            
            successful = [r for r in results if r.success]
            failed = [r for r in results if not r.success]
            
            print(f"Total operations: {len(results)}")
            print(f"Successful: {len(successful)}")
            print(f"Failed: {len(failed)}")
            
            if failed:
                print(f"\nFailed Operations:")
                for result in failed:
                    print(f"  - {result.operation_id}: {result.error_message}")
            
            if successful:
                print(f"\nFiles Modified: {len(set(f for r in successful for f in r.files_modified))}")
    
    def _output_validation_results(self, validation: dict, args):
        """Output validation results."""
        if args.format == 'json':
            print(json.dumps(validation, indent=2))
        else:
            print(f"\n=== Plan Validation ===")
            print(f"Valid: {validation['valid']}")
            
            if validation['errors']:
                print(f"\nErrors:")
                for error in validation['errors']:
                    print(f"  - {error}")
            
            if validation['warnings']:
                print(f"\nWarnings:")
                for warning in validation['warnings']:
                    print(f"  - {warning}")
    
    def _confirm_execution(self, plan: RefactoringPlan) -> bool:
        """Ask user to confirm execution."""
        print(f"\n=== Refactoring Plan Summary ===")
        print(f"Project: {plan.project_path}")
        print(f"Operations: {len(plan.operations)}")
        print(f"Safety Score: {plan.safety_score:.2f}")
        print(f"Files to be modified: {len(set(op.file_path for op in plan.operations))}")
        
        response = input("\nDo you want to proceed with the refactoring? (y/N): ")
        return response.lower() in ['y', 'yes']
    
    def _validate_plan(self, plan: RefactoringPlan) -> dict:
        """Validate a refactoring plan."""
        errors = []
        warnings = []
        
        # Check if project path exists
        if not os.path.exists(plan.project_path):
            errors.append(f"Project path does not exist: {plan.project_path}")
        
        # Check if all files in operations exist
        for op in plan.operations:
            if not os.path.exists(op.file_path):
                errors.append(f"File does not exist: {op.file_path}")
        
        # Check execution order
        operation_ids = {op.operation_id for op in plan.operations}
        for op_id in plan.execution_order:
            if op_id not in operation_ids:
                errors.append(f"Execution order references unknown operation: {op_id}")
        
        # Check safety score
        if plan.safety_score < 0.5:
            warnings.append(f"Low safety score: {plan.safety_score:.2f}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    def _serialize_report(self, report: RefactoringReport) -> dict:
        """Serialize a refactoring report to dictionary."""
        return {
            'project_path': report.project_path,
            'language': report.language.value,
            'timestamp': report.timestamp,
            'success': report.success,
            'error_message': report.error_message,
            'code_smells': [self._serialize_smell(smell) for smell in report.code_smells],
            'refactoring_plan': self._serialize_plan(report.refactoring_plan),
            'execution_results': [self._serialize_result(result) for result in report.execution_results],
            'overall_improvement': report.overall_improvement
        }
    
    def _serialize_smell(self, smell: CodeSmell) -> dict:
        """Serialize a code smell to dictionary."""
        return {
            'file_path': smell.file_path,
            'line_start': smell.line_start,
            'line_end': smell.line_end,
            'smell_type': smell.smell_type.value,
            'severity': smell.severity.value,
            'description': smell.description,
            'confidence': smell.confidence,
            'suggested_refactoring': [r.value for r in smell.suggested_refactoring],
            'metrics': smell.metrics
        }
    
    def _serialize_plan(self, plan: RefactoringPlan) -> dict:
        """Serialize a refactoring plan to dictionary."""
        return {
            'project_path': plan.project_path,
            'operations': [self._serialize_operation(op) for op in plan.operations],
            'estimated_impact': plan.estimated_impact,
            'safety_score': plan.safety_score,
            'execution_order': plan.execution_order,
            'rollback_plan': plan.rollback_plan
        }
    
    def _serialize_operation(self, operation: RefactoringOperation) -> dict:
        """Serialize a refactoring operation to dictionary."""
        return {
            'operation_id': operation.operation_id,
            'refactoring_type': operation.refactoring_type.value,
            'file_path': operation.file_path,
            'line_start': operation.line_start,
            'line_end': operation.line_end,
            'description': operation.description,
            'original_code': operation.original_code,
            'refactored_code': operation.refactored_code,
            'confidence': operation.confidence,
            'impact_assessment': operation.impact_assessment,
            'dependencies': operation.dependencies or [],
            'safety_checks': operation.safety_checks or []
        }
    
    def _serialize_result(self, result: RefactoringResult) -> dict:
        """Serialize a refactoring result to dictionary."""
        return {
            'operation_id': result.operation_id,
            'success': result.success,
            'files_modified': result.files_modified,
            'backup_paths': result.backup_paths,
            'metrics_before': result.metrics_before,
            'metrics_after': result.metrics_after,
            'error_message': result.error_message,
            'warnings': result.warnings or []
        }
    
    def _deserialize_plan(self, data: dict) -> Optional[RefactoringPlan]:
        """Deserialize a refactoring plan from dictionary."""
        try:
            operations = []
            for op_data in data.get('operations', []):
                operation = RefactoringOperation(
                    operation_id=op_data['operation_id'],
                    refactoring_type=RefactoringType(op_data['refactoring_type']),
                    file_path=op_data['file_path'],
                    line_start=op_data['line_start'],
                    line_end=op_data['line_end'],
                    description=op_data['description'],
                    original_code=op_data['original_code'],
                    refactored_code=op_data['refactored_code'],
                    confidence=op_data['confidence'],
                    impact_assessment=op_data['impact_assessment'],
                    dependencies=op_data.get('dependencies'),
                    safety_checks=op_data.get('safety_checks')
                )
                operations.append(operation)
            
            return RefactoringPlan(
                project_path=data['project_path'],
                operations=operations,
                estimated_impact=data['estimated_impact'],
                safety_score=data['safety_score'],
                execution_order=data['execution_order'],
                rollback_plan=data['rollback_plan']
            )
            
        except Exception as e:
            self.logger.error(f"Error deserializing plan: {e}")
            return None


def create_parser():
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        description="Code Refactoring Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s analyze ./src --language python --output refactoring_plan.json
  %(prog)s list-smells ./src --type long_method --severity high
  %(prog)s execute refactoring_plan.json --auto
  %(prog)s validate refactoring_plan.json
"""
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze code and create refactoring plan')
    analyze_parser.add_argument('path', help='Path to project or file to analyze')
    analyze_parser.add_argument('--language', choices=['python', 'javascript', 'java', 'csharp'], 
                               help='Programming language (auto-detected if not specified)')
    analyze_parser.add_argument('--output', '-o', help='Output file for refactoring plan (JSON format)')
    analyze_parser.add_argument('--format', choices=['text', 'json'], default='text', 
                               help='Output format')
    
    # List smells command
    list_parser = subparsers.add_parser('list-smells', help='List detected code smells')
    list_parser.add_argument('path', help='Path to project or file to analyze')
    list_parser.add_argument('--language', choices=['python', 'javascript', 'java', 'csharp'], 
                            help='Programming language (auto-detected if not specified)')
    list_parser.add_argument('--type', help='Filter by smell type')
    list_parser.add_argument('--severity', choices=['critical', 'high', 'medium', 'low'], 
                            help='Filter by severity')
    list_parser.add_argument('--format', choices=['text', 'json'], default='text', 
                            help='Output format')
    
    # Execute command
    execute_parser = subparsers.add_parser('execute', help='Execute a refactoring plan')
    execute_parser.add_argument('plan', help='Path to refactoring plan file (JSON format)')
    execute_parser.add_argument('--auto', action='store_true', 
                               help='Execute without confirmation prompts')
    execute_parser.add_argument('--format', choices=['text', 'json'], default='text', 
                               help='Output format')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate a refactoring plan')
    validate_parser.add_argument('plan', help='Path to refactoring plan file (JSON format)')
    validate_parser.add_argument('--format', choices=['text', 'json'], default='text', 
                                help='Output format')
    
    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    cli = RefactoringCLI()
    
    if args.command == 'analyze':
        return cli.analyze(args)
    elif args.command == 'list-smells':
        return cli.list_smells(args)
    elif args.command == 'execute':
        return cli.execute(args)
    elif args.command == 'validate':
        return cli.validate_plan(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())