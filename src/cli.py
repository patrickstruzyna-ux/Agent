import click
import os
import uuid
from typing import Optional
import click

from .setup import create_agent_with_session
from .core.interfaces import CodeGenerationRequest, ProjectType, Language
from .codegenerator import generate_code, review_code
from .i18n import _, set_language, set_language_persistent, get_current_language, get_available_languages
from .core.progress_reporter import get_progress_manager, create_operation, OperationContext
from .core.structured_logging import get_logger, setup_logging, LoggingConfig
from .core.debugging_assistant import DebuggingAssistant
from .cli.refactor import RefactoringCLI

# Global agent instance
_agent = None

@click.group()
@click.option('--project-path', default=None, help='Path to project directory')
@click.option('--session-id', default=None, help='Session ID for context tracking')
@click.option('--language', '--lang', default=None, help='Set interface language (en/de)')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging with progress reporting')
@click.pass_context
def cli(ctx, project_path, session_id, language, verbose):
    """CodeMaster CLI for project management with context understanding."""
    global _agent
    
    # Set language if provided
    if language:
        if not set_language_persistent(language):
            available = ', '.join(get_available_languages())
            click.echo(_('invalid_language', language=language, available=available))
            return
    
    # Setup logging and progress reporting
    if verbose:
        config = LoggingConfig(
            console_output=True,
            show_progress=True,
            colored_output=True
        )
        setup_logging(config)
    
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    # Use current directory if no project path specified
    if not project_path:
        project_path = os.getcwd()
    
    # Generate session ID if not provided
    if not session_id:
        session_id = str(uuid.uuid4())
    
    # Initialize progress manager and logger
    progress_manager = get_progress_manager()
    logger = get_logger('cli', progress_manager)
    ctx.obj['progress_manager'] = progress_manager
    ctx.obj['logger'] = logger
    
    # Initialize agent with context
    with OperationContext(progress_manager, 'cli_init') as operation:
        operation.update(1, 'Initializing CodeMaster CLI')
        try:
            logger.info(f"Initializing CodeMaster with session {session_id}")
            _agent = create_agent_with_session(session_id, project_path)
            ctx.obj['agent'] = _agent
            ctx.obj['session_id'] = session_id
            operation.complete(f"Initialized with session {session_id}")
            click.echo(_('initialized_with_session', session_id=session_id))
        except Exception as e:
            operation.fail(f"Failed to initialize agent: {str(e)}")
            logger.error(f"Failed to initialize agent: {str(e)}")
            click.echo(_('failed_to_initialize_agent', error=str(e)))
            click.echo(_('fallback_to_basic'))
            ctx.obj['agent'] = None

@cli.command()
@click.argument('prompt')
@click.option('--language', default='python', help='Programming language')
@click.option('--project-type', default='library', help='Project type')
@click.pass_context
def generate(ctx, prompt, language, project_type):
    """Generates code based on a given prompt with context awareness."""
    agent = ctx.obj.get('agent')
    progress_manager = ctx.obj.get('progress_manager', get_progress_manager())
    logger = ctx.obj.get('logger', get_logger('cli.generate', progress_manager))
    
    with OperationContext(progress_manager, 'code_generation') as operation:
        operation.update(1, f'Generating {language} code')
        if agent and agent.context_manager:
            # Use context-aware generation
            try:
                logger.info(f"Starting code generation for prompt: {prompt[:50]}...")
                operation.update(1, "Mapping language and project type")
                
                # Map string values to enums
                lang_enum = Language.PYTHON  # Default
                if language.lower() == 'javascript':
                    lang_enum = Language.JAVASCRIPT
                elif language.lower() == 'typescript':
                    lang_enum = Language.TYPESCRIPT
                elif language.lower() == 'java':
                    lang_enum = Language.JAVA
                elif language.lower() == 'csharp':
                    lang_enum = Language.CSHARP
                elif language.lower() == 'go':
                    lang_enum = Language.GO
                elif language.lower() == 'rust':
                    lang_enum = Language.RUST
                
                proj_type_enum = ProjectType.PYTHON_APP  # Default
                if project_type.lower() == 'web_app':
                    proj_type_enum = ProjectType.WEB_APP
                elif project_type.lower() == 'desktop_app':
                    proj_type_enum = ProjectType.DESKTOP_APP
                elif project_type.lower() == 'mobile_app':
                    proj_type_enum = ProjectType.MOBILE_APP
                elif project_type.lower() == 'api':
                    proj_type_enum = ProjectType.WEB_APP
                elif project_type.lower() == 'cli':
                    proj_type_enum = ProjectType.PYTHON_APP
                
                operation.update(2, "Creating generation request")
                request = CodeGenerationRequest(
                    prompt=prompt,
                    language=lang_enum,
                    project_type=proj_type_enum,
                    context={}
                )
                
                operation.update(3, "Generating code with AI")
                logger.info("Sending request to code generator")
                result = agent.generate_code(request)
                
                if result.success:
                    operation.update(4, f"Generated {len(result.files) if result.files else 1} files")
                    logger.info(f"Code generation successful. Generated {len(result.files) if result.files else 1} files.")
                    operation.complete("Code generation completed successfully")
                    
                    click.echo(_('generated_code_successfully'))
                    if result.files:
                        for file_path, content in result.files.items():
                            click.echo(f"\n--- {file_path} ---")
                            click.echo(content)
                    else:
                        click.echo(result.code)
                else:
                    operation.fail(f"Code generation failed: {result.error_message}")
                    logger.error(f"Code generation failed: {result.error_message}")
                    click.echo(_('code_generation_failed', error_message=result.error_message))
                    
            except Exception as e:
                operation.fail(f"Context-aware generation error: {str(e)}")
                logger.error(f"Context-aware generation failed: {str(e)}")
                click.echo(_('error_context_aware_generation', error=str(e)))
                click.echo(_('fallback_to_basic_generation'))
                
                # Fallback with progress reporting
                operation.update(3, "Falling back to basic generation")
                logger.info("Attempting basic code generation")
                generated_code = generate_code(prompt)
                operation.complete("Basic code generation completed")
                click.echo(_('generated_code', code=generated_code))
        else:
            # Fall back to basic generation
            operation.update(1, "Using basic generation (no agent available)")
            logger.info("No agent available, using basic generation")
            generated_code = generate_code(prompt)
            operation.complete("Basic code generation completed")
            click.echo(_('generated_code', code=generated_code))

