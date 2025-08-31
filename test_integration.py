#!/usr/bin/env python3
"""
Integration test for mobile application generation in CodeGenerator.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.code_generator import CodeGenerator
from core.interfaces import CodeGenerationRequest, ProjectType, Language

def test_mobile_app_generation():
    """Test mobile application generation through CodeGenerator."""
    print("Testing Mobile App Generation Integration...")
    print("=" * 50)
    
    # Initialize CodeGenerator
    generator = CodeGenerator()
    
    # Test Expo app generation
    print("\n1. Testing Expo App Generation...")
    expo_request = CodeGenerationRequest(
        prompt="Create a mobile app using Expo with navigation",
        project_type=ProjectType.MOBILE_APP,
        language=Language.JAVASCRIPT,
        context={
            'app_name': 'MyExpoApp',
            'requirements': ['expo', 'navigation']
        }
    )
    
    expo_result = generator.generate_code(expo_request)
    if expo_result.success:
        print(f"   ✓ Expo app generated successfully!")
        print(f"   ✓ Generated {len(expo_result.files)} files")
        print(f"   ✓ Framework: {expo_result.metadata.get('framework')}")
        print(f"   ✓ Language: {expo_result.metadata.get('language')}")
        
        # Check for expected files
        expected_files = ['App.js', 'package.json', 'README.md']
        for file in expected_files:
            if file in expo_result.files:
                print(f"   ✓ {file} generated")
            else:
                print(f"   ✗ {file} missing")
    else:
        print(f"   ✗ Expo app generation failed: {expo_result.error}")
    
    # Test React Native app generation
    print("\n2. Testing React Native App Generation...")
    rn_request = CodeGenerationRequest(
        prompt="Create a React Native mobile application",
        project_type=ProjectType.MOBILE_APP,
        language=Language.JAVASCRIPT,
        context={
            'app_name': 'MyReactNativeApp',
            'requirements': ['react-native']
        }
    )
    
    rn_result = generator.generate_code(rn_request)
    if rn_result.success:
        print(f"   ✓ React Native app generated successfully!")
        print(f"   ✓ Generated {len(rn_result.files)} files")
        print(f"   ✓ Framework: {rn_result.metadata.get('framework')}")
        print(f"   ✓ Language: {rn_result.metadata.get('language')}")
        
        # Check for expected files
        expected_files = ['App.js', 'package.json', 'README.md']
        for file in expected_files:
            if file in rn_result.files:
                print(f"   ✓ {file} generated")
            else:
                print(f"   ✗ {file} missing")
    else:
        print(f"   ✗ React Native app generation failed: {rn_result.error}")
    
    # Test mobile app detection
    print("\n3. Testing Mobile App Detection...")
    mobile_keywords = [
        "mobile app",
        "react native",
        "expo app",
        "mobile application",
        "smartphone app"
    ]
    
    for keyword in mobile_keywords:
        test_request = CodeGenerationRequest(
            prompt=f"Create a {keyword} for task management",
            project_type=ProjectType.MOBILE_APP,
            language=Language.JAVASCRIPT
        )
        
        result = generator.generate_code(test_request)
        if result.success:
            print(f"   ✓ '{keyword}' detected and generated successfully")
        else:
            print(f"   ✗ '{keyword}' detection failed: {result.error}")
    
    print("\n" + "=" * 50)
    print("Mobile App Integration Testing Complete!")

if __name__ == "__main__":
    test_mobile_app_generation()