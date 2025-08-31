# Code Refactoring System

The Code Refactoring System is a comprehensive tool for analyzing and improving code quality through automated detection of code smells and guided refactoring operations.

## Features

- **Code Smell Detection**: Automatically identifies common code quality issues
- **Multi-language Support**: Supports Python, JavaScript, Java, and C#
- **Refactoring Planning**: Creates structured plans for code improvements
- **Safe Execution**: Includes backup and validation mechanisms
- **CLI Integration**: Easy-to-use command-line interface

## Supported Code Smells

### General Code Smells
- **Long Method/Function**: Methods or functions that are too long
- **Large Class**: Classes with too many methods or responsibilities
- **Duplicate Code**: Repeated code blocks
- **Long Parameter List**: Methods with too many parameters
- **Feature Envy**: Methods that use more features from other classes
- **Data Clumps**: Groups of data that appear together frequently
- **Primitive Obsession**: Overuse of primitive types instead of objects
- **Switch Statements**: Complex switch/case statements
- **Temporary Field**: Fields that are only used in certain circumstances
- **Refused Bequest**: Subclasses that don't use inherited methods
- **Comments**: Excessive or unnecessary comments
- **Dead Code**: Unused code
- **Speculative Generality**: Unnecessary abstract classes or methods
- **Message Chains**: Long chains of method calls
- **Middle Man**: Classes that delegate most of their work
- **Inappropriate Intimacy**: Classes that know too much about each other
- **Alternative Classes with Different Interfaces**: Similar classes with different interfaces
- **Incomplete Library Class**: Libraries that don't provide needed functionality
- **Data Class**: Classes that only contain data
- **Lazy Class**: Classes that don't do enough to justify their existence

### Language-Specific Detection

#### Python
- Long methods (>20 lines)
- Large classes (>10 methods)
- High cyclomatic complexity (>10)
- Missing docstrings
- Unused imports

#### JavaScript
- Long functions (>20 lines)
- Deeply nested callbacks
- Global variables
- Missing semicolons
- Unused variables

## Refactoring Types

The system supports various refactoring operations:

- **Extract Method**: Break long methods into smaller ones
- **Extract Class**: Move related methods to a new class
- **Rename Variable/Method/Class**: Improve naming
- **Move Method**: Relocate methods to appropriate classes
- **Inline Method**: Replace method calls with method body
- **Replace Magic Number**: Replace literals with named constants
- **Introduce Parameter Object**: Group parameters into objects
- **Remove Dead Code**: Delete unused code
- **Simplify Conditional**: Simplify complex conditions
- **Replace Conditional with Polymorphism**: Use inheritance instead of conditionals

## Usage

### Command Line Interface

#### Analyze Code
```bash
python -m src.cli refactor analyze [PATH] [OPTIONS]
```

Options:
- `--language`: Specify programming language (python, javascript, java, csharp)
- `--output, -o`: Output file for refactoring plan (JSON format)
- `--format`: Output format (text, json)

Example:
```bash
python -m src.cli refactor analyze ./src --language python --output refactoring_plan.json
```

#### List Code Smells
```bash
python -m src.cli refactor list-smells [PATH] [OPTIONS]
```

Options:
- `--language`: Programming language filter
- `--type`: Filter by smell type
- `--severity`: Filter by severity (critical, high, medium, low)
- `--format`: Output format (text, json)

Example:
```bash
python -m src.cli refactor list-smells ./src --type LONG_METHOD --severity high
```

#### Execute Refactoring Plan
```bash
python -m src.cli refactor execute PLAN_FILE [OPTIONS]
```

Options:
- `--auto`: Execute without confirmation prompts
- `--format`: Output format (text, json)

Example:
```bash
python -m src.cli refactor execute refactoring_plan.json --auto
```

#### Validate Refactoring Plan
```bash
python -m src.cli refactor validate PLAN_FILE [OPTIONS]
```

Options:
- `--format`: Output format (text, json)

Example:
```bash
python -m src.cli refactor validate refactoring_plan.json
```

### Programmatic Usage

#### Basic Analysis
```python
from src.core.refactoring import RefactoringEngine

# Create engine instance
engine = RefactoringEngine()

# Analyze code
report = engine.analyze_code('./src')

# Print detected smells
for smell in report.code_smells:
    print(f"{smell.smell_type}: {smell.description} in {smell.file_path}:{smell.line_number}")
```

