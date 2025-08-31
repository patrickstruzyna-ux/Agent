"""Documentation Generator.

This module provides functionality to generate comprehensive documentation
for projects including README files, code comments, and API documentation.
"""

from typing import Dict, List, Optional, Any
import os
import ast
import re
from pathlib import Path
from dataclasses import dataclass
from .interfaces import ICodeGenerator, CodeGenerationRequest, CodeGenerationResult, ProjectType, Language


@dataclass
class DocumentationConfig:
    """Configuration for documentation generation."""
    include_readme: bool = True
    include_api_docs: bool = True
    include_code_comments: bool = True
    include_examples: bool = True
    include_diagrams: bool = True
    output_format: str = 'markdown'  # markdown, html, rst
    template_style: str = 'standard'  # standard, minimal, detailed


@dataclass
class DocumentationResult:
    """Result of documentation generation."""
    files: Dict[str, str]  # filename -> content
    readme_content: str
    api_docs: Dict[str, str]  # module -> docs
    examples: List[str]
    diagrams: List[str]
    success: bool
    error_message: Optional[str] = None


class DocumentationGenerator(ICodeGenerator):
    """Generator for comprehensive project documentation."""
    
    def __init__(self):
        """Initialize the documentation generator."""
        self.supported_languages = ['python', 'javascript', 'java', 'csharp']
        self.supported_formats = ['markdown', 'html', 'rst']
        self.template_styles = ['standard', 'minimal', 'detailed']
        
        # README templates for different project types
        self.readme_templates = {
            'web_app': self._get_web_app_readme_template(),
            'api': self._get_api_readme_template(),
            'cli_app': self._get_cli_readme_template(),
            'desktop_app': self._get_desktop_readme_template(),
            'mobile_app': self._get_mobile_readme_template(),
            'game_app': self._get_game_readme_template(),
            'library': self._get_library_readme_template()
        }
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate documentation based on the request."""
        try:
            # Parse the request to extract documentation requirements
            config = self._parse_documentation_request(request)
            
            # Generate documentation
            result = self.generate_documentation(
                project_path=request.context.get('project_path', '.'),
                config=config,
                project_type=request.project_type,
                language=request.language
            )
            
            if result.success:
                return CodeGenerationResult(
                    code=result.readme_content,
                    files=result.files,
                    metadata={
                        'api_docs': result.api_docs,
                        'examples': result.examples,
                        'diagrams': result.diagrams
                    },
                    success=True
                )
            else:
                return CodeGenerationResult(
                    code='',
                    files={},
                    metadata={},
                    success=False,
                    error_message=result.error_message
                )
                
        except Exception as e:
            return CodeGenerationResult(
                code='',
                files={},
                metadata={},
                success=False,
                error_message=f"Documentation generation failed: {str(e)}"
            )
    
    def generate_documentation(self, project_path: str, config: DocumentationConfig, 
                             project_type: Optional[ProjectType] = None,
                             language: Optional[Language] = None) -> DocumentationResult:
        """Generate comprehensive documentation for a project."""
        try:
            files = {}
            api_docs = {}
            examples = []
            diagrams = []
            
            # Analyze project structure
            project_info = self._analyze_project(project_path)
            
            # Detect project type and language if not provided
            if not project_type:
                project_type = self._detect_project_type(project_path)
            if not language:
                language = self._detect_primary_language(project_path)
            
            # Generate README
            readme_content = ''
            if config.include_readme:
                readme_content = self._generate_readme(
                    project_info, project_type, language, config
                )
                files['README.md'] = readme_content
            
            # Generate API documentation
            if config.include_api_docs:
                api_docs = self._generate_api_documentation(
                    project_path, language, config
                )
                for module, docs in api_docs.items():
                    files[f'docs/api/{module}.md'] = docs
            
            # Generate code comments
            if config.include_code_comments:
                self._add_code_comments(project_path, language)
            
            # Generate usage examples
            if config.include_examples:
                examples = self._generate_examples(project_info, language)
                files['docs/examples.md'] = self._format_examples(examples)
            
            # Generate diagrams
            if config.include_diagrams:
                diagrams = self._generate_diagrams(project_info)
                for i, diagram in enumerate(diagrams):
                    files[f'docs/diagrams/diagram_{i+1}.md'] = diagram
            
            # Generate additional documentation files
            files.update(self._generate_additional_docs(project_info, config))
            
            return DocumentationResult(
                files=files,
                readme_content=readme_content,
                api_docs=api_docs,
                examples=examples,
                diagrams=diagrams,
                success=True
            )
            
        except Exception as e:
            return DocumentationResult(
                files={},
                readme_content='',
                api_docs={},
                examples=[],
                diagrams=[],
                success=False,
                error_message=str(e)
            )
    
    def supports_project_type(self, project_type: ProjectType) -> bool:
        """Check if this generator supports the given project type."""
        return True  # Documentation can be generated for any project type
    
    def supports_language(self, language: Language) -> bool:
        """Check if this generator supports the given language."""
        return language.value in self.supported_languages
    
    def _parse_documentation_request(self, request: CodeGenerationRequest) -> DocumentationConfig:
        """Parse the request to extract documentation configuration."""
        config = DocumentationConfig()
        
        if request.context:
            config.include_readme = request.context.get('include_readme', True)
            config.include_api_docs = request.context.get('include_api_docs', True)
            config.include_code_comments = request.context.get('include_code_comments', True)
            config.include_examples = request.context.get('include_examples', True)
            config.include_diagrams = request.context.get('include_diagrams', True)
            config.output_format = request.context.get('output_format', 'markdown')
            config.template_style = request.context.get('template_style', 'standard')
        
        return config
    
    def _analyze_project(self, project_path: str) -> Dict[str, Any]:
        """Analyze project structure and extract information."""
        project_info = {
            'name': os.path.basename(project_path),
            'path': project_path,
            'files': [],
            'directories': [],
            'dependencies': [],
            'entry_points': [],
            'modules': [],
            'classes': [],
            'functions': []
        }
        
        # Scan project files
        for root, dirs, files in os.walk(project_path):
            # Skip hidden directories and common ignore patterns
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'node_modules']]
            
            for file in files:
                if not file.startswith('.'):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, project_path)
                    project_info['files'].append(rel_path)
                    
                    # Analyze Python files
                    if file.endswith('.py'):
                        self._analyze_python_file(file_path, project_info)
                    # Analyze JavaScript files
                    elif file.endswith(('.js', '.ts')):
                        self._analyze_javascript_file(file_path, project_info)
        
        # Extract dependencies
        project_info['dependencies'] = self._extract_dependencies(project_path)
        
        return project_info
    
    def _analyze_python_file(self, file_path: str, project_info: Dict[str, Any]):
        """Analyze a Python file and extract classes and functions."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    project_info['classes'].append({
                        'name': node.name,
                        'file': file_path,
                        'docstring': ast.get_docstring(node),
                        'methods': [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    })
                elif isinstance(node, ast.FunctionDef):
                    project_info['functions'].append({
                        'name': node.name,
                        'file': file_path,
                        'docstring': ast.get_docstring(node),
                        'args': [arg.arg for arg in node.args.args]
                    })
        except Exception:
            pass  # Skip files that can't be parsed
    
    def _extract_dependencies(self, project_path: str) -> List[str]:
        """Extract project dependencies from various files."""
        dependencies = []
        
        # Python dependencies
        req_files = ['requirements.txt', 'setup.py', 'pyproject.toml']
        for req_file in req_files:
            req_path = os.path.join(project_path, req_file)
            if os.path.exists(req_path):
                dependencies.extend(self._parse_python_dependencies(req_path))
        
        # JavaScript dependencies
        package_json = os.path.join(project_path, 'package.json')
        if os.path.exists(package_json):
            dependencies.extend(self._parse_js_dependencies(package_json))
        
        return list(set(dependencies))  # Remove duplicates
    
    def _parse_python_dependencies(self, file_path: str) -> List[str]:
        """Parse Python dependency files."""
        dependencies = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if file_path.endswith('requirements.txt'):
                for line in content.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Extract package name (before version specifiers)
                        pkg = re.split(r'[>=<!=]', line)[0].strip()
                        dependencies.append(pkg)
            
        except Exception:
            pass
        
        return dependencies
    
    def _parse_js_dependencies(self, file_path: str) -> List[str]:
        """Parse JavaScript package.json dependencies."""
        dependencies = []
        try:
            import json
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for dep_type in ['dependencies', 'devDependencies']:
                if dep_type in data:
                    dependencies.extend(data[dep_type].keys())
        except Exception:
            pass
        
        return dependencies
    
    def _detect_project_type(self, project_path: str) -> str:
        """Detect the project type based on files and structure."""
        files = os.listdir(project_path)
        
        # Web app indicators
        if any(f in files for f in ['app.py', 'main.py', 'server.js', 'index.html']):
            return 'web_app'
        
        # Desktop app indicators
        if any(f in files for f in ['main.py', 'app.py']) and 'tkinter' in str(files):
            return 'desktop_app'
        
        # Mobile app indicators
        if any(f in files for f in ['App.js', 'MainActivity.java', 'AppDelegate.swift']):
            return 'mobile_app'
        
        # Game indicators
        if any(f in files for f in ['game.py', 'main.py']) and any('game' in f.lower() for f in files):
            return 'game_app'
        
        # Default to library
        return 'library'
    
    def _detect_primary_language(self, project_path: str) -> str:
        """Detect the primary programming language."""
        language_counts = {}
        
        for root, dirs, files in os.walk(project_path):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in ['.py']:
                    language_counts['python'] = language_counts.get('python', 0) + 1
                elif ext in ['.js', '.ts']:
                    language_counts['javascript'] = language_counts.get('javascript', 0) + 1
                elif ext in ['.java']:
                    language_counts['java'] = language_counts.get('java', 0) + 1
                elif ext in ['.cs']:
                    language_counts['csharp'] = language_counts.get('csharp', 0) + 1
        
        if language_counts:
            return max(language_counts, key=language_counts.get)
        return 'python'  # Default
    
    def _generate_readme(self, project_info: Dict[str, Any], project_type: str, 
                        language: str, config: DocumentationConfig) -> str:
        """Generate README content based on project information."""
        template = self.readme_templates.get(project_type, self.readme_templates['library'])
        
        # Replace placeholders with actual project information
        readme_content = template.format(
            project_name=project_info['name'].replace('_', ' ').title(),
            project_description=f"A {project_type.name.replace('_', ' ').lower()} built with {language.name.title()}",
            dependencies='\n'.join([f"- {dep}" for dep in project_info['dependencies'][:10]]),
            installation_cmd=self._get_installation_command(language),
            usage_example=self._generate_usage_example(project_info, language),
            api_overview=self._generate_api_overview(project_info)
        )
        
        return readme_content
    
    def _generate_api_documentation(self, project_path: str, language: str, 
                                  config: DocumentationConfig) -> Dict[str, str]:
        """Generate API documentation for modules."""
        api_docs = {}
        
        if language == 'python':
            for root, dirs, files in os.walk(project_path):
                for file in files:
                    if file.endswith('.py') and not file.startswith('test_'):
                        file_path = os.path.join(root, file)
                        module_name = os.path.splitext(file)[0]
                        docs = self._generate_python_module_docs(file_path)
                        if docs:
                            api_docs[module_name] = docs
        
        return api_docs
    
    def _generate_python_module_docs(self, file_path: str) -> str:
        """Generate documentation for a Python module."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            module_doc = ast.get_docstring(tree) or "No module description available."
            
            docs = f"# {os.path.basename(file_path)}\n\n{module_doc}\n\n"
            
            # Document classes
            classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
            if classes:
                docs += "## Classes\n\n"
                for cls in classes:
                    cls_doc = ast.get_docstring(cls) or "No description available."
                    docs += f"### {cls.name}\n\n{cls_doc}\n\n"
                    
                    # Document methods
                    methods = [node for node in cls.body if isinstance(node, ast.FunctionDef)]
                    if methods:
                        docs += "#### Methods\n\n"
                        for method in methods:
                            method_doc = ast.get_docstring(method) or "No description available."
                            args = [arg.arg for arg in method.args.args]
                            docs += f"- **{method.name}({', '.join(args)})**: {method_doc}\n"
                        docs += "\n"
            
            # Document functions
            functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
            if functions:
                docs += "## Functions\n\n"
                for func in functions:
                    func_doc = ast.get_docstring(func) or "No description available."
                    args = [arg.arg for arg in func.args.args]
                    docs += f"### {func.name}({', '.join(args)})\n\n{func_doc}\n\n"
            
            return docs
            
        except Exception:
            return ""
    
    def _add_code_comments(self, project_path: str, language: str):
        """Add comprehensive comments to code files."""
        # This would modify files in place to add comments
        # For now, we'll skip this to avoid modifying existing code
        pass
    
    def _generate_examples(self, project_info: Dict[str, Any], language: str) -> List[str]:
        """Generate usage examples based on project structure."""
        examples = []
        
        if language == 'python':
            # Generate basic usage example
            if project_info['classes']:
                cls = project_info['classes'][0]
                examples.append(f"""
