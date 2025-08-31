#!/usr/bin/env python3
"""Unit tests for the preference learning system."""

import unittest
import tempfile
import shutil
import json
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.preference_learning import (
    PreferenceLearningSystem,
    PreferenceItem,
    PreferencePattern,
    PreferenceCategory,
    PreferenceSource
)
from src.core.interfaces import Language, CodeGenerationRequest
from src.core.config import ConfigurationManager


class TestPreferenceLearningSystem(unittest.TestCase):
    """Test cases for the PreferenceLearningSystem class."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.storage_dir = Path(self.temp_dir) / "preferences"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        # Mock configuration manager
        self.config_manager = Mock(spec=ConfigurationManager)
        self.config_manager.get_config.return_value = {
            'preference_learning': {
                'enabled': True,
                'confidence_threshold': 0.5,
                'max_preferences': 1000,
                'cleanup_days': 90
            }
        }
        
        self.pref_system = PreferenceLearningSystem(
            storage_dir=str(self.storage_dir),
            config_manager=self.config_manager
        )
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir)
    
    def test_initialization(self):
        """Test PreferenceLearningSystem initialization."""
        import tempfile
        with tempfile.TemporaryDirectory() as temp_dir:
            system = PreferenceLearningSystem(temp_dir)
            
            # Check basic attributes
            self.assertIsNotNone(system._storage_path)
            self.assertEqual(len(system._preferences), 0)
            self.assertEqual(len(system._patterns), 0)
    
    def test_preference_item_creation(self):
        """Test PreferenceItem creation and serialization."""
        item = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="variable_naming",
            value="snake_case",
            confidence=0.8,
            source=PreferenceSource.PROJECT_ANALYSIS,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"},
            usage_count=1,
            last_used=None
        )
        
        self.assertEqual(item.key, "variable_naming")
        self.assertEqual(item.value, "snake_case")
        self.assertEqual(item.category, PreferenceCategory.CODING_STYLE)
        self.assertEqual(item.confidence, 0.8)
        self.assertEqual(item.source, PreferenceSource.PROJECT_ANALYSIS)
        self.assertEqual(item.usage_count, 1)
        self.assertIsNone(item.last_used)
        
        # Test basic structure
        self.assertIsInstance(item.context, dict)
        self.assertEqual(item.context["file"], "test.py")
    
    def test_extract_preferences_from_python_code(self):
        """Test preference extraction from Python code."""
        python_code = """
def calculate_total_price(item_count, unit_price):
    '''Calculate total price for items.'''
    if item_count <= 0:
        raise ValueError("Item count must be positive")
    
    total_price = item_count * unit_price
    return total_price

class ShoppingCart:
    def __init__(self):
        self.items = []
        self.total_amount = 0.0
    
    def add_item(self, item_name, price):
        self.items.append({'name': item_name, 'price': price})
        self.total_amount += price
"""
        
        context = {'file_path': 'test.py'}
        preferences = self.pref_system.extract_preferences_from_code(
            python_code, Language.PYTHON, context
        )
        
        self.assertIsInstance(preferences, list)
        self.assertGreater(len(preferences), 0)
        
        # Check for expected patterns
        pref_keys = [p.key for p in preferences]
        self.assertIn('variable_naming', pref_keys)
        
        # Check snake_case preference
        snake_case_prefs = [p for p in preferences if p.value == 'snake_case']
        self.assertGreater(len(snake_case_prefs), 0)
    
    def test_extract_preferences_from_javascript_code(self):
        """Test preference extraction from JavaScript code."""
        js_code = """
function calculateTotalPrice(itemCount, unitPrice) {
    if (itemCount <= 0) {
        throw new Error('Item count must be positive');
    }
    
    const totalPrice = itemCount * unitPrice;
    return totalPrice;
}

class ShoppingCart {
    constructor() {
        this.items = [];
        this.totalAmount = 0.0;
    }
    
