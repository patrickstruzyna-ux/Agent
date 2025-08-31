"""Specific integrations for common development tools."""

import logging
import os
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Union, Any, Tuple
from enum import Enum

from .executor import ToolExecutor, ToolResult, ToolError
from .discovery import ToolDiscovery


class IntegrationStatus(Enum):
    """Status of tool integration."""
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"
    ERROR = "error"


@dataclass
class IntegrationResult:
    """Result of tool integration operation."""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    tool_result: Optional[ToolResult] = None


class BaseIntegration(ABC):
    """Base class for tool integrations."""
    
    def __init__(self, executor: ToolExecutor, discovery: ToolDiscovery):
        self._executor = executor
        self._discovery = discovery
        self._logger = logging.getLogger(self.__class__.__name__)
        self._tool_name = self.get_tool_name()
        self._status = IntegrationStatus.UNAVAILABLE
        self._tool_path: Optional[str] = None
        
        self._initialize()
    
    @abstractmethod
    def get_tool_name(self) -> str:
        """Get the primary tool name for this integration."""
        pass
    
    def _initialize(self) -> None:
        """Initialize the integration."""
        try:
            self._tool_path = self._discovery.get_tool_path(self._tool_name)
            if self._tool_path:
                self._status = IntegrationStatus.AVAILABLE
                self._logger.info(f"{self._tool_name} integration initialized: {self._tool_path}")
            else:
                self._status = IntegrationStatus.UNAVAILABLE
                self._logger.warning(f"{self._tool_name} not found")
        except Exception as e:
            self._status = IntegrationStatus.ERROR
            self._logger.error(f"Failed to initialize {self._tool_name} integration: {e}")
    
    def is_available(self) -> bool:
        """Check if the integration is available."""
        return self._status == IntegrationStatus.AVAILABLE
    
    def get_status(self) -> IntegrationStatus:
        """Get the integration status."""
        return self._status
    
    def get_tool_path(self) -> Optional[str]:
        """Get the tool path."""
        return self._tool_path
    
    def _execute_command(self, 
                        args: List[str], 
                        working_directory: Optional[str] = None,
                        **kwargs) -> ToolResult:
        """Execute a command using the tool."""
        if not self.is_available():
            raise ToolError(f"{self._tool_name} is not available")
        
        return self._executor.execute(
            self._tool_name,
            args,
            working_directory=working_directory,
            **kwargs
        )


class GitIntegration(BaseIntegration):
    """Git version control integration."""
    
    def get_tool_name(self) -> str:
        return "git"
    
    def clone(self, 
              repository_url: str, 
              destination: Optional[str] = None,
              branch: Optional[str] = None,
              depth: Optional[int] = None) -> IntegrationResult:
        """Clone a Git repository."""
        try:
            args = ['clone']
            
            if branch:
                args.extend(['--branch', branch])
            
            if depth:
                args.extend(['--depth', str(depth)])
            
            args.append(repository_url)
            
            if destination:
                args.append(destination)
            
            result = self._execute_command(args)
            
            return IntegrationResult(
                success=result.success,
                message=f"Repository cloned successfully" if result.success else f"Clone failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Clone operation failed: {str(e)}"
            )
    
    def status(self, working_directory: str) -> IntegrationResult:
        """Get Git status."""
        try:
            result = self._execute_command(
                ['status', '--porcelain'],
                working_directory=working_directory
            )
            
            # Parse status output
            status_data = {
                'modified': [],
                'added': [],
                'deleted': [],
                'untracked': []
            }
            
            if result.success:
                for line in result.stdout.strip().split('\n'):
                    if line:
                        status_code = line[:2]
                        file_path = line[3:]
                        
                        if status_code.startswith('M'):
                            status_data['modified'].append(file_path)
                        elif status_code.startswith('A'):
                            status_data['added'].append(file_path)
                        elif status_code.startswith('D'):
                            status_data['deleted'].append(file_path)
                        elif status_code.startswith('??'):
                            status_data['untracked'].append(file_path)
            
            return IntegrationResult(
                success=result.success,
                message="Status retrieved successfully" if result.success else f"Status failed: {result.stderr}",
                data=status_data,
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Status operation failed: {str(e)}"
            )
    
    def add(self, files: Union[str, List[str]], working_directory: str) -> IntegrationResult:
        """Add files to Git staging area."""
        try:
            if isinstance(files, str):
                files = [files]
            
            args = ['add'] + files
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Files added successfully" if result.success else f"Add failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Add operation failed: {str(e)}"
            )
    
    def commit(self, message: str, working_directory: str) -> IntegrationResult:
        """Commit changes."""
        try:
            args = ['commit', '-m', message]
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Commit successful" if result.success else f"Commit failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Commit operation failed: {str(e)}"
            )
    
    def push(self, 
             remote: str = 'origin', 
             branch: Optional[str] = None,
             working_directory: str = '.') -> IntegrationResult:
        """Push changes to remote repository."""
        try:
            args = ['push', remote]
            if branch:
                args.append(branch)
            
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Push successful" if result.success else f"Push failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Push operation failed: {str(e)}"
            )
    
    def pull(self, 
             remote: str = 'origin', 
             branch: Optional[str] = None,
             working_directory: str = '.') -> IntegrationResult:
        """Pull changes from remote repository."""
        try:
            args = ['pull', remote]
            if branch:
                args.append(branch)
            
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Pull successful" if result.success else f"Pull failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Pull operation failed: {str(e)}"
            )
    
    def get_current_branch(self, working_directory: str) -> IntegrationResult:
        """Get the current branch name."""
        try:
            result = self._execute_command(
                ['branch', '--show-current'],
                working_directory=working_directory
            )
            
            branch_name = result.stdout.strip() if result.success else None
            
            return IntegrationResult(
                success=result.success,
                message=f"Current branch: {branch_name}" if result.success else f"Failed to get branch: {result.stderr}",
                data={'branch': branch_name},
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Get branch operation failed: {str(e)}"
            )