# Basic Usage Example
from {project_info['name']} import {cls['name']}

# Create an instance
instance = {cls['name']}()

# Use the instance
result = instance.some_method()
print(result)
""")
            
            if project_info['functions']:
                func = project_info['functions'][0]
                examples.append(f"""
# Function Usage Example
from {project_info['name']} import {func['name']}

# Call the function
result = {func['name']}()
print(result)
""")
        
        return examples
    
    def _format_examples(self, examples: List[str]) -> str:
        """Format examples into markdown."""
        content = "# Usage Examples\n\n"
        for i, example in enumerate(examples, 1):
            content += f"## Example {i}\n\n```python{example}```\n\n"
        return content
    
    def _generate_diagrams(self, project_info: Dict[str, Any]) -> List[str]:
        """Generate architecture diagrams in markdown format."""
        diagrams = []
        
        # Generate class diagram
        if project_info['classes']:
            class_diagram = self._generate_class_diagram(project_info['classes'])
            diagrams.append(class_diagram)
        
        # Generate project structure diagram
        structure_diagram = self._generate_structure_diagram(project_info)
        diagrams.append(structure_diagram)
        
        return diagrams
    
    def _generate_class_diagram(self, classes: List[Dict[str, Any]]) -> str:
        """Generate a class diagram in mermaid format."""
        diagram = "# Class Diagram\n\n```mermaid\nclassDiagram\n"
        
        for cls in classes[:10]:  # Limit to first 10 classes
            diagram += f"    class {cls['name']} {{\n"
            if 'methods' in cls:
                for method in cls['methods'][:5]:  # Limit methods
                    diagram += f"        +{method}()\n"
            diagram += "    }\n"
        
        diagram += "```\n"
        return diagram
    
    def _generate_structure_diagram(self, project_info: Dict[str, Any]) -> str:
        """Generate a project structure diagram."""
        diagram = "# Project Structure\n\n```\n"
        diagram += f"{project_info['name']}/\n"
        
        # Group files by directory
        dirs = {}
        for file_path in project_info['files'][:20]:  # Limit files shown
            dir_name = os.path.dirname(file_path) or '.'
            if dir_name not in dirs:
                dirs[dir_name] = []
            dirs[dir_name].append(os.path.basename(file_path))
        
        for dir_name, files in dirs.items():
            if dir_name != '.':
                diagram += f"├── {dir_name}/\n"
                for file in files:
                    diagram += f"│   ├── {file}\n"
            else:
                for file in files:
                    diagram += f"├── {file}\n"
        
        diagram += "```\n"
        return diagram
    
    def _generate_additional_docs(self, project_info: Dict[str, Any], 
                                config: DocumentationConfig) -> Dict[str, str]:
        """Generate additional documentation files."""
        docs = {}
        
        # Generate CONTRIBUTING.md
        docs['CONTRIBUTING.md'] = self._generate_contributing_guide()
        
        # Generate CHANGELOG.md
        docs['CHANGELOG.md'] = self._generate_changelog()
        
        # Generate LICENSE
        docs['LICENSE'] = self._generate_license()
        
        # Generate docs/installation.md
        docs['docs/installation.md'] = self._generate_installation_guide(project_info)
        
        return docs
    
    def _get_installation_command(self, language: str) -> str:
        """Get the installation command for the language."""
        commands = {
            'python': 'pip install -r requirements.txt',
            'javascript': 'npm install',
            'java': 'mvn install',
            'csharp': 'dotnet restore'
        }
        return commands.get(language, 'See installation guide')
    
    def _generate_usage_example(self, project_info: Dict[str, Any], language: str) -> str:
        """Generate a basic usage example."""
        if language == 'python':
            return f"""
