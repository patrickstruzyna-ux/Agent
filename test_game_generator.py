#!/usr/bin/env python3
"""
Test script for the Game Application Generator integration.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.core.code_generator import CodeGenerator
from src.core.interfaces import CodeGenerationRequest, ProjectType, Language

def test_game_generator():
    """Test the game generator integration."""
    print("Testing Game Application Generator...")
    
    # Initialize the code generator
    generator = CodeGenerator()
    
    # Test 1: Pygame game generation
    print("\n1. Testing Pygame game generation...")
    request = CodeGenerationRequest(
        prompt="Create a simple pygame game with a player that can move around",
        project_type=ProjectType.GAME_APP,
        language=Language.PYTHON
    )
    
    result = generator.generate_code(request)
    
    if result.success:
        print(f"✓ Pygame game generated successfully!")
        print(f"  - Files generated: {result.metadata.get('files_generated', 0)}")
        print(f"  - Framework: {result.metadata.get('framework', 'unknown')}")
        print(f"  - Project name: {result.metadata.get('project_name', 'unknown')}")
        print(f"  - Main code length: {len(result.code)} characters")
    else:
        print(f"✗ Pygame game generation failed: {result.error_message}")
    
    # Test 2: Phaser.js game generation
    print("\n2. Testing Phaser.js game generation...")
    request = CodeGenerationRequest(
        prompt="Create a phaser.js platformer game",
        project_type=ProjectType.GAME_APP,
        language=Language.JAVASCRIPT
    )
    
    result = generator.generate_code(request)
    
    if result.success:
        print(f"✓ Phaser.js game generated successfully!")
        print(f"  - Files generated: {result.metadata.get('files_generated', 0)}")
        print(f"  - Framework: {result.metadata.get('framework', 'unknown')}")
        print(f"  - Project name: {result.metadata.get('project_name', 'unknown')}")
        print(f"  - Main code length: {len(result.code)} characters")
    else:
        print(f"✗ Phaser.js game generation failed: {result.error_message}")
    
    # Test 3: HTML5 Canvas game generation
    print("\n3. Testing HTML5 Canvas game generation...")
    request = CodeGenerationRequest(
        prompt="Create an HTML5 canvas game with collision detection",
        project_type=ProjectType.GAME_APP,
        language=Language.JAVASCRIPT
    )
    
    result = generator.generate_code(request)
    
    if result.success:
        print(f"✓ HTML5 Canvas game generated successfully!")
        print(f"  - Files generated: {result.metadata.get('files_generated', 0)}")
        print(f"  - Framework: {result.metadata.get('framework', 'unknown')}")
        print(f"  - Project name: {result.metadata.get('project_name', 'unknown')}")
        print(f"  - Main code length: {len(result.code)} characters")
    else:
        print(f"✗ HTML5 Canvas game generation failed: {result.error_message}")
    
    # Test 4: Check supported frameworks
    print("\n4. Testing supported frameworks...")
    try:
        supported_frameworks = generator.game_generator.list_supported_frameworks()
        print(f"✓ Supported frameworks: {supported_frameworks}")
    except Exception as e:
        print(f"✗ Failed to get supported frameworks: {e}")
    
    print("\nGame generator integration test completed!")

if __name__ == "__main__":
    test_game_generator()