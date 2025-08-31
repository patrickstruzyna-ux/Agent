#!/usr/bin/env python3
"""Integration tests for the preference learning system with CodeMasterAgent."""

import unittest
import tempfile
import shutil
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.agent import CodeMasterAgent
from src.core.interfaces import (
    CodeGenerationRequest, 
    CodeGenerationResult, 
    Language,
    ProjectType
)
from src.core.preference_learning import (
    PreferenceLearningSystem,
    PreferenceCategory,
    PreferenceSource
)


class TestPreferenceIntegration(unittest.TestCase):
    """Integration tests for preference learning with CodeMasterAgent."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.project_path = Path(self.temp_dir) / "test_project"
        self.project_path.mkdir(parents=True, exist_ok=True)
        
        # Create a minimal project structure
        (self.project_path / "src").mkdir(exist_ok=True)
        (self.project_path / "tests").mkdir(exist_ok=True)
        
        # Mock external dependencies
        self.mock_components()
        
        # Initialize agent with project path
        from src.setup import setup_agent
        self.agent = setup_agent(project_path=str(self.project_path))
    
    def tearDown(self):
        """Clean up test environment."""
        if hasattr(self.agent, 'shutdown'):
            self.agent.shutdown()
        shutil.rmtree(self.temp_dir)
    
    def mock_components(self):
        """Mock external components that aren't needed for preference testing."""
        from src.core.container import ServiceLocator
        from src.core.interfaces import (
            ICodeGenerator, IProjectAnalyzer, IFileSystemManager, 
            ICodeExecutor, IToolIntegrator
        )
        
        # Mock the code generator
        self.mock_code_generator = Mock()
        self.mock_code_generator.generate_code.return_value = CodeGenerationResult(
            code="def calculate_total_price(item_count, unit_price):\n    return item_count * unit_price\n",
            files={
                "test_file.py": "def calculate_total_price(item_count, unit_price):\n    return item_count * unit_price\n"
            },
            success=True,
            metadata={"language": "python"}
        )
        ServiceLocator.register_instance(ICodeGenerator, self.mock_code_generator)
        
        # Mock project analyzer
        self.mock_analyzer = Mock()
        self.mock_analyzer.analyze_project.return_value = Mock(
            project_type=ProjectType.PYTHON_APP,
            languages=[Language.PYTHON],
            dependencies=[],
            structure={}
        )
        ServiceLocator.register_instance(IProjectAnalyzer, self.mock_analyzer)
        
        # Mock file system manager
        self.mock_fs_manager = Mock()
        self.mock_fs_manager.read_file.return_value = "# Sample code"
        self.mock_fs_manager.write_file.return_value = True
        self.mock_fs_manager.file_exists.return_value = True
        ServiceLocator.register_instance(IFileSystemManager, self.mock_fs_manager)
        
        # Mock code executor
        self.mock_executor = Mock()
        self.mock_executor.execute_code.return_value = Mock(
            success=True,
            output="Test passed",
            error=None
        )
        ServiceLocator.register_instance(ICodeExecutor, self.mock_executor)
        
        # Mock tool integrator
        self.mock_tool_integrator = Mock()
        ServiceLocator.register_instance(IToolIntegrator, self.mock_tool_integrator)
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_preference_system_initialization(self, mock_tool, mock_executor, 
                                            mock_fs, mock_analyzer, mock_generator):
        """Test that preference system is properly initialized with agent."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Check that preference system is initialized
        self.assertIsNotNone(agent.preference_system)
        self.assertIsInstance(agent.preference_system, PreferenceLearningSystem)
        
        # Check that preference system has correct storage directory
        expected_dir = Path(self.project_path) / "preferences"
        self.assertEqual(agent.preference_system._storage_path, expected_dir)
        
        agent.shutdown()
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_preferences_applied_to_code_generation(self, mock_tool, mock_executor,
                                                  mock_fs, mock_analyzer, mock_generator):
        """Test that preferences are applied to code generation requests."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Add some preferences manually
        agent.preference_system.learn_from_feedback(
            "I prefer snake_case for variable names",
            {'language': 'python'}
        )
        
        # Create a code generation request
        request = CodeGenerationRequest(
            prompt="Create a function to calculate total",
            language=Language.PYTHON,
            context={}
        )
        
        # Generate code
        result = agent.generate_code(request)
        
        # Verify that the code generator was called
        self.mock_code_generator.generate_code.assert_called_once()
        
        # Get the actual request passed to the generator
        actual_request = self.mock_code_generator.generate_code.call_args[0][0]
        
        # Check that preferences were applied to the request
        # The preference system adds keys with prefixes like 'style_', 'naming_', etc.
        preference_keys = [key for key in actual_request.context.keys() if 
                          key.startswith(('style_', 'naming_', 'structure_'))]
        self.assertGreater(len(preference_keys), 0, "No preference keys found in context")
        
        # Verify result
        self.assertTrue(result.success)
        
        agent.shutdown()
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_preferences_learned_from_generated_code(self, mock_tool, mock_executor,
                                                   mock_fs, mock_analyzer, mock_generator):
        """Test that preferences are learned from generated code."""
        # Setup mocks with Python code that has clear patterns
        python_code = '''
def calculate_total_price(item_count, unit_price):
    """Calculate the total price for items."""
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
'''
        
        self.mock_code_generator.generate_code.return_value = CodeGenerationResult(
            code=python_code,
            files={"shopping.py": python_code},
            success=True,
            metadata={"language": "python"}
        )
        
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Get initial preference count
        initial_prefs = agent.preference_system.get_preferences()
        initial_count = len(initial_prefs)
        
        # Generate code
        request = CodeGenerationRequest(
            prompt="Create a shopping cart system",
            language=Language.PYTHON,
            context={}
        )
        
        result = agent.generate_code(request)
        
        # Verify code generation succeeded
        self.assertTrue(result.success)
        
        # Check that preferences were learned
        final_prefs = agent.preference_system.get_preferences()
        final_count = len(final_prefs)
        
        # Should have learned some preferences from the generated code
        self.assertGreater(final_count, initial_count)
        
        # Check for specific preferences that should be learned
        pref_keys = [pref.key for pref in final_prefs.values()]
        self.assertIn('variable_naming', pref_keys)
        
        # Check for snake_case preference
        snake_case_prefs = [
            pref for pref in final_prefs.values() 
            if pref.value == 'snake_case'
        ]
        self.assertGreater(len(snake_case_prefs), 0)
        
        agent.shutdown()
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_user_feedback_learning(self, mock_tool, mock_executor,
                                  mock_fs, mock_analyzer, mock_generator):
        """Test learning preferences from user feedback."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Get initial preference count
        initial_prefs = agent.get_user_preferences()
        initial_count = len(initial_prefs)
        
        # Provide user feedback
        feedback = "I prefer using snake_case for variable naming and single quotes for strings"
        context = {
            'language': 'python',
            'topic': 'coding_style'
        }
        
        agent.learn_from_feedback(feedback, context)
        
        # Check that preferences were learned
        final_prefs = agent.get_user_preferences()
        final_count = len(final_prefs)
        
        self.assertGreater(final_count, initial_count)
        
        # Look for learned preferences from feedback
        learned_prefs = [
            pref for pref in final_prefs.values()
            if 'snake_case' in pref['value'].lower() or 'single' in pref['value'].lower()
        ]
        self.assertGreater(len(learned_prefs), 0)
        
        agent.shutdown()
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_preference_export_import(self, mock_tool, mock_executor,
                                    mock_fs, mock_analyzer, mock_generator):
        """Test exporting and importing preferences through agent."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Add some preferences
        agent.learn_from_feedback(
            "I prefer snake_case for Python variables",
            {'language': 'python'}
        )
        agent.learn_from_feedback(
            "Use camel_case for JavaScript variables",
            {'language': 'javascript'}
        )
        
        # Export preferences
        export_file = str(Path(self.temp_dir) / "exported_prefs.json")
        success = agent.export_preferences(export_file)
        self.assertTrue(success)
        self.assertTrue(Path(export_file).exists())
        
        # Verify export file content
        with open(export_file, 'r') as f:
            exported_data = json.load(f)
        
        self.assertIn('preferences', exported_data)
        self.assertIn('export_timestamp', exported_data)
        self.assertIn('version', exported_data)
        self.assertGreater(len(exported_data['preferences']), 0)
        
        # Clear preferences
        agent.preference_system._preferences.clear()
        # No need to explicitly save - handled internally
        
        # Verify preferences are cleared
        cleared_prefs = agent.get_user_preferences()
        self.assertEqual(len(cleared_prefs), 0)
        
        # Import preferences
        success = agent.import_preferences(export_file, merge=False)
        self.assertTrue(success)
        
        # Verify preferences are restored
        restored_prefs = agent.get_user_preferences()
        self.assertGreater(len(restored_prefs), 0)
        
        agent.shutdown()
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_preference_summary(self, mock_tool, mock_executor,
                              mock_fs, mock_analyzer, mock_generator):
        """Test getting preference summary through agent."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Add preferences from different sources
        agent.learn_from_feedback(
            "I prefer snake_case for Python variables",
            {'language': 'python'}
        )
        
        # Generate some code to learn from code analysis
        request = CodeGenerationRequest(
            prompt="Create a simple function",
            language=Language.PYTHON,
            context={}
        )
        agent.generate_code(request)
        
        # Get preference summary
        summary = agent.get_preference_summary()
        
        # Verify summary structure
        self.assertIn('total_preferences', summary)
        self.assertIn('high_confidence', summary)
        self.assertIn('by_category', summary)
        self.assertIn('by_source', summary)
        
        # Verify we have some preferences
        self.assertGreater(summary['total_preferences'], 0)
        
        # Verify categories are present
        self.assertIsInstance(summary['by_category'], dict)
        
        # Verify sources are present
        self.assertIsInstance(summary['by_source'], dict)
        
        agent.shutdown()
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_preference_cleanup(self, mock_tool, mock_executor,
                              mock_fs, mock_analyzer, mock_generator):
        """Test cleaning up old preferences through agent."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Add some preferences
        agent.learn_from_feedback(
            "I prefer const for JavaScript constants",
            {'language': 'javascript'}
        )
        
        # Get initial count
        initial_prefs = agent.get_user_preferences()
        initial_count = len(initial_prefs)
        
        # Cleanup (should not remove recent preferences)
        removed_count = agent.cleanup_old_preferences(days_old=1)
        
        # Since preferences are new, none should be removed
        self.assertEqual(removed_count, 0)
        
        # Verify preferences are still there
        final_prefs = agent.get_user_preferences()
        self.assertEqual(len(final_prefs), initial_count)
        
        agent.shutdown()


