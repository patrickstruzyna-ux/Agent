# Code Generation Engine

The Agent framework includes a powerful and extensible code generation engine that can automatically generate code based on natural language prompts. The engine supports multiple programming languages, project types, and uses both template-based and custom generation approaches.

## Overview

The code generation engine consists of several key components:

- **CodeGenerator**: Main orchestrator that handles code generation requests
- **TemplateEngine**: Manages pre-built code templates for common patterns
- **CodeTemplate**: Data structure representing reusable code templates
- **Intent Analysis**: Automatic detection of programming language and project type from prompts

## Features

### Supported Languages

- **Python**: Scripts, web applications, functions
- **JavaScript**: Web applications, Node.js servers
- **TypeScript**: Web applications, Node.js servers
- **Java**: Desktop applications, mobile apps
- **C#**: Desktop applications, web applications
- **Go**: CLI tools, web services
- **Rust**: System programming, CLI tools

### Supported Project Types

- **SCRIPT**: Simple scripts and utilities
- **WEB_APP**: Web applications (frontend and backend)
- **DESKTOP_APP**: Desktop GUI applications
- **MOBILE_APP**: Mobile applications
- **CLI_TOOL**: Command-line tools
- **LIBRARY**: Reusable libraries and packages
- **API**: REST APIs and web services

### Generation Methods

1. **Template-based Generation**: Uses pre-built templates for common patterns
2. **Custom Generation**: Fallback method for unique or unsupported requests
3. **Hybrid Approach**: Combines templates with custom modifications

## Architecture

### CodeGenerator Class

```python
class CodeGenerator(ICodeGenerator):
    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.template_engine = TemplateEngine()
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        # Main generation logic
```

**Key Methods:**
- `generate_code()`: Main entry point for code generation
- `_analyze_prompt()`: Analyzes natural language prompts to detect intent
- `_select_template()`: Selects appropriate template based on requirements
- `_generate_from_template()`: Generates code using selected template
- `_generate_custom_code()`: Fallback custom generation method

### TemplateEngine Class

```python
class TemplateEngine:
    def __init__(self):
        self.templates: Dict[str, CodeTemplate] = {}
        self._load_builtin_templates()
    
    def get_template(self, template_id: str) -> Optional[CodeTemplate]:
        # Retrieve specific template
    
    def find_templates(self, language: Optional[Language] = None, 
                      project_type: Optional[ProjectType] = None) -> List[CodeTemplate]:
        # Find templates matching criteria
```

**Key Methods:**
- `get_template()`: Retrieve template by ID
- `find_templates()`: Find templates by language/project type
- `add_template()`: Add custom templates
- `_load_builtin_templates()`: Load built-in templates

### CodeTemplate Structure

```python
@dataclass
class CodeTemplate:
    name: str
    language: Language
    project_type: ProjectType
    files: Dict[str, str]  # filename -> content
    dependencies: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
```

## Built-in Templates

### Python Templates

#### Python Hello World
- **ID**: `python_hello_world`
- **Type**: Script
- **Files**: `main.py`
- **Features**: Basic print statement with main guard

#### Python Function
- **ID**: `python_function`
- **Type**: Script
- **Files**: `main.py`
- **Features**: Function definition with docstring and example usage

#### Python Web App
- **ID**: `python_web_app`
- **Type**: Web Application
- **Files**: 
  - `app.py` (Flask application)
  - `templates/index.html` (HTML template)
  - `static/style.css` (CSS styles)
  - `static/script.js` (JavaScript)
  - `requirements.txt` (Dependencies)
- **Dependencies**: Flask, Jinja2
- **Features**: Complete Flask web application structure

### JavaScript Templates

#### JavaScript Web App
- **ID**: `javascript_web_app`
- **Type**: Web Application
- **Files**:
  - `index.html` (Main HTML file)
  - `style.css` (CSS styles)
  - `script.js` (JavaScript logic)
- **Features**: Modern HTML5 structure with responsive design

## Usage Examples

### Basic Usage

```python
from src.core.code_generator import CodeGenerator
from src.core.interfaces import CodeGenerationRequest, Language, ProjectType

# Initialize generator
generator = CodeGenerator()

# Create request
request = CodeGenerationRequest(
    prompt="Create a Python hello world script",
    language=Language.PYTHON,
    project_type=ProjectType.PYTHON_APP
)

# Generate code
result = generator.generate_code(request)

if result.success:
    print("Generated code:")
    print(result.code)
    
    # Access generated files
    for filename, content in result.files.items():
        print(f"File: {filename}")
        print(content)
else:
    print(f"Generation failed: {result.error_message}")
```

