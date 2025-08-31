"""Core agent implementation for CodeMaster."""

import logging
from typing import Optional, Dict, Any, List
from pathlib import Path

from .interfaces import (
    ICodeGenerator, IProjectAnalyzer, ICodeExecutor, 
    IFileSystemManager, IToolIntegrator, IEventBus, IConfigurationManager,
    IContextManager, CodeGenerationRequest, CodeGenerationResult, ProjectInfo, AnalysisResult
)
from .container import ServiceLocator, IServiceContainer
from .preference_learning import PreferenceLearningSystem
from .events import EventBus, EventTypes
from .config import ConfigurationManager


class CodeMasterAgent:
    """Main agent class that orchestrates all components."""
    
    def __init__(self, container: Optional[IServiceContainer] = None, config_file: Optional[str] = None):
        self._logger = logging.getLogger(__name__)
        self._initialized = False
        
        # Initialize core components
        self._setup_logging()
        self._setup_container(container)
        self._setup_configuration(config_file)
        self._setup_event_system()
        
        # Component references (will be injected)
        self._code_generator: Optional[ICodeGenerator] = None
        self._project_analyzer: Optional[IProjectAnalyzer] = None
        self._code_executor: Optional[ICodeExecutor] = None
        self._file_manager: Optional[IFileSystemManager] = None
        self._tool_integrator: Optional[IToolIntegrator] = None
        self._context_manager: Optional[IContextManager] = None
        self._preference_system: Optional[PreferenceLearningSystem] = None
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _setup_container(self, container: Optional[IServiceContainer] = None) -> None:
        """Setup dependency injection container."""
        if container:
            self._container = container
        else:
            self._container = ServiceLocator.get_container()
    
    def _setup_configuration(self, config_file: Optional[str]) -> None:
        """Setup configuration management."""
        self._config = ConfigurationManager(config_file)
        self._container.register_instance(IConfigurationManager, self._config)
        
        # Update logging level from config
        log_level = self._config.get_config("log_level", "INFO")
        logging.getLogger().setLevel(getattr(logging, log_level.upper()))
    
    def _setup_event_system(self) -> None:
        """Setup event bus and register for system events."""
        self._event_bus = EventBus()
        self._container.register_instance(IEventBus, self._event_bus)
        
        # Subscribe to system events
        self._event_bus.subscribe(EventTypes.SYSTEM_SHUTDOWN, self._on_shutdown)
    
    def initialize(self) -> None:
        """Initialize the agent and all components."""
        if self._initialized:
            self._logger.warning("Agent already initialized")
            return
        
        try:
            self._logger.info("Initializing CodeMaster Agent...")
            
            # Validate configuration
            if not self._config.validate_config():
                raise RuntimeError("Invalid configuration")
            
            # Resolve components from container
            self._resolve_components()
            
            # Create necessary directories
            self._create_directories()
            
            # Initialize preference learning system
            self._initialize_preference_system()
            
            # Publish initialization event
            self._event_bus.publish(EventTypes.SYSTEM_INITIALIZED, {
                "agent_version": self._config.get_config("version"),
                "components_loaded": self._get_loaded_components()
            })
            
            self._initialized = True
            self._logger.info("CodeMaster Agent initialized successfully")
            
        except Exception as e:
            self._logger.error(f"Failed to initialize agent: {e}")
            raise
    
    def _resolve_components(self) -> None:
        """Resolve components from the container."""
        try:
            if self._container.is_registered(ICodeGenerator):
                self._code_generator = self._container.resolve(ICodeGenerator)
            
            if self._container.is_registered(IProjectAnalyzer):
                self._project_analyzer = self._container.resolve(IProjectAnalyzer)
            
            if self._container.is_registered(ICodeExecutor):
                self._code_executor = self._container.resolve(ICodeExecutor)
            
            if self._container.is_registered(IFileSystemManager):
                self._file_manager = self._container.resolve(IFileSystemManager)
            
            if self._container.is_registered(IToolIntegrator):
                self._tool_integrator = self._container.resolve(IToolIntegrator)
            
            if self._container.is_registered(IContextManager):
                self._context_manager = self._container.resolve(IContextManager)
                
        except Exception as e:
            self._logger.warning(f"Some components could not be resolved: {e}")
    
    def _initialize_preference_system(self) -> None:
        """Initialize the preference learning system."""
        try:
            # Create preference storage directory
            preference_dir = Path(self._config.get_config("general.data_directory", "data")) / "preferences"
            preference_dir.mkdir(parents=True, exist_ok=True)
            
            # Initialize preference learning system
            self._preference_system = PreferenceLearningSystem(
                storage_dir=str(preference_dir),
                config_manager=self._config
            )
            
            self._logger.info("Preference learning system initialized")
            
        except Exception as e:
            self._logger.warning(f"Failed to initialize preference learning system: {e}")
    
    def _create_directories(self) -> None:
        """Create necessary directories."""
        directories = [
            self._config.get_config("code_generation.output_directory"),
            self._config.get_config("file_system.backup_directory"),
            self._config.get_config("code_execution.temp_directory")
        ]
        
        for directory in directories:
            if directory:
                Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _get_loaded_components(self) -> List[str]:
        """Get list of successfully loaded components."""
        components = []
        if self._code_generator:
            components.append("CodeGenerator")
        if self._project_analyzer:
            components.append("ProjectAnalyzer")
        if self._code_executor:
            components.append("CodeExecutor")
        if self._file_manager:
            components.append("FileSystemManager")
        if self._tool_integrator:
            components.append("ToolIntegrator")
        if self._context_manager:
            components.append("ContextManager")
        if self._preference_system:
            components.append("PreferenceLearningSystem")
        return components
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate code based on the request."""
        if not self._initialized:
            raise RuntimeError("Agent not initialized")
        
        if not self._code_generator:
            raise RuntimeError("Code generator not available")
        
        self._logger.info(f"Generating code for prompt: {request.prompt[:50]}...")
        
        # Apply learned preferences to the request
        if self._preference_system:
            request = self._preference_system.apply_preferences_to_request(request)
        
        # Get relevant context if context manager is available
        context_used = {}
        if self._context_manager:
            context_used = self._context_manager.get_relevant_context(request.prompt)
            # Resolve any contextual references in the prompt
            resolved_prompt = self._context_manager.resolve_references(request.prompt)
            request.prompt = resolved_prompt
        
        try:
            result = self._code_generator.generate_code(request)
            
            # Learn preferences from generated code
            if self._preference_system and result.success:
                self._learn_from_generated_code(result, request)
            
            # Save generated files if file manager is available
            if self._file_manager and result.success:
                self._save_generated_files(result)
            
            # Add to conversation history if context manager is available
            if self._context_manager:
                response_summary = f"Generated {len(result.files)} files" if result.success else f"Failed: {result.error_message}"
                self._context_manager.add_conversation_entry(
                    request.prompt,
                    response_summary,
                    context_used
                )
            
            return result
            
        except Exception as e:
            self._logger.error(f"Code generation failed: {e}")
            error_result = CodeGenerationResult(
                code="",
                files={},
                metadata={},
                success=False,
                error_message=str(e)
            )
            
            # Add failed attempt to conversation history
            if self._context_manager:
                self._context_manager.add_conversation_entry(
                    request.prompt,
                    f"Code generation failed: {str(e)}",
                    context_used
                )
            
            return error_result
    
    def analyze_project(self, project_path: str) -> AnalysisResult:
        """Analyze a project."""
        if not self._initialized:
            raise RuntimeError("Agent not initialized")
        
        if not self._project_analyzer:
            raise RuntimeError("Project analyzer not available")
        
        self._logger.info(f"Analyzing project: {project_path}")
        
        try:
            result = self._project_analyzer.analyze_project(project_path)
            
            # Update project context if context manager is available
            if self._context_manager and result.success:
                self._context_manager.update_project_context(project_path, result.project_info)
                
                # Add to conversation history
                self._context_manager.add_conversation_entry(
                    f"analyze project {project_path}",
                    f"Project analyzed: {result.project_info.name} ({result.project_info.project_type.value})",
                    {'project_analysis': result.__dict__}
                )
            
            return result
        except Exception as e:
            self._logger.error(f"Project analysis failed: {e}")
            raise
    
    def scan_projects(self, directory_path: str) -> List[ProjectInfo]:
        """Scan directory for projects."""
        if not self._initialized:
            raise RuntimeError("Agent not initialized")
        
        if not self._project_analyzer:
            raise RuntimeError("Project analyzer not available")
        
        self._logger.info(f"Scanning directory: {directory_path}")
        
        try:
            return self._project_analyzer.scan_directory(directory_path)
        except Exception as e:
            self._logger.error(f"Directory scan failed: {e}")
            raise
    
    def execute_code(self, code: str, language: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute code safely."""
        if not self._initialized:
            raise RuntimeError("Agent not initialized")
        
        if not self._code_executor:
            raise RuntimeError("Code executor not available")
        
        self._logger.info(f"Executing {language} code")
        
        try:
            from .interfaces import Language
            lang_enum = Language(language.lower())
            return self._code_executor.execute_code(code, lang_enum, context)
        except Exception as e:
            self._logger.error(f"Code execution failed: {e}")
            raise
    
    def _learn_from_generated_code(self, result: CodeGenerationResult, request: CodeGenerationRequest) -> None:
        """Learn preferences from generated code."""
        if not self._preference_system:
            return
        
        try:
            # Extract preferences from each generated file
            for filename, content in result.files.items():
                # Determine language from file extension or request
                language = request.language
                if not language:
                    # Try to infer from filename
                    ext = Path(filename).suffix.lower()
                    language_map = {
                        '.py': 'python',
                        '.js': 'javascript',
                        '.ts': 'typescript',
                        '.java': 'java',
                        '.cs': 'csharp',
                        '.cpp': 'cpp',
                        '.c': 'c',
                        '.go': 'go',
                        '.rs': 'rust',
                        '.php': 'php',
                        '.rb': 'ruby'
                    }
                    language_str = language_map.get(ext, 'unknown')
                    if language_str != 'unknown':
                        from .interfaces import Language
                        try:
                            language = Language(language_str)
                        except ValueError:
                            continue
                    else:
                        continue
                
                # Create context for learning
                learning_context = {
                    'filename': filename,
                    'request_prompt': request.prompt[:100],  # First 100 chars
                    'generation_timestamp': result.metadata.get('timestamp', ''),
                    'project_type': request.project_type.value if request.project_type else 'unknown'
                }
                
                # Extract and learn preferences
                preferences = self._preference_system.extract_preferences_from_code(
                    content, language, learning_context
                )
                
                # Store the extracted preferences
                for preference in preferences:
                    self._preference_system._add_preference(preference)
                
                self._logger.debug(f"Learned {len(preferences)} preferences from {filename}")
                
        except Exception as e:
            self._logger.warning(f"Failed to learn from generated code: {e}")
    
    def _save_generated_files(self, result: CodeGenerationResult) -> None:
        """Save generated files to disk."""
        if not self._file_manager:
            return
        
        output_dir = self._config.get_config("code_generation.output_directory")
        
        for filename, content in result.files.items():
            file_path = Path(output_dir) / filename
            try:
                # Ensure directory exists
                file_path.parent.mkdir(parents=True, exist_ok=True)
                self._file_manager.create_file(str(file_path), content)
                self._logger.info(f"Saved generated file: {file_path}")
            except Exception as e:
                self._logger.error(f"Failed to save file {file_path}: {e}")
    
    def _on_shutdown(self, event) -> None:
        """Handle system shutdown event."""
        self._logger.info("Agent shutting down...")
        self._initialized = False
    
    def shutdown(self) -> None:
        """Gracefully shutdown the agent."""
        self._logger.info("Shutting down CodeMaster Agent...")
        
        # Save context before shutdown
        if self._context_manager:
            try:
                self._context_manager.save_context()
                self._logger.info("Context saved successfully")
            except Exception as e:
                self._logger.warning(f"Failed to save context: {e}")
        
        # Publish shutdown event
        if self._event_bus:
            self._event_bus.publish("agent.shutdown", {})
        
        self._initialized = False
        self._logger.info("Agent shutdown complete")
    
    @property
    def is_initialized(self) -> bool:
        """Check if agent is initialized."""
        return self._initialized
    
    @property
    def config(self) -> IConfigurationManager:
        """Get configuration manager."""
        return self._config
    
    @property
    def event_bus(self) -> Optional[IEventBus]:
        """Get the event bus."""
        return self._event_bus
    
    @property
    def service_container(self) -> Optional[IServiceContainer]:
        """Get the service container."""
        return self._container
    
    @property
    def context_manager(self) -> Optional[IContextManager]:
        """Get the context manager."""
        return self._context_manager
    
    def initialize_session(self, session_id: str, user_preferences: Optional[Dict[str, Any]] = None) -> None:
        """Initialize a new session with context tracking."""
        if self._context_manager:
            self._context_manager.initialize_session(session_id, user_preferences or {})
            self._logger.info(f"Session {session_id} initialized with context tracking")
    
    def update_user_preferences(self, preferences: Dict[str, Any]) -> None:
        """Update user preferences in the current session."""
        if self._context_manager:
            self._context_manager.update_user_preferences(preferences)
            self._logger.info("User preferences updated")
    
    def get_session_context(self) -> Dict[str, Any]:
        """Get the current session context."""
        if self._context_manager:
            return self._context_manager.get_session_context()
        return {}
    
    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get conversation history for the current session."""
        if self._context_manager:
            return self._context_manager.get_conversation_history(limit)
        return []
    
    def learn_from_feedback(self, feedback: str, context: Optional[Dict[str, Any]] = None) -> None:
        """Learn user preferences from feedback.
        
        Args:
            feedback: User feedback text
            context: Optional context information
        """
        if self._preference_system:
            feedback_context = context or {}
            # Add session context if available
            if self._context_manager:
                session_context = self._context_manager.get_session_context()
                feedback_context.update(session_context)
            
            self._preference_system.learn_from_feedback(feedback, feedback_context)
            self._logger.info("Learned preferences from user feedback")
        else:
            self._logger.warning("Preference learning system not available")
    
    def get_user_preferences(self, category: Optional[str] = None) -> Dict[str, Any]:
        """Get current user preferences.
        
        Args:
            category: Optional category filter
            
        Returns:
            Dictionary of user preferences
        """
        if not self._preference_system:
            return {}
        
        try:
            from .preference_learning import PreferenceCategory
            cat_filter = None
            if category:
                cat_filter = PreferenceCategory(category)
            
            preferences = self._preference_system.get_preferences(cat_filter)
            
            # Convert to simple dictionary for external use
            result = {}
            for key, pref in preferences.items():
                result[key] = {
                    'value': pref.value,
                    'confidence': pref.confidence,
                    'source': pref.source.value,
                    'usage_count': pref.usage_count,
                    'last_used': pref.last_used
                }
            
            return result
            
        except Exception as e:
            self._logger.error(f"Failed to get user preferences: {e}")
            return {}
    
    def get_preference_summary(self) -> Dict[str, Any]:
        """Get a summary of learned preferences.
        
        Returns:
            Dictionary containing preference statistics
        """
        if self._preference_system:
            return self._preference_system.get_preference_summary()
        return {}
    
    def export_preferences(self, file_path: str) -> bool:
        """Export user preferences to a file.
        
        Args:
            file_path: Path to export file
            
        Returns:
            True if successful, False otherwise
        """
        if self._preference_system:
            return self._preference_system.export_preferences(file_path)
        return False
    
    def import_preferences(self, file_path: str, merge: bool = True) -> bool:
        """Import user preferences from a file.
        
        Args:
            file_path: Path to import file
            merge: Whether to merge with existing preferences
            
        Returns:
            True if successful, False otherwise
        """
        if self._preference_system:
            return self._preference_system.import_preferences(file_path, merge)
        return False
    
    def cleanup_old_preferences(self, days_old: int = 90) -> int:
        """Clean up old, low-confidence preferences.
        
        Args:
            days_old: Remove preferences older than this many days
            
        Returns:
            Number of preferences removed
        """
        if self._preference_system:
            return self._preference_system.cleanup_old_preferences(days_old)
        return 0
    
    @property
    def preference_system(self) -> Optional[PreferenceLearningSystem]:
        """Get the preference learning system."""
        return self._preference_system