@cli.command()
@click.argument('file_path')
@click.pass_context
def review(ctx, file_path):
    """Reviews a specified code file."""
    agent = ctx.obj.get('agent')
    progress_manager = ctx.obj.get('progress_manager', get_progress_manager())
    logger = ctx.obj.get('logger', get_logger('cli.review', progress_manager))
    
    with OperationContext(progress_manager, 'code_review') as operation:
        operation.update(1, f'Reviewing {file_path}')
        if agent and agent.context_manager:
            # Add file review to conversation history
            try:
                logger.info(f"Starting code review for file: {file_path}")
                operation.update(1, "Reading file content")
                
                operation.update(2, "Analyzing code quality")
                review_result = review_code(file_path)
                
                operation.update(3, "Adding to conversation history")
                agent.context_manager.add_conversation_entry(
                    f"review {file_path}",
                    f"File reviewed: {file_path}",
                    {'file_review': {'path': file_path, 'result': review_result}}
                )
                
                operation.complete(f"Code review completed for {file_path}")
                logger.info(f"Code review completed successfully for {file_path}")
                click.echo(review_result)
                
            except Exception as e:
                operation.fail(f"Context-aware review failed: {str(e)}")
                logger.error(f"Context-aware review failed: {str(e)}")
                click.echo(_('error_context_aware_review', error=str(e)))
                
                # Fallback to basic review
                operation.update(2, "Falling back to basic review")
                logger.info("Attempting basic code review")
                review_result = review_code(file_path)
                operation.complete("Basic code review completed")
                click.echo(review_result)
        else:
            # Fall back to basic review
            operation.update(1, "Using basic review (no agent available)")
            logger.info(f"No agent available, using basic review for {file_path}")
            review_result = review_code(file_path)
            operation.complete("Basic code review completed")
            click.echo(review_result)