#### Create and Execute Refactoring Plan
```python
from src.core.refactoring import RefactoringEngine

engine = RefactoringEngine()

# Analyze code
report = engine.analyze_code('./src')

# Create refactoring plan
plan = engine.create_refactoring_plan(report.code_smells)

# Validate plan
is_valid, issues = engine.validate_plan(plan)
if not is_valid:
    print(f"Plan validation failed: {issues}")
    exit(1)

# Execute plan (dry run first)
result = engine.execute_plan(plan, dry_run=True)
print(f"Dry run result: {result.success}")

# Execute for real
if result.success:
    result = engine.execute_plan(plan, dry_run=False)
    print(f"Refactoring completed: {len(result.applied_operations)} operations applied")
```

#### Custom Code Smell Detection
```python
from src.core.refactoring import CodeSmellDetector

detector = CodeSmellDetector()

# Detect smells in specific code
code = """
def very_long_method():
    # ... many lines of code ...
    pass
"""

smells = detector.detect_python_smells(code, 'example.py')
for smell in smells:
    print(f"Found {smell.smell_type}: {smell.description}")
```

## Configuration

The refactoring system can be configured through various parameters:

### Code Smell Thresholds
- **Long Method Threshold**: Default 20 lines
- **Large Class Threshold**: Default 10 methods
- **Cyclomatic Complexity Threshold**: Default 10
- **Parameter Count Threshold**: Default 5

### Safety Settings
- **Backup Creation**: Automatically enabled
- **Dry Run Mode**: Available for testing
- **Validation Checks**: Always performed before execution

## Output Formats

### Text Format
Human-readable output with colored formatting (when supported):
```
Code Smells Found:
==================

[HIGH] Long Method in src/example.py:15
  Description: Method 'process_data' is too long (45 lines)
  Suggestion: Break method into smaller functions

[MEDIUM] Large Class in src/manager.py:1
  Description: Class 'DataManager' has too many methods (15)
  Suggestion: Split class responsibilities
```

### JSON Format
Structured data for programmatic processing:
```json
{
  "code_smells": [
    {
      "smell_type": "LONG_METHOD",
      "file_path": "src/example.py",
      "line_number": 15,
      "description": "Method 'process_data' is too long (45 lines)",
      "severity": "high",
      "suggestion": "Break method into smaller functions"
    }
  ],
  "summary": {
    "total_smells": 1,
    "by_severity": {
      "critical": 0,
      "high": 1,
      "medium": 0,
      "low": 0
    }
  }
}
```

## Best Practices

1. **Start with Analysis**: Always analyze code before making changes
2. **Review Plans**: Examine refactoring plans before execution
3. **Use Dry Run**: Test refactoring operations with dry run mode
4. **Backup Important Code**: Ensure backups are created (automatic)
5. **Incremental Refactoring**: Apply refactoring in small, manageable steps
6. **Test After Refactoring**: Run tests to ensure functionality is preserved
7. **Review Changes**: Manually review all changes before committing

## Troubleshooting

### Common Issues

#### "No code smells detected"
- Check if the specified path contains supported file types
- Verify language detection is working correctly
- Adjust detection thresholds if needed

#### "Plan validation failed"
- Ensure all referenced files exist
- Check that line numbers are valid
- Verify refactoring parameters are correct

#### "Execution failed"
- Check file permissions
- Ensure backup directory is writable
- Verify syntax of target files

### Debug Mode
Enable debug logging for detailed information:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Integration

### CI/CD Integration
The refactoring system can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
name: Code Quality Check
on: [push, pull_request]

jobs:
  refactoring-analysis:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Analyze Code
        run: |
          python -m src.cli refactor analyze ./src --format json --output analysis.json
      - name: Upload Analysis
        uses: actions/upload-artifact@v2
        with:
          name: refactoring-analysis
          path: analysis.json
```

### IDE Integration
The system can be integrated with various IDEs through plugins or external tools.

## Contributing

To extend the refactoring system:

1. **Add New Code Smells**: Extend the `CodeSmellDetector` class
2. **Support New Languages**: Add language-specific detection methods
3. **Implement New Refactoring Types**: Extend the `RefactoringEngine` class
4. **Improve Detection Accuracy**: Enhance existing detection algorithms

### Adding a New Code Smell
```python
def detect_custom_smell(self, code: str, file_path: str) -> List[CodeSmell]:
    """Detect custom code smell."""
    smells = []
    # Implementation here
    return smells
```

### Adding Language Support
```python
def detect_new_language_smells(self, code: str, file_path: str) -> List[CodeSmell]:
    """Detect smells in new programming language."""
    smells = []
    # Language-specific detection logic
    return smells
```

## License

This refactoring system is part of the Agent project and follows the same licensing terms.