class TestPreferenceWorkflow(unittest.TestCase):
    """Test complete preference learning workflows."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.project_path = Path(self.temp_dir) / "workflow_test"
        self.project_path.mkdir(parents=True, exist_ok=True)
        self.mock_components()
    
    def mock_components(self):
        """Mock external components that aren't needed for preference testing."""
        from src.core.container import ServiceLocator
        from src.core.interfaces import (
            ICodeGenerator, IProjectAnalyzer, IFileSystemManager, 
            ICodeExecutor, IToolIntegrator
        )
        
        # Mock the code generator
        self.mock_code_generator = Mock()
        self.mock_code_generator.generate_code.return_value = CodeGenerationResult(
            code="def calculate_total_price(item_count, unit_price):\n    return item_count * unit_price\n",
            files={
                "test_file.py": "def calculate_total_price(item_count, unit_price):\n    return item_count * unit_price\n"
            },
            success=True,
            metadata={"language": "python"}
        )
        ServiceLocator.register_instance(ICodeGenerator, self.mock_code_generator)
        
        # Mock project analyzer
        self.mock_analyzer = Mock()
        self.mock_analyzer.analyze_project.return_value = Mock(
            project_type=ProjectType.PYTHON_APP,
            languages=[Language.PYTHON],
            dependencies=[],
            structure={}
        )
        ServiceLocator.register_instance(IProjectAnalyzer, self.mock_analyzer)
        
        # Mock file system manager
        self.mock_fs_manager = Mock()
        self.mock_fs_manager.read_file.return_value = "# Sample code"
        self.mock_fs_manager.write_file.return_value = True
        self.mock_fs_manager.file_exists.return_value = True
        ServiceLocator.register_instance(IFileSystemManager, self.mock_fs_manager)
        
        # Mock code executor
        self.mock_executor = Mock()
        self.mock_executor.execute_code.return_value = Mock(
            success=True,
            output="Test output",
            error=None
        )
        ServiceLocator.register_instance(ICodeExecutor, self.mock_executor)
        
        # Mock tool integrator
        self.mock_tool_integrator = Mock()
        self.mock_tool_integrator.get_available_tools.return_value = []
        ServiceLocator.register_instance(IToolIntegrator, self.mock_tool_integrator)
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir)
    
    @patch('src.core.code_generator.CodeGenerator')
    @patch('src.core.analyzer.ProjectAnalyzer')
    @patch('src.filesystem.manager.FileSystemManager')
    @patch('src.core.sandbox.SandboxCodeExecutor')
    @patch('src.tools.manager.ToolManager')
    def test_complete_preference_workflow(self, mock_tool, mock_executor,
                                        mock_fs, mock_analyzer, mock_generator):
        """Test a complete workflow of preference learning and application."""
        # Setup mocks
        mock_generator.return_value = self.mock_code_generator
        mock_analyzer.return_value = self.mock_analyzer
        mock_fs.return_value = self.mock_fs_manager
        mock_executor.return_value = self.mock_executor
        mock_tool.return_value = self.mock_tool_integrator
        
        # Initialize agent with project path
        agent = CodeMasterAgent(config_file=None)
        # Set the project path before initialization
        agent._project_path = str(self.project_path)
        # Configure data directory to use project path
        agent._config.set_config("general.data_directory", str(self.project_path))
        agent.initialize()
        
        # Step 1: Learn from user feedback
        agent.learn_from_feedback(
            "I prefer camel_case for JavaScript variables",
            {'language': 'javascript'}
        )
        
        # Step 2: Setup code generation mock to return async code
        async_js_code = """
async function fetchUserData(userId) {
    try {
        const response = await fetch(`/api/users/${userId}`);
        const userData = await response.json();
        return userData;
    } catch (error) {
        console.error('Error fetching user data:', error);
        throw error;
    }
}

class UserService {
    async createUser(userData) {
        const response = await fetch('/api/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(userData)
        });
        
        if (!response.ok) {
            throw new Error('Failed to create user');
        }
        
        return await response.json();
    }
}
"""
        
        self.mock_code_generator.generate_code.return_value = CodeGenerationResult(
            code=async_js_code,
            files={"user_service.js": async_js_code},
            success=True,
            metadata={"language": "javascript"}
        )
        
        # Step 3: Generate code (preferences should be applied)
        request = CodeGenerationRequest(
            prompt="Create a user service with async operations",
            language=Language.JAVASCRIPT,
            context={}
        )
        
        result = agent.generate_code(request)
        
        # Verify generation succeeded
        self.assertTrue(result.success)
        
        # Verify that preferences were applied to the request
        self.mock_code_generator.generate_code.assert_called_once()
        actual_request = self.mock_code_generator.generate_code.call_args[0][0]
        self.assertIn('preferences', actual_request.context)
        
        # Step 4: Check that new preferences were learned from generated code
        preferences = agent.get_user_preferences()
        
        # Should have preferences about camel_case (from the feedback)
        camel_case_prefs = [
            pref for pref in preferences.values()
            if 'camel_case' in pref['value'].lower() or 'camel' in pref['value'].lower()
        ]
        self.assertGreater(len(camel_case_prefs), 0)
        
        # Step 5: Get summary and verify learning
        summary = agent.get_preference_summary()
        self.assertGreater(summary['total_preferences'], 0)
        
        # Should have both user feedback and code analysis sources
        sources = summary['by_source']
        self.assertIn('user_feedback', sources)
        
        agent.shutdown()


if __name__ == '__main__':
    unittest.main()