```python
from {project_info['name']} import main

# Run the application
main()
```"""
        elif language == 'javascript':
            return """
```javascript
const app = require('./app');

// Start the application
app.start();
```"""
        else:
            return "See examples directory for usage examples."
    
    def _generate_api_overview(self, project_info: Dict[str, Any]) -> str:
        """Generate an API overview."""
        overview = "## API Overview\n\n"
        
        if project_info['classes']:
            overview += "### Classes\n\n"
            for cls in project_info['classes'][:5]:
                overview += f"- **{cls['name']}**: {cls.get('docstring', 'No description')}\n"
        
        if project_info['functions']:
            overview += "\n### Functions\n\n"
            for func in project_info['functions'][:5]:
                overview += f"- **{func['name']}**: {func.get('docstring', 'No description')}\n"
        
        return overview
    
    def _generate_contributing_guide(self) -> str:
        """Generate a CONTRIBUTING.md file."""
        return """
# Contributing to this Project

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Run tests to ensure everything works
6. Commit your changes: `git commit -m "Add your feature"`
7. Push to your branch: `git push origin feature/your-feature-name`
8. Create a Pull Request

## Code Style

- Follow the existing code style
- Add comments for complex logic
- Write tests for new features
- Update documentation as needed

## Reporting Issues

Please use the GitHub issue tracker to report bugs or request features.
"""
    
    def _generate_changelog(self) -> str:
        """Generate a CHANGELOG.md file."""
        return """
# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- Initial project setup
- Core functionality implementation

### Changed
- N/A

### Deprecated
- N/A

### Removed
- N/A

### Fixed
- N/A

### Security
- N/A
"""
    
    def _generate_license(self) -> str:
        """Generate a LICENSE file."""
        return """
MIT License

Copyright (c) 2024 Project Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    
    def _generate_installation_guide(self, project_info: Dict[str, Any]) -> str:
        """Generate an installation guide."""
        language = project_info.get('language', 'python')
        
        if language == 'python':
            return """
# Installation Guide

## Prerequisites

- Python 3.7 or higher
- pip package manager

## Installation Steps

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <project-directory>
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python main.py
   ```

## Development Installation

For development, install additional dependencies:
```bash
pip install -r requirements-dev.txt
```

## Troubleshooting

If you encounter issues:
1. Ensure you're using the correct Python version
2. Check that all dependencies are installed
3. Verify your virtual environment is activated
"""
        elif language == 'javascript':
            return """
# Installation Guide

## Prerequisites

- Node.js 14 or higher
- npm or yarn package manager

## Installation Steps

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <project-directory>
   ```

2. Install dependencies:
   ```bash
   npm install
   # or
   yarn install
   ```

3. Run the application:
   ```bash
   npm start
   # or
   yarn start
   ```

## Development

For development mode:
```bash
npm run dev
```

## Building for Production

```bash
npm run build
```
"""
        else:
            return """
# Installation Guide

Please refer to the project's README.md for installation instructions specific to this technology stack.
"""
    
    def _get_web_app_readme_template(self) -> str:
        """Get README template for web applications."""
        return """
# {project_name}

{project_description}

## Features

- Modern web application
- Responsive design
- RESTful API
- Database integration

## Installation

{installation_cmd}

## Usage

{usage_example}

## Dependencies

{dependencies}

{api_overview}

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _get_api_readme_template(self) -> str:
        """Get README template for API projects."""
        return """