class PackageManagerIntegration(BaseIntegration):
    """Package manager integration (supports pip, npm, yarn)."""
    
    def __init__(self, executor: ToolExecutor, discovery: ToolDiscovery, manager_type: str = 'auto'):
        self._manager_type = manager_type
        self._detected_manager: Optional[str] = None
        super().__init__(executor, discovery)
    
    def get_tool_name(self) -> str:
        if self._manager_type == 'auto':
            return self._detect_package_manager()
        return self._manager_type
    
    def _detect_package_manager(self) -> str:
        """Detect the appropriate package manager based on project files."""
        cwd = os.getcwd()
        
        # Check for package manager specific files
        if Path(cwd, 'package.json').exists():
            if Path(cwd, 'yarn.lock').exists():
                self._detected_manager = 'yarn'
                return 'yarn'
            elif Path(cwd, 'pnpm-lock.yaml').exists():
                self._detected_manager = 'pnpm'
                return 'pnpm'
            else:
                self._detected_manager = 'npm'
                return 'npm'
        
        elif Path(cwd, 'requirements.txt').exists() or Path(cwd, 'setup.py').exists() or Path(cwd, 'pyproject.toml').exists():
            self._detected_manager = 'pip'
            return 'pip'
        
        # Default fallback
        self._detected_manager = 'pip'
        return 'pip'
    
    def install(self, 
                packages: Optional[Union[str, List[str]]] = None,
                working_directory: Optional[str] = None,
                dev_dependencies: bool = False) -> IntegrationResult:
        """Install packages."""
        try:
            manager = self._detected_manager or self._tool_name
            args = []
            
            if manager == 'pip':
                args = ['install']
                if packages:
                    if isinstance(packages, str):
                        packages = [packages]
                    args.extend(packages)
                else:
                    args.extend(['-r', 'requirements.txt'])
            
            elif manager in ['npm', 'yarn', 'pnpm']:
                if packages:
                    args = ['add']
                    if isinstance(packages, str):
                        packages = [packages]
                    args.extend(packages)
                    
                    if dev_dependencies:
                        if manager == 'npm':
                            args.append('--save-dev')
                        elif manager == 'yarn':
                            args.append('--dev')
                        elif manager == 'pnpm':
                            args.append('--save-dev')
                else:
                    args = ['install']
            
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Installation successful" if result.success else f"Installation failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Install operation failed: {str(e)}"
            )
    
    def uninstall(self, 
                  packages: Union[str, List[str]],
                  working_directory: Optional[str] = None) -> IntegrationResult:
        """Uninstall packages."""
        try:
            manager = self._detected_manager or self._tool_name
            
            if isinstance(packages, str):
                packages = [packages]
            
            if manager == 'pip':
                args = ['uninstall', '-y'] + packages
            elif manager in ['npm', 'pnpm']:
                args = ['uninstall'] + packages
            elif manager == 'yarn':
                args = ['remove'] + packages
            else:
                raise ToolError(f"Unsupported package manager: {manager}")
            
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Uninstallation successful" if result.success else f"Uninstallation failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Uninstall operation failed: {str(e)}"
            )
    
    def list_packages(self, working_directory: Optional[str] = None) -> IntegrationResult:
        """List installed packages."""
        try:
            manager = self._detected_manager or self._tool_name
            
            if manager == 'pip':
                args = ['list']
            elif manager in ['npm', 'yarn', 'pnpm']:
                args = ['list']
            else:
                raise ToolError(f"Unsupported package manager: {manager}")
            
            result = self._execute_command(args, working_directory=working_directory)
            
            # Parse package list
            packages = []
            if result.success:
                for line in result.stdout.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('-') and '==' in line:
                        # pip format: package==version
                        parts = line.split('==')
                        if len(parts) == 2:
                            packages.append({'name': parts[0], 'version': parts[1]})
            
            return IntegrationResult(
                success=result.success,
                message=f"Package list retrieved" if result.success else f"List failed: {result.stderr}",
                data={'packages': packages},
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"List operation failed: {str(e)}"
            )


