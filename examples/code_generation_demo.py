#!/usr/bin/env python3
"""Demo script showcasing the enhanced code generation engine capabilities."""

import sys
import os
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.code_generator import CodeGenerator
from core.interfaces import CodeGenerationRequest, ProjectType, Language
from core.config import ConfigurationManager


def print_separator(title: str):
    """Print a formatted separator with title."""
    print("\n" + "=" * 60)
    print(f" {title} ")
    print("=" * 60)


def print_result(result, show_files: bool = True):
    """Print the code generation result in a formatted way."""
    if result.success:
        print("✅ Generation successful!")
        print(f"\n📝 Generated Code:")
        print("-" * 40)
        if len(result.code) > 500:
            print(result.code[:500] + "...\n[truncated]")
        else:
            print(result.code)
        
        if show_files and result.files:
            print(f"\n📁 Generated Files ({len(result.files)}):")
            for filename, content in result.files.items():
                print(f"  • {filename} ({len(content)} chars)")
        
        if result.metadata:
            print(f"\n🔧 Metadata:")
            for key, value in result.metadata.items():
                print(f"  • {key}: {value}")
    else:
        print("❌ Generation failed!")
        print(f"Error: {result.error_message}")


def demo_python_hello_world():
    """Demo: Generate a Python hello world script."""
    print_separator("Python Hello World Script")
    
    generator = CodeGenerator()
    request = CodeGenerationRequest(
        prompt="Create a Python hello world script",
        language=Language.PYTHON,
        project_type=ProjectType.PYTHON_APP
    )
    
    result = generator.generate_code(request)
    print_result(result)


def demo_python_web_app():
    """Demo: Generate a Python web application."""
    print_separator("Python Web Application")
    
    generator = CodeGenerator()
    request = CodeGenerationRequest(
        prompt="Create a Python web application with Flask for task management",
        language=Language.PYTHON,
        project_type=ProjectType.WEB_APP
    )
    
    result = generator.generate_code(request)
    print_result(result, show_files=False)  # Don't show all file contents
    
    # Show structure of generated files
    if result.success and result.files:
        print(f"\n📁 File Structure:")
        for filename in sorted(result.files.keys()):
            print(f"  {filename}")


def demo_javascript_web_app():
    """Demo: Generate a JavaScript web application."""
    print_separator("JavaScript Web Application")
    
    generator = CodeGenerator()
    request = CodeGenerationRequest(
        prompt="Build a JavaScript web application for a simple calculator",
        language=Language.JAVASCRIPT,
        project_type=ProjectType.WEB_APP
    )
    
    result = generator.generate_code(request)
    print_result(result, show_files=False)
    
    # Show structure of generated files
    if result.success and result.files:
        print(f"\n📁 File Structure:")
        for filename in sorted(result.files.keys()):
            print(f"  {filename}")


def demo_python_function():
    """Demo: Generate a Python function."""
    print_separator("Python Function")
    
    generator = CodeGenerator()
    request = CodeGenerationRequest(
        prompt="Create a Python function that calculates the factorial of a number",
        language=Language.PYTHON,
        project_type=ProjectType.PYTHON_APP
    )
    
    result = generator.generate_code(request)
    print_result(result)


def demo_auto_detection():
    """Demo: Automatic language and project type detection."""
    print_separator("Automatic Detection")
    
    generator = CodeGenerator()
    
    # Test cases for automatic detection
    test_cases = [
        "Create a Python hello world",
        "Build a JavaScript web app",
        "Make a Python web application with Flask",
        "Generate a Node.js server",
        "Create a Python function for sorting"
    ]
    
    for i, prompt in enumerate(test_cases, 1):
        print(f"\n{i}. Prompt: '{prompt}'")
        request = CodeGenerationRequest(prompt=prompt)
        result = generator.generate_code(request)
        
        if result.success:
            method = result.metadata.get('generation_method', 'unknown')
            template = result.metadata.get('template_used', 'N/A')
            print(f"   ✅ Method: {method}, Template: {template}")
        else:
            print(f"   ❌ Failed: {result.error_message}")


def demo_custom_generation():
    """Demo: Custom code generation for unsupported templates."""
    print_separator("Custom Generation (No Template)")
    
    generator = CodeGenerator()
    request = CodeGenerationRequest(
        prompt="Create a Java mobile application for Android",
        language=Language.JAVA,
        project_type=ProjectType.MOBILE_APP
    )
    
    result = generator.generate_code(request)
    print_result(result)


def demo_template_listing():
    """Demo: List available templates."""
    print_separator("Available Templates")
    
    generator = CodeGenerator()
    templates = generator.template_engine.templates
    
    print(f"📋 Available Templates ({len(templates)}):")
    for template_id, template in templates.items():
        print(f"\n  🔧 {template.name}")
        print(f"     ID: {template_id}")
        print(f"     Language: {template.language.value}")
        print(f"     Type: {template.project_type.value}")
        print(f"     Files: {len(template.files)}")
        if template.dependencies:
            print(f"     Dependencies: {', '.join(template.dependencies)}")


def interactive_demo():
    """Interactive demo allowing user input."""
    print_separator("Interactive Demo")
    
    generator = CodeGenerator()
    
    print("Enter your code generation requests (type 'quit' to exit):")
    
    while True:
        try:
            prompt = input("\n🤖 Prompt: ").strip()
            
            if prompt.lower() in ['quit', 'exit', 'q']:
                break
            
            if not prompt:
                continue
            
            request = CodeGenerationRequest(prompt=prompt)
            result = generator.generate_code(request)
            
            print_result(result, show_files=False)
            
        except KeyboardInterrupt:
            print("\n\nExiting interactive demo...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Main demo function."""
    print("🚀 Code Generation Engine Demo")
    print("This demo showcases the capabilities of the enhanced code generation engine.")
    
    # Run all demos
    demo_template_listing()
    demo_python_hello_world()
    demo_python_function()
    demo_python_web_app()
    demo_javascript_web_app()
    demo_auto_detection()
    demo_custom_generation()
    
    # Ask if user wants interactive demo
    print("\n" + "=" * 60)
    try:
        response = input("Would you like to try the interactive demo? (y/n): ").strip().lower()
        if response in ['y', 'yes']:
            interactive_demo()
    except KeyboardInterrupt:
        pass
    
    print("\n🎉 Demo completed! Thank you for trying the code generation engine.")


if __name__ == "__main__":
    main()