# {project_name} API

{project_description}

## API Endpoints

- GET /api/health - Health check
- GET /api/docs - API documentation

## Installation

{installation_cmd}

## Usage

{usage_example}

## Dependencies

{dependencies}

{api_overview}

## Authentication

API uses token-based authentication.

## Rate Limiting

API requests are rate limited to 1000 requests per hour.

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _get_cli_readme_template(self) -> str:
        """Get README template for CLI applications."""
        return """
# {project_name}

{project_description}

## Installation

{installation_cmd}

## Usage

{usage_example}

## Commands

- `--help` - Show help information
- `--version` - Show version

## Dependencies

{dependencies}

{api_overview}

## Configuration

Configuration can be set via environment variables or config file.

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _get_desktop_readme_template(self) -> str:
        """Get README template for desktop applications."""
        return """
# {project_name}

{project_description}

## Features

- Cross-platform desktop application
- Modern GUI interface
- File management capabilities

## Installation

{installation_cmd}

## Usage

{usage_example}

## Dependencies

{dependencies}

{api_overview}

## System Requirements

- Operating System: Windows 10+, macOS 10.14+, or Linux
- RAM: 4GB minimum
- Storage: 100MB available space

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _get_mobile_readme_template(self) -> str:
        """Get README template for mobile applications."""
        return """
# {project_name}

{project_description}

## Features

- Native mobile application
- Cross-platform support
- Offline capabilities

## Installation

{installation_cmd}

## Usage

{usage_example}

## Dependencies

{dependencies}

{api_overview}

## Platform Support

- iOS 12.0+
- Android 8.0+ (API level 26)

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _get_game_readme_template(self) -> str:
        """Get README template for game applications."""
        return """
