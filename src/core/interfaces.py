"""Core interfaces for the CodeMaster agent architecture."""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class ProjectType(Enum):
    """Supported project types."""
    WEB_APP = "web_app"
    DESKTOP_APP = "desktop_app"
    MOBILE_APP = "mobile_app"
    PYTHON_APP = "python_app"
    BLOCKCHAIN_APP = "blockchain_app"
    GAME_APP = "game_app"


class Language(Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    JAVA = "java"
    CSHARP = "csharp"
    HTML = "html"
    CSS = "css"


class TestFramework(Enum):
    """Supported test frameworks."""
    UNITTEST = "unittest"
    PYTEST = "pytest"
    JEST = "jest"
    JUNIT = "junit"


class TestType(Enum):
    """Types of tests that can be generated."""
    UNIT = "unit"
    INTEGRATION = "integration"
    FUNCTIONAL = "functional"
    PERFORMANCE = "performance"


@dataclass
class CodeGenerationRequest:
    """Request for code generation."""
    prompt: str
    project_type: Optional[ProjectType] = None
    language: Optional[Language] = None
    context: Optional[Dict[str, Any]] = None


@dataclass
class CodeGenerationResult:
    """Result of code generation."""
    code: str
    files: Dict[str, str]  # filename -> content
    metadata: Dict[str, Any]
    success: bool
    error_message: Optional[str] = None


@dataclass
class ProjectInfo:
    """Information about a project."""
    path: str
    name: str
    project_type: ProjectType
    language: Language
    dependencies: List[str]
    structure: Dict[str, Any]
    metadata: Dict[str, Any]


@dataclass
class AnalysisResult:
    """Result of project analysis."""
    project_info: ProjectInfo
    issues: List[str]
    suggestions: List[str]
    complexity_score: float
    success: bool
    error_message: Optional[str] = None


class ICodeGenerator(ABC):
    """Interface for code generation components."""
    
    @abstractmethod
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate code based on the request."""
        pass
    
    @abstractmethod
    def supports_project_type(self, project_type: ProjectType) -> bool:
        """Check if this generator supports the given project type."""
        pass
    
    @abstractmethod
    def supports_language(self, language: Language) -> bool:
        """Check if this generator supports the given language."""
        pass


class IProjectAnalyzer(ABC):
    """Interface for project analysis components."""
    
    @abstractmethod
    def analyze_project(self, project_path: str) -> AnalysisResult:
        """Analyze a project and return detailed information."""
        pass
    
    @abstractmethod
    def scan_directory(self, directory_path: str) -> List[ProjectInfo]:
        """Scan a directory for projects."""
        pass
    
    @abstractmethod
    def detect_project_type(self, project_path: str) -> Optional[ProjectType]:
        """Detect the type of project at the given path."""
        pass


class ICodeExecutor(ABC):
    """Interface for code execution components."""
    
    @abstractmethod
    def execute_code(self, code: str, language: Language, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute code in a safe environment."""
        pass
    
    @abstractmethod
    def test_code(self, code: str, tests: str, language: Language) -> Dict[str, Any]:
        """Run tests against code."""
        pass
    
    @abstractmethod
    def validate_syntax(self, code: str, language: Language) -> bool:
        """Validate code syntax."""
        pass


class IFileSystemManager(ABC):
    """Interface for file system operations."""
    
    @abstractmethod
    def create_file(self, file_path: str, content: str) -> bool:
        """Create a file with the given content."""
        pass
    
    @abstractmethod
    def read_file(self, file_path: str) -> Optional[str]:
        """Read content from a file."""
        pass
    
    @abstractmethod
    def update_file(self, file_path: str, content: str) -> bool:
        """Update a file with new content."""
        pass
    
    @abstractmethod
    def delete_file(self, file_path: str) -> bool:
        """Delete a file."""
        pass
    
    @abstractmethod
    def create_directory(self, directory_path: str) -> bool:
        """Create a directory structure."""
        pass
    
    @abstractmethod
    def list_files(self, directory_path: str, pattern: Optional[str] = None) -> List[str]:
        """List files in a directory."""
        pass


class IToolIntegrator(ABC):
    """Interface for external tool integration."""
    
    @abstractmethod
    def execute_command(self, command: str, args: List[str], cwd: Optional[str] = None) -> Dict[str, Any]:
        """Execute an external command."""
        pass
    
    @abstractmethod
    def install_dependencies(self, project_path: str, dependencies: List[str]) -> bool:
        """Install project dependencies."""
        pass
    
    @abstractmethod
    def run_build(self, project_path: str) -> Dict[str, Any]:
        """Run build process for a project."""
        pass
    
    @abstractmethod
    def run_tests(self, project_path: str) -> Dict[str, Any]:
        """Run tests for a project."""
        pass


class IDebuggingAssistant(ABC):
    """Interface for debugging assistance components."""
    
    @abstractmethod
    def analyze_error_log(self, log_content: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Analyze error logs and provide insights."""
        pass
    
    @abstractmethod
    def scan_code_for_bugs(self, code: str, language: Language, file_path: Optional[str] = None) -> List[Dict[str, Any]]:
        """Scan code for potential bugs and issues."""
        pass
    
    @abstractmethod
    def generate_fix_suggestions(self, bug_report: Dict[str, Any], code_context: Optional[str] = None) -> List[str]:
        """Generate fix suggestions for identified bugs."""
        pass
    
    @abstractmethod
    def start_debug_session(self, session_name: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Start a new debugging session."""
        pass
    
    @abstractmethod
    def add_debug_info(self, session_id: str, info_type: str, content: str) -> None:
        """Add debugging information to a session."""
        pass
    
    @abstractmethod
    def get_debug_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get debugging session information."""
        pass
    
    @abstractmethod
    def end_debug_session(self, session_id: str) -> Dict[str, Any]:
        """End a debugging session and return summary."""
        pass


class IEventBus(ABC):
    """Interface for event communication between components."""
    
    @abstractmethod
    def subscribe(self, event_type: str, handler: callable) -> None:
        """Subscribe to an event type."""
        pass
    
    @abstractmethod
    def unsubscribe(self, event_type: str, handler: callable) -> None:
        """Unsubscribe from an event type."""
        pass
    
    @abstractmethod
    def publish(self, event_type: str, data: Any) -> None:
        """Publish an event."""
        pass


class IConfigurationManager(ABC):
    """Interface for configuration management."""
    
    @abstractmethod
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        pass
    
    @abstractmethod
    def set_config(self, key: str, value: Any) -> None:
        """Set a configuration value."""
        pass
    
    @abstractmethod
    def load_config(self, config_path: str) -> None:
        """Load configuration from a file."""
        pass
    
    @abstractmethod
    def save_config(self, config_path: str) -> None:
        """Save configuration to a file."""
        pass


@dataclass
class ConversationEntry:
    """Single entry in conversation history."""
    timestamp: str
    user_input: str
    agent_response: str
    context_used: Dict[str, Any]
    metadata: Dict[str, Any]


@dataclass
class ProjectContext:
    """Context information about a project."""
    project_path: str
    project_info: Optional[ProjectInfo]
    recent_files: List[str]
    current_task: Optional[str]
    preferences: Dict[str, Any]
    metadata: Dict[str, Any]


@dataclass
class SessionContext:
    """Context for the current session."""
    session_id: str
    start_time: str
    conversation_history: List[ConversationEntry]
    current_project: Optional[ProjectContext]
    global_preferences: Dict[str, Any]
    active_references: Dict[str, Any]


class IContextManager(ABC):
    """Interface for context understanding and management."""
    
    @abstractmethod
    def initialize_session(self, session_id: str) -> SessionContext:
        """Initialize a new session context."""
        pass
    
    @abstractmethod
    def update_project_context(self, project_path: str, project_info: Optional[ProjectInfo] = None) -> None:
        """Update the current project context."""
        pass
    
    @abstractmethod
    def add_conversation_entry(self, user_input: str, agent_response: str, context_used: Dict[str, Any]) -> None:
        """Add a new conversation entry to history."""
        pass
    
    @abstractmethod
    def get_relevant_context(self, query: str, max_entries: int = 5) -> Dict[str, Any]:
        """Get relevant context for a given query."""
        pass
    
    @abstractmethod
    def resolve_references(self, text: str) -> str:
        """Resolve contextual references in text (e.g., 'that file', 'the previous function')."""
        pass
    
    @abstractmethod
    def update_preferences(self, preferences: Dict[str, Any], scope: str = "session") -> None:
        """Update user preferences (session or global scope)."""
        pass
    
    @abstractmethod
    def get_session_context(self) -> SessionContext:
        """Get the current session context."""
        pass
    
    @abstractmethod
    def persist_context(self) -> bool:
        """Persist context to storage."""
        pass
    
    @abstractmethod
    def load_context(self, session_id: str) -> Optional[SessionContext]:
        """Load context from storage."""
        pass
    
    @abstractmethod
    def prune_context(self, max_entries: int = 100) -> None:
        """Prune old context entries to maintain performance."""
        pass