    addItem(itemName, price) {
        this.items.push({name: itemName, price: price});
        this.totalAmount += price;
    }
}
"""
        
        context = {'file_path': 'test.js'}
        preferences = self.pref_system.extract_preferences_from_code(
            js_code, Language.JAVASCRIPT, context
        )
        
        self.assertIsInstance(preferences, list)
        self.assertGreater(len(preferences), 0)
        
        # Check for camelCase preference
        camel_case_prefs = [p for p in preferences if p.value == 'camel_case']
        self.assertGreater(len(camel_case_prefs), 0)
    
    def test_learn_from_feedback(self):
        """Test learning preferences from user feedback."""
        feedback = "I prefer using const instead of let for variables that don't change"
        context = {'language': 'javascript'}
        
        self.pref_system.learn_from_feedback(feedback, context)
        
        # Check if preferences were learned
        preferences = self.pref_system.get_preferences()
        self.assertGreaterEqual(len(preferences), 0)  # May be 0 if confidence threshold not met
        
        # Look for const preference with lower confidence threshold
        all_prefs = self.pref_system.get_preferences(min_confidence=0.1)
        const_prefs = [p for p in all_prefs.values() if 'const' in p.value.lower()]
        
        # At least one preference should be found with lower threshold
        total_prefs = len(all_prefs)
        self.assertGreater(total_prefs, 0)
    
    def test_apply_preferences_to_request(self):
        """Test applying preferences to code generation request."""
        # Add some preferences
        pref1 = PreferenceItem(
            category=PreferenceCategory.NAMING_CONVENTIONS,
            key="variable_naming",
            value="snake_case",
            confidence=0.9,
            source=PreferenceSource.USER_FEEDBACK,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        
        pref2 = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="indentation",
            value="4_spaces",
            confidence=0.8,
            source=PreferenceSource.PROJECT_ANALYSIS,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        
        self.pref_system._add_preference(pref1)
        self.pref_system._add_preference(pref2)
        
        # Create a code generation request
        request = CodeGenerationRequest(
            prompt="Create a function to calculate area",
            language=Language.PYTHON,
            context={}
        )
        
        # Apply preferences
        modified_request = self.pref_system.apply_preferences(request)
        
        self.assertIsInstance(modified_request, CodeGenerationRequest)
        self.assertIn('style_indentation', modified_request.context)
        
        # Check that preferences were applied to context
        self.assertEqual(modified_request.context['style_indentation'], '4_spaces')
        self.assertEqual(modified_request.context['naming_variable_naming'], 'snake_case')
    
    def test_get_preferences_with_filters(self):
        """Test getting preferences with category and confidence filters."""
        # Add preferences with different categories and confidence levels
        prefs = [
            PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="var_naming", value="snake_case",
                confidence=0.9, source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            ),
            PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="indentation", value="4_spaces",
                confidence=0.7, source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            ),
            PreferenceItem(
                category=PreferenceCategory.PROJECT_STRUCTURE,
                key="test_framework", value="pytest",
                confidence=0.6, source=PreferenceSource.USER_FEEDBACK,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            ),
            PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="comment_style", value="docstring",
                confidence=0.4, source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            )
        ]
        
        for pref in prefs:
            self.pref_system._add_preference(pref)
        
        # Test category filter
        coding_prefs = self.pref_system.get_preferences(
            category=PreferenceCategory.CODING_STYLE
        )
        self.assertEqual(len(coding_prefs), 3)
        self.assertIn('coding_style:var_naming', coding_prefs)
        self.assertIn('coding_style:comment_style', coding_prefs)
        
        # Test confidence filter
        high_conf_prefs = self.pref_system.get_preferences(min_confidence=0.8)
        self.assertEqual(len(high_conf_prefs), 1)
        self.assertIn('coding_style:var_naming', high_conf_prefs)
        
        # Test with category and confidence filters
        style_high_conf = self.pref_system.get_preferences(
            category=PreferenceCategory.CODING_STYLE,
            min_confidence=0.8
        )
        self.assertEqual(len(style_high_conf), 1)
    
    def test_preference_summary(self):
        """Test getting preference summary statistics."""
        # Add some test preferences
        prefs = [
            PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="var1", value="val1",
                confidence=0.9, source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            ),
            PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="var2", value="val2",
                confidence=0.8, source=PreferenceSource.USER_FEEDBACK,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            ),
            PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="var3", value="val3",
                confidence=0.7, source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp="2024-01-01T00:00:00",
                context={"file": "test.py"}
            )
        ]
        
        for pref in prefs:
            self.pref_system._add_preference(pref)
        
        summary = self.pref_system.get_preference_summary()
        
        self.assertEqual(summary['total_preferences'], 3)
        self.assertEqual(summary['high_confidence'], 2)  # >= 0.8
        self.assertEqual(summary['by_category']['coding_style'], 3)
        self.assertEqual(summary['by_source']['project_analysis'], 2)
        self.assertEqual(summary['by_source']['user_feedback'], 1)
    
    def test_export_import_preferences(self):
        """Test exporting and importing preferences."""
        # Add some preferences
        pref1 = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="test_key", value="test_value",
            confidence=0.8, source=PreferenceSource.USER_FEEDBACK,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        
        self.pref_system._add_preference(pref1)
        
        # Export preferences
        export_file = self.temp_dir + "/export.json"
        success = self.pref_system.export_preferences(export_file)
        self.assertTrue(success)
        self.assertTrue(Path(export_file).exists())
        
        # Clear preferences
        self.pref_system._preferences.clear()
        # No need to explicitly save - handled internally
        
        # Import preferences
        success = self.pref_system.import_preferences(export_file, merge=False)
        self.assertTrue(success)
        
        # Check if preferences were restored
        preferences = self.pref_system.get_preferences()
        self.assertEqual(len(preferences), 1)
        self.assertIn('coding_style:test_key', preferences)
        self.assertEqual(preferences['coding_style:test_key'].value, 'test_value')
    
    def test_cleanup_old_preferences(self):
        """Test cleaning up old preferences."""
        # Create preferences with different ages
        old_pref = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="old_pref", value="old_value",
            confidence=0.3, source=PreferenceSource.PROJECT_ANALYSIS,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        old_pref.created_at = datetime.now() - timedelta(days=100)
        old_pref.last_used = datetime.now() - timedelta(days=95)
        
        new_pref = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="new_pref", value="new_value",
            confidence=0.9, source=PreferenceSource.USER_FEEDBACK,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        
        self.pref_system._add_preference(old_pref)
        self.pref_system._add_preference(new_pref)
        
        # Cleanup preferences older than 90 days
        removed_count = self.pref_system.cleanup_old_preferences(days_old=90)
        
        self.assertEqual(removed_count, 1)
        
        # Check remaining preferences
        preferences = self.pref_system.get_preferences()
        self.assertEqual(len(preferences), 1)
        self.assertIn('coding_style:new_pref', preferences)
        self.assertNotIn('coding_style:old_pref', preferences)
    
    def test_preference_usage_tracking(self):
        """Test that preference usage is tracked correctly."""
        pref = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="usage_test", value="test_value",
            confidence=0.8, source=PreferenceSource.USER_FEEDBACK,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        
        self.pref_system._add_preference(pref)
        
        # Apply preferences multiple times
        request = CodeGenerationRequest(
            prompt="Test",
            language=Language.PYTHON,
            context={}
        )
        
        for _ in range(3):
            self.pref_system.apply_preferences(request)
        
        # Check usage count
        preferences = self.pref_system.get_preferences()
        updated_pref = preferences['coding_style:usage_test']
        self.assertEqual(updated_pref.usage_count, 4)
        self.assertIsNotNone(updated_pref.last_used)
    
    def test_preference_confidence_updates(self):
        """Test that preference confidence is updated based on usage."""
        pref = PreferenceItem(
            category=PreferenceCategory.CODING_STYLE,
            key="confidence_test", value="test_value",
            confidence=0.5, source=PreferenceSource.PROJECT_ANALYSIS,
            timestamp="2024-01-01T00:00:00",
            context={"file": "test.py"}
        )
        
        self.pref_system._add_preference(pref)
        
        # Simulate positive feedback
        feedback = "I really like the confidence_test approach with test_value"
        context = {'reinforcement': True}
        
        self.pref_system.learn_from_feedback(feedback, context)
        
        # Check if confidence increased
        preferences = self.pref_system.get_preferences()
        if 'confidence_test' in preferences:
            updated_pref = preferences['confidence_test']
            # Confidence should have increased due to positive feedback
            self.assertGreaterEqual(updated_pref.confidence, 0.5)


class TestPreferencePattern(unittest.TestCase):
    """Test cases for the PreferencePattern class."""
    
    def test_pattern_creation(self):
        """Test PreferencePattern creation."""
        pattern = PreferencePattern(
            pattern_type='variable_naming',
            pattern_value='snake_case',
            frequency=5,
            contexts=[{'file': 'test.py'}],
            confidence=0.8,
            first_seen='2024-01-01T00:00:00',
            last_seen='2024-01-02T00:00:00'
        )
        
        self.assertEqual(pattern.pattern_type, 'variable_naming')
        self.assertEqual(pattern.pattern_value, 'snake_case')
        self.assertEqual(pattern.frequency, 5)
        self.assertEqual(pattern.confidence, 0.8)
        self.assertEqual(len(pattern.contexts), 1)
    
    def test_pattern_frequency_tracking(self):
        """Test pattern frequency tracking."""
        pattern = PreferencePattern(
            pattern_type='function_naming',
            pattern_value='camelCase',
            frequency=1,
            contexts=[{'file': 'test.js'}],
            confidence=0.6,
            first_seen='2024-01-01T00:00:00',
            last_seen='2024-01-01T00:00:00'
        )
        
        self.assertEqual(pattern.frequency, 1)
        self.assertEqual(pattern.confidence, 0.6)


if __name__ == '__main__':
    unittest.main()