@cli.command()
@click.argument('action', type=click.Choice(['analyze-log', 'scan-code', 'start-session', 'end-session']))
@click.argument('target', required=False)
@click.option('--session-name', default=None, help='Name for debug session')
@click.option('--language', default='python', help='Programming language for code scanning')
@click.pass_context
def debug(ctx, action, target, session_name, language):
    """Debug assistant for analyzing errors and scanning code."""
    progress_manager = ctx.obj.get('progress_manager', get_progress_manager())
    logger = ctx.obj.get('logger', get_logger('cli.debug', progress_manager))
    
    # Initialize debugging assistant
    debug_assistant = DebuggingAssistant()
    
    with OperationContext(progress_manager, 'debug_operation') as operation:
        operation.update(1, f'Debug: {action}')
        try:
            if action == 'analyze-log':
                if not target:
                    click.echo("Error: Log file path required for analyze-log action")
                    return
                
                operation.update(1, f"Reading log file: {target}")
                logger.info(f"Analyzing log file: {target}")
                
                try:
                    with open(target, 'r', encoding='utf-8') as f:
                        log_content = f.read()
                except FileNotFoundError:
                    operation.fail(f"Log file not found: {target}")
                    click.echo(f"Error: Log file not found: {target}")
                    return
                except Exception as e:
                    operation.fail(f"Error reading log file: {str(e)}")
                    click.echo(f"Error reading log file: {str(e)}")
                    return
                
                operation.update(2, "Analyzing error patterns")
                analysis = debug_assistant.analyze_error_log(log_content)
                
                operation.complete(f"Log analysis completed for {target}")
                logger.info(f"Log analysis completed for {target}")
                
                click.echo(f"\n=== Log Analysis Results for {target} ===")
                click.echo(f"Errors found: {analysis.get('error_count', 0)}")
                click.echo(f"Warnings found: {analysis.get('warning_count', 0)}")
                
                if analysis.get('critical_errors'):
                    click.echo("\nCritical Errors:")
                    for error in analysis['critical_errors']:
                        click.echo(f"  - {error}")
                
                if analysis.get('suggestions'):
                    click.echo("\nSuggestions:")
                    for suggestion in analysis['suggestions']:
                        click.echo(f"  - {suggestion}")
            
            elif action == 'scan-code':
                if not target:
                    click.echo("Error: Code file path required for scan-code action")
                    return
                
                operation.update(1, f"Reading code file: {target}")
                logger.info(f"Scanning code file: {target}")
                
                try:
                    with open(target, 'r', encoding='utf-8') as f:
                        code_content = f.read()
                except FileNotFoundError:
                    operation.fail(f"Code file not found: {target}")
                    click.echo(f"Error: Code file not found: {target}")
                    return
                except Exception as e:
                    operation.fail(f"Error reading code file: {str(e)}")
                    click.echo(f"Error reading code file: {str(e)}")
                    return
                
                # Map language string to enum
                lang_enum = Language.PYTHON  # Default
                if language.lower() == 'javascript':
                    lang_enum = Language.JAVASCRIPT
                elif language.lower() == 'typescript':
                    lang_enum = Language.TYPESCRIPT
                elif language.lower() == 'java':
                    lang_enum = Language.JAVA
                elif language.lower() == 'csharp':
                    lang_enum = Language.CSHARP
                elif language.lower() == 'go':
                    lang_enum = Language.GO
                elif language.lower() == 'rust':
                    lang_enum = Language.RUST
                
                operation.update(2, "Scanning for potential bugs")
                bugs = debug_assistant.scan_code_for_bugs(code_content, lang_enum, target)
                
                operation.complete(f"Code scan completed for {target}")
                logger.info(f"Code scan completed for {target}")
                
                click.echo(f"\n=== Code Scan Results for {target} ===")
                click.echo(f"Issues found: {len(bugs)}")
                
                for i, bug in enumerate(bugs, 1):
                    click.echo(f"\n{i}. {bug.get('title', 'Unknown Issue')}")
                    click.echo(f"   Severity: {bug.get('severity', 'Unknown')}")
                    click.echo(f"   Category: {bug.get('category', 'Unknown')}")
                    click.echo(f"   Line: {bug.get('line_number', 'Unknown')}")
                    click.echo(f"   Description: {bug.get('description', 'No description')}")
                    
                    if bug.get('suggestions'):
                        click.echo("   Suggestions:")
                        for suggestion in bug['suggestions']:
                            click.echo(f"     - {suggestion}")
            
            elif action == 'start-session':
                if not session_name:
                    session_name = f"debug_session_{uuid.uuid4().hex[:8]}"
                
                operation.update(1, f"Starting debug session: {session_name}")
                logger.info(f"Starting debug session: {session_name}")
                
                session_id = debug_assistant.start_debug_session(session_name)
                
                operation.complete(f"Debug session started: {session_id}")
                logger.info(f"Debug session started: {session_id}")
                
                click.echo(f"Debug session started: {session_id}")
                click.echo(f"Session name: {session_name}")
                
                # Store session ID in context for future use
                ctx.obj['debug_session_id'] = session_id
            
            elif action == 'end-session':
                session_id = target or ctx.obj.get('debug_session_id')
                if not session_id:
                    click.echo("Error: No debug session ID provided or found in context")
                    return
                
                operation.update(1, f"Ending debug session: {session_id}")
                logger.info(f"Ending debug session: {session_id}")
                
                summary = debug_assistant.end_debug_session(session_id)
                
                operation.complete(f"Debug session ended: {session_id}")
                logger.info(f"Debug session ended: {session_id}")
                
                click.echo(f"\n=== Debug Session Summary ===")
                click.echo(f"Session ID: {session_id}")
                click.echo(f"Duration: {summary.get('duration', 'Unknown')}")
                click.echo(f"Issues analyzed: {summary.get('issues_count', 0)}")
                click.echo(f"Fixes suggested: {summary.get('fixes_count', 0)}")
                
                # Clear session ID from context
                if 'debug_session_id' in ctx.obj:
                    del ctx.obj['debug_session_id']
        
        except Exception as e:
            operation.fail(f"Debug operation failed: {str(e)}")
            logger.error(f"Debug operation failed: {str(e)}")
            click.echo(f"Error during debug operation: {str(e)}")


