#!/usr/bin/env python3
"""
Test script for the Web Application Generator
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.code_generator import CodeGenerator
from src.core.interfaces import CodeGenerationRequest, ProjectType, Language
from src.core.config import ConfigurationManager

def test_web_generator():
    """Test the web application generator functionality."""
    print("Testing Web Application Generator...")
    
    # Initialize configuration
    config = ConfigurationManager()
    
    # Initialize code generator
    generator = CodeGenerator(config)
    
    # Test React app generation
    print("\n1. Testing React App Generation:")
    react_request = CodeGenerationRequest(
        prompt="Create a React web application for a todo list",
        language=Language.JAVASCRIPT,
        project_type=ProjectType.WEB_APP
    )
    
    react_result = generator.generate_code(react_request)
    
    if react_result.success:
        print(f"✓ React app generated successfully!")
        print(f"  - Files generated: {len(react_result.files)}")
        print(f"  - Framework: {react_result.metadata.get('framework', 'unknown')}")
        print(f"  - Files: {list(react_result.files.keys())}")
    else:
        print(f"✗ React app generation failed: {react_result.error_message}")
    
    # Test Flask app generation
    print("\n2. Testing Flask App Generation:")
    flask_request = CodeGenerationRequest(
        prompt="Create a Flask web API for user management",
        language=Language.PYTHON,
        project_type=ProjectType.WEB_APP
    )
    
    flask_result = generator.generate_code(flask_request)
    
    if flask_result.success:
        print(f"✓ Flask app generated successfully!")
        print(f"  - Files generated: {len(flask_result.files)}")
        print(f"  - Framework: {flask_result.metadata.get('framework', 'unknown')}")
        print(f"  - Files: {list(flask_result.files.keys())}")
    else:
        print(f"✗ Flask app generation failed: {flask_result.error_message}")
    
    # Test framework detection
    print("\n3. Testing Framework Detection:")
    test_prompts = [
        "Build a Vue.js dashboard",
        "Create an Express.js REST API",
        "Make a vanilla HTML website",
        "Develop a React component library"
    ]
    
    for prompt in test_prompts:
        request = CodeGenerationRequest(
            prompt=prompt,
            language=Language.JAVASCRIPT
        )
        
        result = generator.generate_code(request)
        if result.success:
            framework = result.metadata.get('framework', 'unknown')
            print(f"  ✓ '{prompt}' -> {framework}")
        else:
            print(f"  ✗ '{prompt}' -> failed")
    
    print("\nWeb Application Generator test completed!")

if __name__ == "__main__":
    test_web_generator()