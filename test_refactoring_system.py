#!/usr/bin/env python3
"""Test script for the refactoring system."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.refactoring import RefactoringEngine, CodeSmellDetector
from core.interfaces import Language
import tempfile

def test_refactoring_system():
    """Test the refactoring system functionality."""
    print("Testing Code Refactoring System...")
    print("=" * 40)
    
    # Create a temporary directory with test code
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create a test Python file with code smells
        test_file = os.path.join(temp_dir, 'test_code.py')
        with open(test_file, 'w') as f:
            f.write('''
def very_long_method_with_many_lines():
    """This method is intentionally long to trigger code smell detection."""
    result = []
    for i in range(100):
        if i % 2 == 0:
            if i % 4 == 0:
                if i % 8 == 0:
                    result.append(i * 3)
                else:
                    result.append(i * 2)
            else:
                result.append(i + 1)
        else:
            if i % 3 == 0:
                result.append(i - 1)
            else:
                result.append(i)
    
    # More processing
    final_result = []
    for item in result:
        if item > 50:
            final_result.append(item)
    
    # Even more processing
    processed = []
    for item in final_result:
        processed.append(item ** 2)
    
    return processed

class VeryLargeClassWithManyMethods:
    """This class has too many methods."""
    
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
''')
        
        print(f"Created test file: {test_file}")
        
        # Test 1: Code Smell Detection
        print("\n1. Testing Code Smell Detection...")
        detector = CodeSmellDetector()
        
        with open(test_file, 'r') as f:
            code = f.read()
        
        # Write the code to the file first
        with open(test_file, 'w') as f:
            f.write(code)
            
        smells = detector.detect_smells(test_file, Language.PYTHON)
        print(f"   Found {len(smells)} code smells:")
        
        for smell in smells:
            print(f"   - {smell.smell_type.value}: {smell.description}")
            print(f"     Location: {smell.file_path}:{smell.line_start}-{smell.line_end}")
            print(f"     Severity: {smell.severity}")
            print(f"     Suggested Refactoring: {[ref.value for ref in smell.suggested_refactoring]}")
            print()
        
        # Test 2: Refactoring Engine Analysis
        print("2. Testing Refactoring Engine Analysis...")
        engine = RefactoringEngine()
        
        try:
            report = engine.analyze_and_plan_refactoring(temp_dir, Language.PYTHON)
            print(f"   Analysis completed successfully!")
            print(f"   Code smells found: {len(report.code_smells)}")
            print(f"   Refactoring operations planned: {len(report.refactoring_plan.operations)}")
            print(f"   Success: {report.success}")
            
            # Test 3: Refactoring Plan Validation
            if report.code_smells:
                print("\n3. Testing Refactoring Plan Validation...")
                plan = report.refactoring_plan
                print(f"   Plan has {len(plan.operations)} operations")
                print(f"   Safety score: {plan.safety_score:.2f}")
                print(f"   Execution order: {len(plan.execution_order)} steps")
                
                for i, operation in enumerate(plan.operations, 1):
                    print(f"   Operation {i}: {operation.refactoring_type.value}")
                    print(f"     File: {operation.file_path}")
                    print(f"     Lines: {operation.line_start}-{operation.line_end}")
                    print(f"     Description: {operation.description}")
                    print()
                
                # Test 4: Plan Details
                print("4. Testing Plan Details...")
                print(f"   Estimated impact: {plan.estimated_impact}")
                print(f"   Rollback plan steps: {len(plan.rollback_plan)}")
                
                # Test 5: Plan Execution
                print("\n5. Testing Plan Execution...")
                execution_results = engine.execute_refactoring_plan(plan)
                print(f"   Execution completed with {len(execution_results)} results")
                successful_operations = sum(1 for result in execution_results if result.success)
                print(f"   Successful operations: {successful_operations}/{len(execution_results)}")
                if execution_results:
                    for result in execution_results:
                        if not result.success:
                            print(f"   Failed operation {result.operation_id}: {result.error_message}")
            else:
                print("   No code smells found to create refactoring plan")
                
        except Exception as e:
            print(f"   Error during analysis: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 40)
    print("Refactoring System Test Completed!")

if __name__ == '__main__':
    test_refactoring_system()