@cli.command()
@click.pass_context
def context(ctx):
    """Show current session context and conversation history."""
    agent = ctx.obj.get('agent')
    
    if not agent or not agent.context_manager:
        click.echo(_('context_not_available'))
        return
    
    session_context = agent.get_session_context()
    conversation_history = agent.get_conversation_history(limit=10)
    
    click.echo(_('session_id', session_id=ctx.obj.get('session_id')))
    click.echo(f"\n{_('session_context')}")
    for key, value in session_context.items():
        click.echo(f"  {key}: {value}")
    
    click.echo(f"\n{_('recent_conversation_history')}")
    for i, entry in enumerate(conversation_history[-5:], 1):
        click.echo(f"  {i}. {entry.get('user_input', 'N/A')} -> {entry.get('assistant_response', 'N/A')}")

@cli.group()
@click.pass_context
def refactor(ctx):
    """Code refactoring tools for improving code quality."""
    pass

@refactor.command('analyze')
@click.argument('path', default='.')
@click.option('--language', choices=['python', 'javascript', 'java', 'csharp'], help='Programming language')
@click.option('--output', '-o', help='Output file for refactoring plan (JSON format)')
@click.option('--format', choices=['text', 'json'], default='text', help='Output format')
@click.pass_context
def refactor_analyze(ctx, path, language, output, format):
    """Analyze code and create refactoring plan."""
    refactoring_cli = RefactoringCLI()
    
    # Create a mock args object
    class Args:
        def __init__(self):
            self.path = path
            self.language = language
            self.output = output
            self.format = format
    
    args = Args()
    result = refactoring_cli.analyze(args)
    if result != 0:
        ctx.exit(result)

@refactor.command('list-smells')
@click.argument('path', default='.')
@click.option('--language', choices=['python', 'javascript', 'java', 'csharp'], help='Programming language')
@click.option('--type', help='Filter by smell type')
@click.option('--severity', choices=['critical', 'high', 'medium', 'low'], help='Filter by severity')
@click.option('--format', choices=['text', 'json'], default='text', help='Output format')
@click.pass_context
def refactor_list_smells(ctx, path, language, type, severity, format):
    """List detected code smells."""
    refactoring_cli = RefactoringCLI()
    
    # Create a mock args object
    class Args:
        def __init__(self):
            self.path = path
            self.language = language
            self.type = type
            self.severity = severity
            self.format = format
    
    args = Args()
    result = refactoring_cli.list_smells(args)
    if result != 0:
        ctx.exit(result)

@refactor.command('execute')
@click.argument('plan')
@click.option('--auto', is_flag=True, help='Execute without confirmation prompts')
@click.option('--format', choices=['text', 'json'], default='text', help='Output format')
@click.pass_context
def refactor_execute(ctx, plan, auto, format):
    """Execute a refactoring plan."""
    refactoring_cli = RefactoringCLI()
    
    # Create a mock args object
    class Args:
        def __init__(self):
            self.plan = plan
            self.auto = auto
            self.format = format
    
    args = Args()
    result = refactoring_cli.execute(args)
    if result != 0:
        ctx.exit(result)

@refactor.command('validate')
@click.argument('plan')
@click.option('--format', choices=['text', 'json'], default='text', help='Output format')
@click.pass_context
def refactor_validate(ctx, plan, format):
    """Validate a refactoring plan."""
    refactoring_cli = RefactoringCLI()
    
    # Create a mock args object
    class Args:
        def __init__(self):
            self.plan = plan
            self.format = format
    
    args = Args()
    result = refactoring_cli.validate_plan(args)
    if result != 0:
        ctx.exit(result)

@cli.command()
@click.argument('lang', required=False)
@click.pass_context
def language(ctx, lang):
    """Set or show the current interface language."""
    if lang:
        # Set language persistently
        if set_language_persistent(lang):
            click.echo(_('language_set_to', language=lang))
        else:
            available = ', '.join(get_available_languages())
            click.echo(_('invalid_language', language=lang, available=available))
    else:
        # Show current language and available languages
        current = get_current_language()
        available = ', '.join(get_available_languages())
        click.echo(_('current_language', language=current))
        click.echo(_('available_languages', languages=available))

if __name__ == '__main__':
    cli()