### Automatic Detection

```python
# Let the engine detect language and project type
request = CodeGenerationRequest(
    prompt="Build a JavaScript web application for task management"
)

result = generator.generate_code(request)
# Engine automatically detects JavaScript and WEB_APP
```

### Custom Templates

```python
# Add custom template
custom_template = CodeTemplate(
    name="Custom API Template",
    language=Language.PYTHON,
    project_type=ProjectType.WEB_APP,
    files={
        "main.py": "# Custom API implementation\nfrom flask import Flask\napp = Flask(__name__)",
        "requirements.txt": "Flask==2.3.0\nrequests==2.31.0"
    },
    dependencies=["Flask", "requests"]
)

generator.template_engine.add_template("custom_api", custom_template)
```

## Intent Analysis

The engine automatically analyzes natural language prompts to detect:

### Language Detection
- **Keywords**: "Python", "JavaScript", "Java", "C#", etc.
- **Framework mentions**: "Flask", "React", "Spring", etc.
- **File extensions**: ".py", ".js", ".java", etc.

### Project Type Detection
- **Web applications**: "web app", "website", "server", "API"
- **Scripts**: "script", "utility", "tool"
- **Desktop apps**: "desktop", "GUI", "window"
- **Mobile apps**: "mobile", "Android", "iOS"

### Feature Detection
- **Database**: "database", "SQL", "MongoDB"
- **Authentication**: "login", "auth", "user management"
- **API**: "REST", "GraphQL", "endpoint"
- **UI**: "interface", "frontend", "responsive"

## Configuration

The code generator can be configured through the `Config` class:

```python
from src.core.config import Config

config = Config()
config.code_generation = {
    "default_language": "python",
    "default_project_type": "script",
    "template_directory": "./templates",
    "max_file_size": 10000,
    "enable_custom_generation": True
}

generator = CodeGenerator(config)
```

## Error Handling

The engine provides comprehensive error handling:

```python
result = generator.generate_code(request)

if not result.success:
    print(f"Error: {result.error_message}")
    
    # Check specific error types
    if "template not found" in result.error_message:
        # Handle template missing
        pass
    elif "invalid language" in result.error_message:
        # Handle unsupported language
        pass
```

## Testing

Comprehensive test suite is available in `tests/test_code_generator.py`:

```bash
# Run all code generation tests
python -m pytest tests/test_code_generator.py -v

# Run specific test categories
python -m pytest tests/test_code_generator.py::TestTemplateEngine -v
python -m pytest tests/test_code_generator.py::TestCodeGenerator -v
```

## Demo and Examples

Try the interactive demo:

```bash
python examples/code_generation_demo.py
```

The demo showcases:
- Template-based generation
- Automatic language/type detection
- Custom generation fallback
- Interactive prompt testing

## Extension Points

### Adding New Templates

1. Create template definition:
```python
new_template = CodeTemplate(
    name="My Template",
    language=Language.PYTHON,
    project_type=ProjectType.PYTHON_APP,
    files={"main.py": "# Template content"},
    dependencies=["requests"]
)
```

2. Register template:
```python
generator.template_engine.add_template("my_template", new_template)
```

### Custom Generation Logic

Extend the `CodeGenerator` class:

```python
class CustomCodeGenerator(CodeGenerator):
    def _generate_custom_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        # Custom generation logic
        return super()._generate_custom_code(request)
```

### Template Loading

Load templates from external sources:

```python
class FileTemplateEngine(TemplateEngine):
    def load_from_directory(self, directory: Path):
        # Load templates from filesystem
        pass
```

## Best Practices

1. **Use specific prompts**: Include language and project type for better results
2. **Leverage templates**: Use built-in templates for common patterns
3. **Test generated code**: Always validate generated code before use
4. **Handle errors gracefully**: Check `result.success` before using generated code
5. **Customize templates**: Add domain-specific templates for your use cases

## Performance Considerations

- Template matching is O(n) where n is the number of templates
- Intent analysis uses simple keyword matching for speed
- Generated code is kept in memory; consider file size limits
- Custom generation may be slower than template-based generation

## Future Enhancements

- **AI-powered generation**: Integration with language models
- **Template marketplace**: Community-contributed templates
- **Code optimization**: Automatic code improvement suggestions
- **Multi-file projects**: Better support for complex project structures
- **Version control**: Template versioning and migration
- **IDE integration**: Direct integration with development environments