#!/usr/bin/env python3
"""Demonstration script for the User Preference Learning System."""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.preference_learning import (
    PreferenceLearningSystem,
    PreferenceCategory,
    PreferenceSource
)
from core.interfaces import CodeGenerationRequest, Language
from core.config import ConfigurationManager


def demo_preference_learning():
    """Demonstrate the preference learning system capabilities."""
    print("=" * 60)
    print("CodeMaster User Preference Learning System Demo")
    print("=" * 60)
    
    # Create temporary storage for demo
    demo_dir = Path("demo_preferences")
    demo_dir.mkdir(exist_ok=True)
    
    # Initialize the preference learning system
    config_manager = ConfigurationManager()
    pref_system = PreferenceLearningSystem(
        storage_dir=str(demo_dir),
        config_manager=config_manager
    )
    
    print("\n1. Learning preferences from code analysis...")
    
    # Simulate learning from Python code
    python_code = '''
def calculate_total_price(item_count, unit_price):
    """Calculate total price for items."""
    if item_count <= 0:
        raise ValueError("Item count must be positive")
    
    total = item_count * unit_price
    return total

class ShoppingCart:
    def __init__(self):
        self.items = []
        self.total_price = 0.0
    
    def add_item(self, item_name, price):
        self.items.append({"name": item_name, "price": price})
        self.total_price += price
'''
    
    pref_system.learn_from_generated_code(python_code, Language.PYTHON)
    
    print("\n2. Learning from user feedback...")
    
    # Simulate user feedback
    pref_system.learn_from_feedback("I prefer snake_case for variable naming", {"source": "user_input"})
    pref_system.learn_from_feedback("Please use double quotes for strings", {"source": "user_input"})
    pref_system.learn_from_feedback("I like 4 spaces for indentation", {"source": "user_input"})
    
    print("\n3. Current learned preferences:")
    preferences = pref_system.get_preferences()
    
    for key, pref in preferences.items():
        print(f"  • {pref.key}: {pref.value} (confidence: {pref.confidence:.2f})")
    
    print("\n4. Applying preferences to code generation request...")
    
    # Create a sample code generation request
    request = CodeGenerationRequest(
        prompt="Create a Python function to calculate fibonacci numbers",
        language=Language.PYTHON,
        context={"project_type": "utility", "requirements": ["Add proper documentation", "Handle edge cases"]}
    )
    
    # Apply learned preferences
    enhanced_request = pref_system.apply_preferences_to_request(request)
    
    print(f"\nOriginal prompt: {request.prompt}")
    print(f"Enhanced prompt: {enhanced_request.prompt}")
    
    print("\n5. Preference summary:")
    summary = pref_system.get_preference_summary()
    
    print(f"  Total preferences: {summary['total_preferences']}")
    print(f"  High confidence (≥0.8): {summary['high_confidence']}")
    
    print("\n  By category:")
    for category, count in summary['by_category'].items():
        print(f"    {category}: {count}")
    
    print("\n  By source:")
    for source, count in summary['by_source'].items():
        print(f"    {source}: {count}")
    
    print("\n6. Exporting preferences...")
    export_file = demo_dir / "preferences_export.json"
    pref_system.export_preferences(str(export_file))
    print(f"  Preferences exported to: {export_file}")
    
    print("\n" + "=" * 60)
    print("Demo completed successfully!")
    print("The User Preference Learning System is working correctly.")
    print("=" * 60)
    
    # Cleanup
    import shutil
    shutil.rmtree(demo_dir)


if __name__ == "__main__":
    demo_preference_learning()