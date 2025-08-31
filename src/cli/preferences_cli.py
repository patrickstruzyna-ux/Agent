#!/usr/bin/env python3
"""CLI for managing user preferences in CodeMaster."""

import os
import sys
import argparse
import json
from pathlib import Path
from typing import Optional, Dict, Any

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.core.preference_learning import PreferenceLearningSystem, PreferenceCategory
from src.core.config import ConfigurationManager


def create_preference_system(data_dir: Optional[str] = None) -> PreferenceLearningSystem:
    """Create and initialize the preference learning system."""
    if not data_dir:
        data_dir = Path.cwd() / "data" / "preferences"
    else:
        data_dir = Path(data_dir)
    
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize configuration manager
    config_manager = ConfigurationManager()
    
    return PreferenceLearningSystem(
        storage_dir=str(data_dir),
        config_manager=config_manager
    )


def cmd_show_preferences(args) -> None:
    """Show current user preferences."""
    pref_system = create_preference_system(args.data_dir)
    
    category_filter = None
    if args.category:
        try:
            category_filter = PreferenceCategory(args.category)
        except ValueError:
            print(f"Error: Invalid category '{args.category}'")
            print(f"Valid categories: {[cat.value for cat in PreferenceCategory]}")
            return
    
    preferences = pref_system.get_preferences(category_filter, args.min_confidence)
    
    if not preferences:
        print("No preferences found matching the criteria.")
        return
    
    print(f"\n{'='*60}")
    print(f"USER PREFERENCES ({len(preferences)} items)")
    print(f"{'='*60}")
    
    # Group by category
    by_category = {}
    for key, pref in preferences.items():
        cat = pref.category.value
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append((key, pref))
    
    for category, prefs in sorted(by_category.items()):
        print(f"\n[{category.upper()}]")
        print("-" * 40)
        
        for key, pref in sorted(prefs, key=lambda x: x[1].confidence, reverse=True):
            confidence_bar = "█" * int(pref.confidence * 10) + "░" * (10 - int(pref.confidence * 10))
            print(f"  {pref.key}: {pref.value}")
            print(f"    Confidence: {pref.confidence:.2f} [{confidence_bar}]")
            print(f"    Source: {pref.source.value}")
            print(f"    Usage: {pref.usage_count} times")
            if pref.last_used:
                print(f"    Last used: {pref.last_used}")
            print()


def cmd_summary(args) -> None:
    """Show preference summary statistics."""
    pref_system = create_preference_system(args.data_dir)
    summary = pref_system.get_preference_summary()
    
    print(f"\n{'='*50}")
    print("PREFERENCE SUMMARY")
    print(f"{'='*50}")
    
    print(f"Total preferences: {summary['total_preferences']}")
    print(f"High confidence (≥0.8): {summary['high_confidence']}")
    
    print("\nBy Category:")
    for category, count in sorted(summary['by_category'].items()):
        print(f"  {category}: {count}")
    
    print("\nBy Source:")
    for source, count in sorted(summary['by_source'].items()):
        print(f"  {source}: {count}")
    
    if summary['recent_preferences']:
        print("\nRecent Preferences:")
        for pref in summary['recent_preferences'][:5]:
            print(f"  {pref['category']}.{pref['key']}: {pref['value']} (confidence: {pref['confidence']:.2f})")


def cmd_learn_feedback(args) -> None:
    """Learn preferences from user feedback."""
    pref_system = create_preference_system(args.data_dir)
    
    feedback = args.feedback
    if not feedback:
        print("Enter your feedback (press Ctrl+C to cancel):")
        try:
            feedback = input("> ")
        except KeyboardInterrupt:
            print("\nCancelled.")
            return
    
    context = {}
    if args.context:
        try:
            context = json.loads(args.context)
        except json.JSONDecodeError:
            print("Error: Invalid JSON in context argument")
            return
    
    pref_system.learn_from_feedback(feedback, context)
    print("✓ Feedback processed and preferences updated.")


def cmd_export(args) -> None:
    """Export preferences to a file."""
    pref_system = create_preference_system(args.data_dir)
    
    output_path = Path(args.output)
    if output_path.exists() and not args.force:
        response = input(f"File {output_path} exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Export cancelled.")
            return
    
    success = pref_system.export_preferences(str(output_path))
    if success:
        print(f"✓ Preferences exported to {output_path}")
    else:
        print(f"✗ Failed to export preferences to {output_path}")


def cmd_import(args) -> None:
    """Import preferences from a file."""
    pref_system = create_preference_system(args.data_dir)
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File {input_path} does not exist")
        return
    
    if not args.merge:
        response = input("This will replace all existing preferences. Continue? (y/N): ")
        if response.lower() != 'y':
            print("Import cancelled.")
            return
    
    success = pref_system.import_preferences(str(input_path), args.merge)
    if success:
        action = "merged with" if args.merge else "replaced"
        print(f"✓ Preferences {action} existing preferences")
    else:
        print(f"✗ Failed to import preferences from {input_path}")


