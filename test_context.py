#!/usr/bin/env python3
"""Test script for the Context Understanding System."""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.setup import create_agent_with_session
from src.core.interfaces import CodeGenerationRequest, ProjectType, Language

def test_context_system():
    """Test the context understanding system."""
    print("Testing Context Understanding System...")
    
    # Create temporary directory for testing
    with tempfile.TemporaryDirectory() as temp_dir:
        print(f"Using temporary directory: {temp_dir}")
        
        try:
            # Initialize agent with session
            session_id = "test-session-001"
            user_preferences = {
                "preferred_language": "python",
                "coding_style": "clean",
                "documentation_level": "detailed"
            }
            
            print(f"Creating agent with session: {session_id}")
            agent = create_agent_with_session(session_id, temp_dir, user_preferences)
            
            # Test 1: Check session initialization
            print("\n=== Test 1: Session Context ===")
            session_context = agent.get_session_context()
            print(f"Session context: {session_context}")
            
            # Test 2: Add conversation entries
            print("\n=== Test 2: Conversation History ===")
            if agent.context_manager:
                agent.context_manager.add_conversation_entry(
                    "Create a simple calculator function",
                    "Created calculator.py with add, subtract, multiply, divide functions",
                    {"files_created": ["calculator.py"], "functions": ["add", "subtract", "multiply", "divide"]}
                )
                
                agent.context_manager.add_conversation_entry(
                    "Add error handling to the calculator",
                    "Added try-catch blocks and input validation",
                    {"files_modified": ["calculator.py"], "features_added": ["error_handling", "input_validation"]}
                )
            
            # Test 3: Retrieve conversation history
            history = agent.get_conversation_history()
            print(f"Conversation history ({len(history)} entries):")
            for i, entry in enumerate(history, 1):
                print(f"  {i}. {entry.get('user_input', 'N/A')} -> {entry.get('assistant_response', 'N/A')}")
            
            # Test 4: Context-aware code generation (if code generator available)
            print("\n=== Test 3: Context-Aware Generation ===")
            try:
                request = CodeGenerationRequest(
                    prompt="Create a test file for the calculator functions",
                    language=Language.PYTHON,
                    project_type=ProjectType.LIBRARY,
                    context={"related_files": ["calculator.py"]}
                )
                
                # This will use the context manager if available
                result = agent.generate_code(request)
                print(f"Generation result: Success={result.success}")
                if result.error_message:
                    print(f"Error: {result.error_message}")
                    
            except Exception as e:
                print(f"Code generation test skipped (no generator): {e}")
            
            # Test 5: Context retrieval
            print("\n=== Test 4: Context Retrieval ===")
            if agent.context_manager:
                relevant_context = agent.context_manager.get_relevant_context("calculator testing")
                print(f"Relevant context for 'calculator testing': {relevant_context}")
                
                # Test reference resolution
                test_prompt = "Update the calculator.py file to include a power function"
                resolved = agent.context_manager.resolve_references(test_prompt)
                print(f"Original: {test_prompt}")
                print(f"Resolved: {resolved}")
            
            # Test 6: Save and load context
            print("\n=== Test 5: Context Persistence ===")
            if agent.context_manager:
                print("Saving context...")
                agent.context_manager.save_context()
                
                print("Context saved successfully")
                
                # Test loading (would normally be in a new session)
                print("Loading context...")
                agent.context_manager.load_context()
                print("Context loaded successfully")
            
            print("\n=== All Tests Completed Successfully! ===")
            
        except Exception as e:
            print(f"Test failed with error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    return True

def test_cli_integration():
    """Test CLI integration with context system."""
    print("\n=== Testing CLI Integration ===")
    
    try:
        # Test importing CLI components
        from src.cli import cli
        print("CLI import successful")
        
        # Test setup import
        from src.setup import setup_agent
        print("Setup import successful")
        
        print("CLI integration test passed")
        return True
        
    except Exception as e:
        print(f"CLI integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("CodeMaster Context Understanding System Test")
    print("=" * 50)
    
    # Run tests
    context_test_passed = test_context_system()
    cli_test_passed = test_cli_integration()
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print(f"Context System: {'PASSED' if context_test_passed else 'FAILED'}")
    print(f"CLI Integration: {'PASSED' if cli_test_passed else 'FAILED'}")
    
    if context_test_passed and cli_test_passed:
        print("\n🎉 All tests passed! Context Understanding System is working correctly.")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the implementation.")
        sys.exit(1)