class CompilerIntegration(BaseIntegration):
    """Compiler integration (supports gcc, clang, javac)."""
    
    def __init__(self, executor: ToolExecutor, discovery: ToolDiscovery, compiler_type: str = 'gcc'):
        self._compiler_type = compiler_type
        super().__init__(executor, discovery)
    
    def get_tool_name(self) -> str:
        return self._compiler_type
    
    def compile(self, 
                source_files: Union[str, List[str]],
                output_file: Optional[str] = None,
                include_dirs: Optional[List[str]] = None,
                library_dirs: Optional[List[str]] = None,
                libraries: Optional[List[str]] = None,
                optimization_level: Optional[str] = None,
                debug: bool = False,
                working_directory: Optional[str] = None) -> IntegrationResult:
        """Compile source files."""
        try:
            if isinstance(source_files, str):
                source_files = [source_files]
            
            args = []
            
            # Add debug flag
            if debug:
                args.append('-g')
            
            # Add optimization level
            if optimization_level:
                args.append(f'-O{optimization_level}')
            
            # Add include directories
            if include_dirs:
                for include_dir in include_dirs:
                    args.extend(['-I', include_dir])
            
            # Add library directories
            if library_dirs:
                for lib_dir in library_dirs:
                    args.extend(['-L', lib_dir])
            
            # Add libraries
            if libraries:
                for lib in libraries:
                    args.extend(['-l', lib])
            
            # Add output file
            if output_file:
                args.extend(['-o', output_file])
            
            # Add source files
            args.extend(source_files)
            
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Compilation successful" if result.success else f"Compilation failed: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Compile operation failed: {str(e)}"
            )
    
    def get_version(self) -> IntegrationResult:
        """Get compiler version."""
        try:
            result = self._execute_command(['--version'])
            
            version_info = result.stdout.split('\n')[0] if result.success else None
            
            return IntegrationResult(
                success=result.success,
                message=f"Version: {version_info}" if result.success else f"Version check failed: {result.stderr}",
                data={'version': version_info},
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Version check failed: {str(e)}"
            )
    
    def check_syntax(self, 
                     source_files: Union[str, List[str]],
                     working_directory: Optional[str] = None) -> IntegrationResult:
        """Check syntax without compiling."""
        try:
            if isinstance(source_files, str):
                source_files = [source_files]
            
            args = ['-fsyntax-only'] + source_files
            result = self._execute_command(args, working_directory=working_directory)
            
            return IntegrationResult(
                success=result.success,
                message=f"Syntax check passed" if result.success else f"Syntax errors found: {result.stderr}",
                tool_result=result
            )
            
        except Exception as e:
            return IntegrationResult(
                success=False,
                message=f"Syntax check failed: {str(e)}"
            )