def cmd_cleanup(args) -> None:
    """Clean up old preferences."""
    pref_system = create_preference_system(args.data_dir)
    
    if not args.force:
        response = input(f"Remove preferences older than {args.days} days with low confidence? (y/N): ")
        if response.lower() != 'y':
            print("Cleanup cancelled.")
            return
    
    removed_count = pref_system.cleanup_old_preferences(args.days)
    print(f"✓ Removed {removed_count} old preferences")


def cmd_analyze_code(args) -> None:
    """Analyze code to extract preferences."""
    pref_system = create_preference_system(args.data_dir)
    
    code_path = Path(args.code_path)
    if not code_path.exists():
        print(f"Error: Path {code_path} does not exist")
        return
    
    # Determine language
    from src.core.interfaces import Language
    
    if args.language:
        try:
            language = Language(args.language)
        except ValueError:
            print(f"Error: Invalid language '{args.language}'")
            print(f"Valid languages: {[lang.value for lang in Language]}")
            return
    else:
        # Try to infer from file extension
        ext = code_path.suffix.lower()
        language_map = {
            '.py': Language.PYTHON,
            '.js': Language.JAVASCRIPT,
            '.ts': Language.TYPESCRIPT,
            '.java': Language.JAVA,
            '.cs': Language.CSHARP,
            '.cpp': Language.CPP,
            '.c': Language.C,
            '.go': Language.GO,
            '.rs': Language.RUST,
            '.php': Language.PHP,
            '.rb': Language.RUBY
        }
        
        if ext not in language_map:
            print(f"Error: Cannot determine language for {ext} files. Use --language option.")
            return
        
        language = language_map[ext]
    
    # Read and analyze code
    try:
        with open(code_path, 'r', encoding='utf-8') as f:
            code_content = f.read()
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    context = {
        'file_path': str(code_path),
        'analysis_type': 'manual'
    }
    
    preferences = pref_system.extract_preferences_from_code(code_content, language, context)
    
    print(f"\n✓ Analyzed {code_path}")
    print(f"Found {len(preferences)} preference patterns:")
    
    for pref in preferences:
        print(f"  {pref.category.value}.{pref.key}: {pref.value} (confidence: {pref.confidence:.2f})")


def main():
    """Main CLI entry point for preference management."""
    parser = argparse.ArgumentParser(
        description="Manage user coding preferences in CodeMaster",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Show all preferences
  python -m src.cli.preferences_cli show
  
  # Show only coding style preferences
  python -m src.cli.preferences_cli show --category coding_style
  
  # Learn from feedback
  python -m src.cli.preferences_cli learn "I prefer snake_case for variables"
  
  # Export preferences
  python -m src.cli.preferences_cli export my_preferences.json
  
  # Analyze code file for preferences
  python -m src.cli.preferences_cli analyze example.py
  
  # Get summary statistics
  python -m src.cli.preferences_cli summary
"""
    )
    
    parser.add_argument(
        "--data-dir",
        help="Directory for preference data storage (default: ./data/preferences)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Show command
    show_parser = subparsers.add_parser("show", help="Show current preferences")
    show_parser.add_argument(
        "--category", "-c",
        choices=[cat.value for cat in PreferenceCategory],
        help="Filter by preference category"
    )
    show_parser.add_argument(
        "--min-confidence", "-m",
        type=float,
        default=0.3,
        help="Minimum confidence threshold (default: 0.3)"
    )
    
    # Summary command
    summary_parser = subparsers.add_parser("summary", help="Show preference statistics")
    
    # Learn command
    learn_parser = subparsers.add_parser("learn", help="Learn from user feedback")
    learn_parser.add_argument("feedback", nargs="?", help="Feedback text")
    learn_parser.add_argument(
        "--context",
        help="Additional context as JSON string"
    )
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export preferences to file")
    export_parser.add_argument("output", help="Output file path")
    export_parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Overwrite existing file without confirmation"
    )
    
    # Import command
    import_parser = subparsers.add_parser("import", help="Import preferences from file")
    import_parser.add_argument("input", help="Input file path")
    import_parser.add_argument(
        "--merge",
        action="store_true",
        default=True,
        help="Merge with existing preferences (default: true)"
    )
    import_parser.add_argument(
        "--replace",
        action="store_true",
        help="Replace all existing preferences"
    )
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser("cleanup", help="Clean up old preferences")
    cleanup_parser.add_argument(
        "--days",
        type=int,
        default=90,
        help="Remove preferences older than this many days (default: 90)"
    )
    cleanup_parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Skip confirmation prompt"
    )
    
    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze code file for preferences")
    analyze_parser.add_argument("code_path", help="Path to code file to analyze")
    analyze_parser.add_argument(
        "--language", "-l",
        help="Programming language (auto-detected if not specified)"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Handle --replace flag for import
    if args.command == "import" and args.replace:
        args.merge = False
    
    # Execute command
    command_map = {
        "show": cmd_show_preferences,
        "summary": cmd_summary,
        "learn": cmd_learn_feedback,
        "export": cmd_export,
        "import": cmd_import,
        "cleanup": cmd_cleanup,
        "analyze": cmd_analyze_code
    }
    
    try:
        command_map[args.command](args)
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
    except Exception as e:
        print(f"Error: {e}")
        if args.command in ["show", "summary"]:
            print("\nTip: Make sure the preference system has been initialized by running some code generation first.")


if __name__ == "__main__":
    main()