"""Core architecture components for CodeMaster."""

from .agent import CodeMasterAgent
from .interfaces import (
    ICodeGenerator, IProjectAnalyzer, ICodeExecutor,
    IFileSystemManager, IToolIntegrator, IEventBus, IConfigurationManager,
    CodeGenerationRequest, CodeGenerationResult, ProjectInfo, AnalysisResult,
    ProjectType, Language
)
from .container import ServiceLocator, IServiceContainer, ServiceContainer
from .events import EventBus, EventTypes, Event, EventDecorator
from .config import ConfigurationManager
from .sandbox import SandboxCodeExecutor, SandboxEnvironment, SandboxResult, SandboxStatus
from .code_generator import CodeGenerator, TemplateEngine, CodeTemplate

__all__ = [
    # Main agent
    'CodeMasterAgent',
    
    # Interfaces
    'ICodeGenerator', 'IProjectAnalyzer', 'ICodeExecutor',
    'IFileSystemManager', 'IToolIntegrator', 'IEventBus', 'IConfigurationManager',
    
    # Data classes
    'CodeGenerationRequest', 'CodeGenerationResult', 'ProjectInfo', 'AnalysisResult',
    'ProjectType', 'Language',
    
    # Container
    'ServiceLocator', 'IServiceContainer', 'ServiceContainer',
    
    # Events
    'EventBus', 'EventTypes', 'Event', 'EventDecorator',
    
    # Sandbox
    'SandboxCodeExecutor', 'SandboxEnvironment', 'SandboxResult', 'SandboxStatus',
    
    # Configuration
    'ConfigurationManager',
    
    # Code Generation
    'CodeGenerator', 'TemplateEngine', 'CodeTemplate'
]