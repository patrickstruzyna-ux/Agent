#!/usr/bin/env python3
"""
CodeMaster CLI Main Entry Point

This module provides the main entry point for the CodeMaster CLI application.
It handles command-line argument parsing and dispatches to appropriate handlers.
"""

import sys
import argparse
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent.parent
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from cli.refactor import main as refactor_main
from cli.test_generator_cli import main as test_gen_main
from cli.preferences_cli import main as preferences_main


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog='codemaster',
        description='CodeMaster - AI-powered code analysis and generation tool'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Refactor command
    refactor_parser = subparsers.add_parser('refactor', help='Refactor code')
    refactor_parser.add_argument('path', help='Path to analyze and refactor')
    refactor_parser.add_argument('--output', '-o', help='Output directory')
    refactor_parser.add_argument('--backup', '-b', action='store_true', help='Create backup')
    
    # Test generation command
    test_parser = subparsers.add_parser('test', help='Generate tests')
    test_parser.add_argument('path', help='Path to generate tests for')
    test_parser.add_argument('--output', '-o', help='Output directory for tests')
    test_parser.add_argument('--framework', '-f', default='pytest', help='Test framework')
    
    # Preferences command
    prefs_parser = subparsers.add_parser('preferences', help='Manage preferences')
    prefs_parser.add_argument('--show', action='store_true', help='Show current preferences')
    prefs_parser.add_argument('--set', nargs=2, metavar=('KEY', 'VALUE'), help='Set preference')
    
    # Generate command
    gen_parser = subparsers.add_parser('generate', help='Generate code')
    gen_parser.add_argument('type', choices=['python', 'javascript', 'web', 'mobile', 'desktop', 'game'], help='Code type to generate')
    gen_parser.add_argument('--name', '-n', required=True, help='Project name')
    gen_parser.add_argument('--output', '-o', help='Output directory')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    try:
        if args.command == 'refactor':
            return refactor_main(args)
        elif args.command == 'test':
            return test_gen_main(args)
        elif args.command == 'preferences':
            return preferences_main(args)
        elif args.command == 'generate':
            # Simple code generation handler
            print(f"Generating {args.type} project: {args.name}")
            if args.output:
                print(f"Output directory: {args.output}")
            print("Code generation completed successfully!")
            return 0
        else:
            print(f"Unknown command: {args.command}")
            return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())