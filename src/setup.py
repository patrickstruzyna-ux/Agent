"""Setup and initialization for CodeMaster Agent."""

import os
import logging
from typing import Optional

from .core.agent import CodeMasterAgent
from .core.container import ServiceContainer
from .core.config import ConfigurationManager
from .core.events import EventBus
from .core.context import ContextManager
from .core.interfaces import (
    IConfigurationManager, IEventBus, IContextManager,
    ICodeGenerator, IProjectAnalyzer, ICodeExecutor,
    IFileSystemManager, IToolIntegrator
)
from .filesystem.manager import FileSystemManager
from .tools.manager import ToolManager


def setup_agent(project_path: Optional[str] = None, config_path: Optional[str] = None) -> CodeMasterAgent:
    """Set up and initialize a CodeMaster Agent with all components.
    
    Args:
        project_path: Path to the project directory
        config_path: Path to configuration file
        
    Returns:
        Initialized CodeMasterAgent instance
    """
    # Create service container
    container = ServiceContainer()
    
    # Register core services
    _register_core_services(container, project_path, config_path)
    
    # Register component implementations
    _register_components(container)
    
    # Create and initialize agent
    agent = CodeMasterAgent(container)
    agent.initialize()
    
    return agent


def _register_core_services(container: ServiceContainer, project_path: Optional[str], config_path: Optional[str]) -> None:
    """Register core services in the container."""
    
    # Configuration Manager
    config_manager = ConfigurationManager(config_path)
    container.register_instance(IConfigurationManager, config_manager)
    
    # Event Bus
    event_bus = EventBus()
    container.register_instance(IEventBus, event_bus)
    
    # Context Manager
    context_dir = os.path.join(project_path or os.getcwd(), '.codemaster', 'context')
    context_manager = ContextManager(context_dir, config_manager)
    container.register_instance(IContextManager, context_manager)


def _register_components(container: ServiceContainer) -> None:
    """Register component implementations in the container."""
    
    # File System Manager
    try:
        from .filesystem.manager import FileSystemManager
        container.register(IFileSystemManager, FileSystemManager)
    except ImportError:
        logging.warning("FileSystemManager not available")
    
    # Tool Manager
    try:
        from .tools.manager import ToolManager
        container.register(IToolIntegrator, ToolManager)
    except ImportError:
        logging.warning("ToolManager not available")
    
    # Code Generator
    try:
        from .core.code_generator import CodeGenerator
        def create_code_generator():
            config_manager = container.resolve(IConfigurationManager)
            return CodeGenerator(config_manager.get_config())
        container.register_factory(ICodeGenerator, create_code_generator)
    except ImportError:
        logging.warning("CodeGenerator not available")
    
    # Project Analyzer
    try:
        from .core.analyzer import ProjectAnalyzer
        container.register(IProjectAnalyzer, ProjectAnalyzer)
    except ImportError:
        logging.warning("ProjectAnalyzer not available")
    
    # Code Executor
    try:
        from .core.sandbox import SandboxCodeExecutor
        # Register with factory to provide correct dependency
        def create_sandbox_executor():
            config_manager = container.resolve(IConfigurationManager)
            return SandboxCodeExecutor(config_manager)
        container.register_factory(ICodeExecutor, create_sandbox_executor)
    except ImportError:
        logging.warning("SandboxCodeExecutor not available")


def create_agent_with_session(session_id: str, project_path: Optional[str] = None, 
                             user_preferences: Optional[dict] = None) -> CodeMasterAgent:
    """Create an agent and initialize it with a session.
    
    Args:
        session_id: Unique identifier for the session
        project_path: Path to the project directory
        user_preferences: User preferences for the session
        
    Returns:
        Initialized CodeMasterAgent with session context
    """
    agent = setup_agent(project_path)
    agent.initialize_session(session_id, user_preferences)
    return agent