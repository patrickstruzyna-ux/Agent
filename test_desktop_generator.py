#!/usr/bin/env python3
"""
Test script for the Desktop Application Generator.
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.desktop_generator import DesktopApplicationGenerator
from core.interfaces import CodeGenerationRequest, ProjectType, Language

def test_desktop_generator():
    """Test the desktop application generator."""
    generator = DesktopApplicationGenerator()
    
    # Test 1: Generate a Tkinter application
    print("\n=== Testing Tkinter Application Generation ===")
    with tempfile.TemporaryDirectory() as temp_dir:
        request = CodeGenerationRequest(
            prompt="Create a simple Tkinter desktop application with a window, label, entry field, and button",
            project_type=ProjectType.DESKTOP_APP,
            language=Language.PYTHON,
            context={
                "project_name": "TestTkinterApp",
                "description": "A test Tkinter desktop application",
                "output_directory": temp_dir,
                "requirements": ["tkinter"]
            }
        )
        
        result = generator.generate_code(request)
        print(f"✓ Generated {len(result.files)} files for Tkinter application")
        
        # Check if main files were created
        expected_files = ['main.py', 'requirements.txt', 'README.md']
        for file_name in expected_files:
            file_path = os.path.join(temp_dir, file_name)
            if os.path.exists(file_path):
                print(f"✓ {file_name} created successfully")
            else:
                print(f"✗ {file_name} not found")
    
    # Test 2: Generate a WPF application
    print("\n=== Testing WPF Application Generation ===")
    with tempfile.TemporaryDirectory() as temp_dir:
        request = CodeGenerationRequest(
            prompt="Create a WPF desktop application with a main window, text box, and button",
            project_type=ProjectType.DESKTOP_APP,
            language=Language.CSHARP,
            context={
                "project_name": "TestWPFApp",
                "description": "A test WPF desktop application",
                "output_directory": temp_dir,
                "requirements": ["wpf"]
            }
        )
        
        result = generator.generate_code(request)
        print(f"✓ Generated {len(result.files)} files for WPF application")
        
        # Check if main files were created
        expected_files = ['TestWPFApp.csproj', 'App.xaml', 'App.xaml.cs', 'MainWindow.xaml', 'MainWindow.xaml.cs', 'README.md']
        for file_name in expected_files:
            file_path = os.path.join(temp_dir, file_name)
            if os.path.exists(file_path):
                print(f"✓ {file_name} created successfully")
            else:
                print(f"✗ {file_name} not found")
    
    # Test 3: Generate a PyQt application
    print("\n=== Testing PyQt Application Generation ===")
    with tempfile.TemporaryDirectory() as temp_dir:
        request = CodeGenerationRequest(
            prompt="Create a PyQt desktop application with a main window, menu bar, and status bar",
            project_type=ProjectType.DESKTOP_APP,
            language=Language.PYTHON,
            context={
                "project_name": "TestPyQtApp",
                "description": "A test PyQt desktop application",
                "output_directory": temp_dir,
                "requirements": ["pyqt5"]
            }
        )
        
        result = generator.generate_code(request)
        print(f"✓ Generated {len(result.files)} files for PyQt application")
        
        # Check if main files were created
        expected_files = ['main.py', 'requirements.txt', 'README.md']
        for file_name in expected_files:
            file_path = os.path.join(temp_dir, file_name)
            if os.path.exists(file_path):
                print(f"✓ {file_name} created successfully")
            else:
                print(f"✗ {file_name} not found")
    
    # Test 4: Test framework detection
    print("\n=== Testing Framework Detection ===")
    test_cases = [
        ("Create a simple GUI application using Tkinter", "tkinter"),
        ("Build a modern Windows desktop app with WPF", "wpf"),
        ("Develop a cross-platform application using PyQt", "pyqt"),
        ("Create a Java desktop application with Swing", "swing"),
        ("Build a JavaFX application", "javafx"),
        ("Create a Windows Forms application", "winforms")
    ]
    
    for description, expected_framework in test_cases:
        detected = generator._detect_desktop_framework(description)
        if detected == expected_framework:
            print(f"✓ Correctly detected {expected_framework} from: '{description}'")
        else:
            print(f"✗ Expected {expected_framework}, got {detected} from: '{description}'")
    
    # Test 5: Test supported frameworks
    print("\n=== Testing Supported Frameworks ===")
    frameworks = generator.list_supported_frameworks()
    expected_frameworks = ['tkinter', 'pyqt', 'swing', 'javafx', 'wpf', 'winforms']
    
    for framework in expected_frameworks:
        if framework in frameworks:
            print(f"✓ {framework} is supported")
        else:
            print(f"✗ {framework} is not supported")
    
    # Test 6: Test project type and language support
    print("\n=== Testing Project Type and Language Support ===")
    
    # Test project type support
    if generator.supports_project_type(ProjectType.DESKTOP_APP):
        print("✓ Supports DESKTOP project type")
    else:
        print("✗ Does not support DESKTOP project type")
    
    if not generator.supports_project_type(ProjectType.WEB_APP):
        print("✓ Correctly does not support WEB project type")
    else:
        print("✗ Incorrectly supports WEB project type")
    
    # Test language support
    supported_languages = [Language.PYTHON, Language.CSHARP, Language.JAVA]
    for lang in supported_languages:
        if generator.supports_language(lang):
            print(f"✓ Supports {lang.value} language")
        else:
            print(f"✗ Does not support {lang.value} language")
    
    if not generator.supports_language(Language.JAVASCRIPT):
        print("✓ Correctly does not support JavaScript language")
    else:
        print("✗ Incorrectly supports JavaScript language")
    
    print("\n=== Desktop Generator Tests Completed ===")

if __name__ == "__main__":
    test_desktop_generator()