# {project_name}

{project_description}

## Features

- Interactive gameplay
- Multiple levels/stages
- Score tracking
- Sound effects and music

## Installation

{installation_cmd}

## Usage

{usage_example}

## Controls

- Arrow keys: Movement
- Space: Action
- ESC: Pause/Menu

## Dependencies

{dependencies}

{api_overview}

## System Requirements

- Graphics: DirectX 11 compatible
- Sound: DirectX compatible sound card

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _get_library_readme_template(self) -> str:
        """Get README template for library projects."""
        return """
# {project_name}

{project_description}

## Installation

{installation_cmd}

## Quick Start

{usage_example}

## Dependencies

{dependencies}

{api_overview}

## Documentation

Detailed documentation is available in the `docs/` directory.

## Examples

See the `examples/` directory for usage examples.

## Testing

Run tests with:
```bash
pytest tests/
```

## Contributing

See CONTRIBUTING.md for guidelines.

## License

See LICENSE file for details.
"""
    
    def _analyze_javascript_file(self, file_path: str, project_info: Dict[str, Any]):
        """Analyze a JavaScript file and extract functions and classes."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple regex-based extraction for JavaScript
            # Function declarations
            func_pattern = r'function\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\('
            functions = re.findall(func_pattern, content)
            
            # Class declarations
            class_pattern = r'class\s+([a-zA-Z_$][a-zA-Z0-9_$]*)'
            classes = re.findall(class_pattern, content)
            
            for func in functions:
                project_info['functions'].append({
                    'name': func,
                    'file': file_path,
                    'language': 'javascript'
                })
            
            for cls in classes:
                project_info['classes'].append({
                    'name': cls,
                    'file': file_path,
                    'language': 'javascript'
                })
        except Exception:
            pass  # Skip files that can't be parsed