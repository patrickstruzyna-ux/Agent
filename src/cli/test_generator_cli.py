"""CLI interface for the Test Generation System."""

import os
import sys
import argparse
import json
from pathlib import Path
from typing import List, Optional

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.core.test_generator import TestGenerator, TestFramework, TestType, Language
from src.core.interfaces import Language as InterfaceLanguage


def main():
    """Main CLI entry point for test generation."""
    parser = argparse.ArgumentParser(
        description="Generate comprehensive test suites for your codebase",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate tests for current directory using auto-detection
  python -m src.cli.test_generator_cli .
  
  # Generate pytest tests for a Python project
  python -m src.cli.test_generator_cli /path/to/project --framework pytest
  
  # Generate only unit tests
  python -m src.cli.test_generator_cli . --test-types unit
  
  # Generate tests with custom output directory
  python -m src.cli.test_generator_cli . --output ./generated_tests
  
  # Generate tests and export report
  python -m src.cli.test_generator_cli . --report-output ./test_report.json
"""
    )
    
    parser.add_argument(
        "project_path",
        help="Path to the project directory to analyze"
    )
    
    parser.add_argument(
        "--language", "-l",
        choices=[lang.value for lang in Language],
        help="Programming language (auto-detected if not specified)"
    )
    
    parser.add_argument(
        "--framework", "-f",
        choices=[fw.value for fw in TestFramework],
        help="Test framework to use (auto-detected if not specified)"
    )
    
    parser.add_argument(
        "--test-types", "-t",
        nargs="+",
        choices=[tt.value for tt in TestType],
        default=["unit", "integration"],
        help="Types of tests to generate (default: unit integration)"
    )
    
    parser.add_argument(
        "--output", "-o",
        default="./tests",
        help="Output directory for generated test files (default: ./tests)"
    )
    
    parser.add_argument(
        "--report-output", "-r",
        help="Path to save the test generation report (JSON format)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate tests but don't write files (useful for preview)"
    )
    
    parser.add_argument(
        "--config",
        help="Path to configuration file (JSON format)"
    )
    
    args = parser.parse_args()
    
    # Load configuration if provided
    config = {}
    if args.config and os.path.exists(args.config):
        try:
            with open(args.config, 'r') as f:
                config = json.load(f)
            print(f"Loaded configuration from: {args.config}")
        except Exception as e:
            print(f"Warning: Could not load config file: {e}")
    
    # Validate project path
    if not os.path.exists(args.project_path):
        print(f"Error: Project path does not exist: {args.project_path}")
        sys.exit(1)
    
    # Convert string arguments to enums
    language = None
    if args.language:
        language = Language(args.language)
    
    framework = None
    if args.framework:
        framework = TestFramework(args.framework)
    
    test_types = [TestType(tt) for tt in args.test_types]
    
    # Initialize test generator
    generator = TestGenerator()
    
    if args.verbose:
        print(f"Analyzing project: {args.project_path}")
        print(f"Language: {language.value if language else 'auto-detect'}")
        print(f"Framework: {framework.value if framework else 'auto-detect'}")
        print(f"Test types: {[tt.value for tt in test_types]}")
        print(f"Output directory: {args.output}")
        print()
    
    try:
        # Generate tests
        print("Generating test suite...")
        report = generator.generate_tests(
            project_path=args.project_path,
            language=language,
            framework=framework,
            test_types=test_types
        )
        
        if not report.success:
            print(f"Error: Test generation failed: {report.error_message}")
            sys.exit(1)
        
        # Display results
        print(f"\n✅ Test generation completed successfully!")
        print(f"   Language: {report.language.value}")
        print(f"   Framework: {report.framework.value}")
        print(f"   Test suites: {len(report.test_suites)}")
        print(f"   Total test cases: {report.total_test_cases}")
        print(f"   Estimated coverage: {report.estimated_coverage:.1f}%")
        print(f"   Generation time: {report.generation_time:.2f}s")
        
        if args.verbose:
            print("\nGenerated test suites:")
            for i, suite in enumerate(report.test_suites, 1):
                module_name = Path(suite.module_path).stem
                print(f"  {i}. {module_name} ({len(suite.test_cases)} test cases)")
        
        # Write test files unless dry run
        if not args.dry_run:
            print(f"\nWriting test files to: {args.output}")
            success = generator.write_test_files(report, args.output)
            
            if success:
                print("✅ Test files written successfully!")
            else:
                print("❌ Error writing test files")
                sys.exit(1)
        else:
            print("\n(Dry run - no files written)")
        
        # Export report if requested
        if args.report_output:
            print(f"\nExporting report to: {args.report_output}")
            success = generator.export_report(report, args.report_output)
            
            if success:
                print("✅ Report exported successfully!")
            else:
                print("❌ Error exporting report")
        
        # Display next steps
        print("\n📋 Next steps:")
        if not args.dry_run:
            print(f"   1. Review generated tests in: {args.output}")
            print("   2. Customize test cases as needed")
            print("   3. Run tests with your test framework")
            
            if report.framework == TestFramework.PYTEST:
                print(f"      cd {args.project_path} && pytest {args.output}")
            elif report.framework == TestFramework.UNITTEST:
                print(f"      cd {args.project_path} && python -m unittest discover {args.output}")
        else:
            print("   1. Remove --dry-run flag to generate actual test files")
            print("   2. Review the generation report above")
        
    except KeyboardInterrupt:
        print("\n❌ Test generation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def create_config_template():
    """Create a configuration template file."""
    config_template = {
        "language": "python",
        "framework": "pytest",
        "test_types": ["unit", "integration"],
        "output_directory": "./tests",
        "exclude_patterns": [
            "**/test_*",
            "**/*_test.py",
            "**/tests/**"
        ],
        "include_patterns": [
            "**/*.py",
            "**/*.js",
            "**/*.java",
            "**/*.cs"
        ],
        "generation_options": {
            "generate_mocks": True,
            "generate_fixtures": True,
            "include_edge_cases": True,
            "include_integration_tests": True,
            "max_test_cases_per_function": 5
        }
    }
    
    config_path = "test_generator_config.json"
    with open(config_path, 'w') as f:
        json.dump(config_template, f, indent=2)
    
    print(f"Configuration template created: {config_path}")
    print("Edit this file to customize test generation settings.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--create-config":
        create_config_template()
    else:
        main()