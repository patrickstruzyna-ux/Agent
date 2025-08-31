#!/usr/bin/env python3
"""
Test script for the Python Application Generator.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import unittest
from unittest.mock import patch, MagicMock
import tempfile
import shutil
from pathlib import Path

# Import the generator and interfaces
from core.python_generator import PythonApplicationGenerator
from core.interfaces import CodeGenerationRequest, CodeGenerationResult, Language, ProjectType

def test_python_generator():
    """Test the Python application generator."""
    print("Testing Python Application Generator...")
    
    # Initialize generator
    generator = PythonApplicationGenerator()
    
    # Test 1: Check supported languages and project types
    print("\n1. Testing supported languages and project types:")
    languages = generator.get_supported_languages()
    project_types = generator.get_supported_project_types()
    frameworks = generator.list_supported_frameworks()
    
    print(f"   Supported languages: {languages}")
    print(f"   Supported project types: {project_types}")
    print(f"   Supported frameworks: {frameworks}")
    
    # Test 2: Test framework info
    print("\n2. Testing framework information:")
    for framework in frameworks[:3]:  # Test first 3 frameworks
        try:
            info = generator.get_framework_info(framework)
            print(f"   {framework}: {info['name']} - {info['description']}")
            print(f"      Dependencies: {len(info['dependencies'])} packages")
        except Exception as e:
            print(f"   Error getting info for {framework}: {e}")
    
    # Test 3: Test project structure
    print("\n3. Testing project structure:")
    for framework in ['fastapi', 'flask', 'jupyter']:
        try:
            structure = generator.get_project_structure(framework)
            print(f"   {framework}: {len(structure)} files")
            print(f"      Files: {', '.join(structure[:5])}{'...' if len(structure) > 5 else ''}")
        except Exception as e:
            print(f"   Error getting structure for {framework}: {e}")
    
    # Test 4: Generate applications
    print("\n4. Testing application generation:")
    
    test_cases = [
        {
            "framework": "fastapi",
            "prompt": "Create a FastAPI application called test_api",
            "project_type": ProjectType.WEB_APP
        },
        {
            "framework": "flask",
            "prompt": "Build a Flask web application named flask_app",
            "project_type": ProjectType.WEB_APP
        },
        {
            "framework": "click",
            "prompt": "Generate a CLI tool called my_cli",
            "project_type": ProjectType.DESKTOP_APP
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n   Test 4.{i}: Generating {test_case['framework']} application")
        
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = os.path.join(temp_dir, f"test_{test_case['framework']}_app")
            
            # Create request
            request = CodeGenerationRequest(
                prompt=test_case['prompt'],
                language=Language.PYTHON,
                project_type=test_case['project_type']
            )
            # Add output_directory as an attribute
            request.output_directory = output_dir
            
            # Generate code
            try:
                result = generator.generate_code(request)
                
                if result.success:
                    print(f"      ✓ Success: {result.metadata.get('message', 'Generated successfully')}")
                    print(f"      ✓ Generated {len(result.metadata.get('generated_files', []))} files")
                    print(f"      ✓ Framework used: {result.metadata.get('framework_used', 'unknown')}")
                    
                    # Verify some key files exist
                    key_files = {
                        'fastapi': ['main.py', 'requirements.txt', 'README.md'],
                        'flask': ['app.py', 'requirements.txt', 'README.md'],
                        'click': ['cli.py', 'requirements.txt', 'README.md']
                    }
                    
                    expected_files = key_files.get(test_case['framework'], [])
                    for file_name in expected_files:
                        file_path = os.path.join(output_dir, file_name)
                        if os.path.exists(file_path):
                            print(f"      ✓ {file_name} created successfully")
                            
                            # Check file content
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                                if len(content) > 100:  # Basic content check
                                    print(f"        - Content length: {len(content)} characters")
                                else:
                                    print(f"        - Warning: {file_name} seems too short")
                        else:
                            print(f"      ✗ {file_name} not found")
                else:
                    print(f"      ✗ Failed: {result.error_message or 'Unknown error'}")
                    
            except Exception as e:
                print(f"      ✗ Exception: {str(e)}")
    
    # Test 5: Test framework detection
    print("\n5. Testing framework detection:")
    detection_tests = [
        ("Create a REST API", "fastapi"),
        ("Build a Flask web app", "flask"),
        ("Generate a CLI tool", "click"),
        ("Create a data science project", "jupyter"),
        ("Build a desktop GUI", "tkinter")
    ]
    
    for prompt, expected in detection_tests:
        detected = generator._detect_framework(prompt)
        status = "✓" if detected == expected else "✗"
        print(f"   {status} '{prompt}' -> {detected} (expected: {expected})")
    
    print("\n✓ Python Application Generator testing completed!")

if __name__ == "__main__":
    test_python_generator()