#!/usr/bin/env python3
"""
Demo script showing mobile app generation capabilities.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.code_generator import CodeGenerator
from core.interfaces import CodeGenerationRequest, ProjectType, Language

def demo_mobile_generation():
    """Demonstrate mobile app generation."""
    print("Mobile App Generation Demo")
    print("=" * 40)
    
    generator = CodeGenerator()
    
    # Demo 1: Simple Expo app
    print("\n📱 Generating Expo Mobile App...")
    expo_request = CodeGenerationRequest(
        prompt="Create a simple mobile app using Expo for a todo list",
        project_type=ProjectType.MOBILE_APP,
        language=Language.JAVASCRIPT,
        context={'app_name': 'TodoApp'}
    )
    
    result = generator.generate_code(expo_request)
    if result.success:
        print(f"✅ Success! Generated {len(result.files)} files")
        print(f"📦 Framework: {result.metadata.get('framework', 'Unknown')}")
        
        # Show package.json preview
        if 'package.json' in result.files:
            package_content = result.files['package.json'][:200]
            print(f"\n📄 package.json preview:\n{package_content}...")
    else:
        print(f"❌ Failed: {result.error_message}")
    
    # Demo 2: React Native app
    print("\n📱 Generating React Native Mobile App...")
    rn_request = CodeGenerationRequest(
        prompt="Build a React Native app for weather tracking",
        project_type=ProjectType.MOBILE_APP,
        language=Language.JAVASCRIPT,
        context={'app_name': 'WeatherApp'}
    )
    
    result = generator.generate_code(rn_request)
    if result.success:
        print(f"✅ Success! Generated {len(result.files)} files")
        print(f"📦 Framework: {result.metadata.get('framework', 'Unknown')}")
        
        # Show App.js preview
        if 'App.js' in result.files:
            app_content = result.files['App.js'][:200]
            print(f"\n📄 App.js preview:\n{app_content}...")
    else:
        print(f"❌ Failed: {result.error_message}")
    
    print("\n" + "=" * 40)
    print("🎉 Mobile App Generation Demo Complete!")
    print("\n💡 The mobile generator supports:")
    print("   • Expo applications")
    print("   • React Native applications")
    print("   • Automatic framework detection")
    print("   • Complete project structure")
    print("   • Package.json with dependencies")
    print("   • README with setup instructions")

if __name__ == "__main__":
    demo_mobile_generation()