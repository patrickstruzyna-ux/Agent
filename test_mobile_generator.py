#!/usr/bin/env python3
"""
Test script for the Mobile Application Generator.

This script tests the mobile generator functionality by creating sample mobile applications
using different frameworks (React Native and Expo).
"""

import os
import sys
import tempfile
from pathlib import Path

# Add the src directory to the Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from core.mobile_generator import MobileApplicationGenerator

def test_mobile_generator():
    """Test the mobile application generator."""
    print("Testing Mobile Application Generator...")
    print("=" * 50)
    
    # Initialize the generator
    generator = MobileApplicationGenerator()
    
    # Test 1: List supported frameworks
    print("\n1. Supported Frameworks:")
    frameworks = generator.list_supported_frameworks()
    for framework in frameworks:
        print(f"   - {framework}")
    
    # Test 2: Generate Expo app
    print("\n2. Generating Expo Mobile App...")
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            files = generator.generate_mobile_app(
                framework="expo",
                project_name="TestExpoApp",
                output_dir=temp_dir
            )
            
            print(f"   Generated {len(files)} files:")
            for filename, filepath in files.items():
                file_size = os.path.getsize(filepath)
                print(f"     - {filename} ({file_size} bytes)")
                
                # Show content preview for key files
                if filename in ["App.js", "package.json"]:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        preview = content[:200] + "..." if len(content) > 200 else content
                        print(f"       Preview: {preview}")
                        
        except Exception as e:
            print(f"   Error: {e}")
    
    # Test 3: Generate React Native app
    print("\n3. Generating React Native Mobile App...")
    with tempfile.TemporaryDirectory() as temp_dir:
        try:
            files = generator.generate_mobile_app(
                framework="react-native",
                project_name="TestRNApp",
                output_dir=temp_dir
            )
            
            print(f"   Generated {len(files)} files:")
            for filename, filepath in files.items():
                file_size = os.path.getsize(filepath)
                print(f"     - {filename} ({file_size} bytes)")
                
                # Show content preview for key files
                if filename in ["App.js", "package.json"]:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        preview = content[:200] + "..." if len(content) > 200 else content
                        print(f"       Preview: {preview}")
                        
        except Exception as e:
            print(f"   Error: {e}")
    
    # Test 4: Test framework initialization
    print("\n4. Testing Framework Initialization...")
    for framework_name in frameworks:
        try:
            framework = generator._initialize_framework(framework_name)
            print(f"   - {framework_name}: ✓ Initialized successfully")
            print(f"     Language: {framework.language}")
            print(f"     Dependencies: {len(framework.dependencies)} packages")
        except Exception as e:
            print(f"   - {framework_name}: ✗ Error - {e}")
    
    print("\n" + "=" * 50)
    print("Mobile Generator Testing Complete!")

if __name__ == "__main__":
    test_mobile_generator()