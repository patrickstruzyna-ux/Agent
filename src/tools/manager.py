"""Tool manager for orchestrating all tool integrations."""

import logging
from typing import Dict, List, Optional, Type, Any, Union
from pathlib import Path

from ..core.interfaces import IToolIntegrator
from .executor import ToolExecutor, ToolResult
from .discovery import ToolDiscovery
from .integrations import (
    BaseIntegration,
    GitIntegration,
    PackageManagerIntegration,
    CompilerIntegration,
    IntegrationResult,
    IntegrationStatus
)


class ToolManager(IToolIntegrator):
    """Main tool manager that orchestrates all tool integrations."""
    
    def __init__(self):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._executor = ToolExecutor()
        self._discovery = ToolDiscovery()
        self._integrations: Dict[str, BaseIntegration] = {}
        self._initialized = False
        
        self._initialize_integrations()
    
    def _initialize_integrations(self) -> None:
        """Initialize all available integrations."""
        try:
            # Initialize Git integration
            git_integration = GitIntegration(self._executor, self._discovery)
            self._integrations['git'] = git_integration
            
            # Initialize package manager integrations
            package_integration = PackageManagerIntegration(self._executor, self._discovery)
            self._integrations['package_manager'] = package_integration
            
            # Initialize compiler integrations
            for compiler in ['gcc', 'clang', 'javac', 'cl']:
                try:
                    compiler_integration = CompilerIntegration(
                        self._executor, 
                        self._discovery, 
                        compiler_type=compiler
                    )
                    if compiler_integration.is_available():
                        self._integrations[f'compiler_{compiler}'] = compiler_integration
                except Exception as e:
                    self._logger.debug(f"Failed to initialize {compiler} integration: {e}")
            
            self._initialized = True
            self._logger.info(f"Tool manager initialized with {len(self._integrations)} integrations")
            
        except Exception as e:
            self._logger.error(f"Failed to initialize tool manager: {e}")
            raise
    
    def is_initialized(self) -> bool:
        """Check if the tool manager is initialized."""
        return self._initialized
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tools."""
        return self._discovery.discover_all_tools()
    
    def is_tool_available(self, tool_name: str) -> bool:
        """Check if a specific tool is available."""
        return self._discovery.is_tool_available(tool_name)
    
    def get_tool_path(self, tool_name: str) -> Optional[str]:
        """Get the path to a specific tool."""
        return self._discovery.get_tool_path(tool_name)
    
    def get_tool_version(self, tool_name: str) -> Optional[str]:
        """Get the version of a specific tool."""
        return self._discovery.get_tool_version(tool_name)
    
    def execute_tool(self, 
                    tool_name: str, 
                    args: List[str], 
                    working_directory: Optional[str] = None,
                    **kwargs) -> ToolResult:
        """Execute a tool with given arguments."""
        return self._executor.execute(
            tool_name,
            args,
            working_directory=working_directory,
            **kwargs
        )
    
    def get_integration(self, integration_name: str) -> Optional[BaseIntegration]:
        """Get a specific integration by name."""
        return self._integrations.get(integration_name)
    
    def get_available_integrations(self) -> Dict[str, IntegrationStatus]:
        """Get status of all integrations."""
        return {
            name: integration.get_status()
            for name, integration in self._integrations.items()
        }
    
    # Git operations
    def git_clone(self, 
                  repository_url: str, 
                  destination: Optional[str] = None,
                  branch: Optional[str] = None,
                  depth: Optional[int] = None) -> IntegrationResult:
        """Clone a Git repository."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.clone(repository_url, destination, branch, depth)
    
    def git_status(self, working_directory: str = '.') -> IntegrationResult:
        """Get Git status."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.status(working_directory)
    
    def git_add(self, 
                files: Union[str, List[str]], 
                working_directory: str = '.') -> IntegrationResult:
        """Add files to Git staging area."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.add(files, working_directory)
    
    def git_commit(self, message: str, working_directory: str = '.') -> IntegrationResult:
        """Commit changes."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.commit(message, working_directory)
    
    def git_push(self, 
                 remote: str = 'origin', 
                 branch: Optional[str] = None,
                 working_directory: str = '.') -> IntegrationResult:
        """Push changes to remote repository."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.push(remote, branch, working_directory)
    
    def git_pull(self, 
                 remote: str = 'origin', 
                 branch: Optional[str] = None,
                 working_directory: str = '.') -> IntegrationResult:
        """Pull changes from remote repository."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.pull(remote, branch, working_directory)
    
    def git_get_current_branch(self, working_directory: str = '.') -> IntegrationResult:
        """Get the current Git branch."""
        git_integration = self.get_integration('git')
        if not git_integration or not git_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Git integration is not available"
            )
        
        return git_integration.get_current_branch(working_directory)
    
    # Package manager operations
    def install_packages(self, 
                        packages: Optional[Union[str, List[str]]] = None,
                        working_directory: Optional[str] = None,
                        dev_dependencies: bool = False) -> IntegrationResult:
        """Install packages using the appropriate package manager."""
        pm_integration = self.get_integration('package_manager')
        if not pm_integration or not pm_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Package manager integration is not available"
            )
        
        return pm_integration.install(packages, working_directory, dev_dependencies)
    
    def uninstall_packages(self, 
                          packages: Union[str, List[str]],
                          working_directory: Optional[str] = None) -> IntegrationResult:
        """Uninstall packages."""
        pm_integration = self.get_integration('package_manager')
        if not pm_integration or not pm_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Package manager integration is not available"
            )
        
        return pm_integration.uninstall(packages, working_directory)
    
    def list_packages(self, working_directory: Optional[str] = None) -> IntegrationResult:
        """List installed packages."""
        pm_integration = self.get_integration('package_manager')
        if not pm_integration or not pm_integration.is_available():
            return IntegrationResult(
                success=False,
                message="Package manager integration is not available"
            )
        
        return pm_integration.list_packages(working_directory)
    
    # Compiler operations
    def compile_code(self, 
                    compiler: str,
                    source_files: Union[str, List[str]],
                    output_file: Optional[str] = None,
                    include_dirs: Optional[List[str]] = None,
                    library_dirs: Optional[List[str]] = None,
                    libraries: Optional[List[str]] = None,
                    optimization_level: Optional[str] = None,
                    debug: bool = False,
                    working_directory: Optional[str] = None) -> IntegrationResult:
        """Compile source code using the specified compiler."""
        compiler_integration = self.get_integration(f'compiler_{compiler}')
        if not compiler_integration or not compiler_integration.is_available():
            return IntegrationResult(
                success=False,
                message=f"Compiler {compiler} integration is not available"
            )
        
        return compiler_integration.compile(
            source_files=source_files,
            output_file=output_file,
            include_dirs=include_dirs,
            library_dirs=library_dirs,
            libraries=libraries,
            optimization_level=optimization_level,
            debug=debug,
            working_directory=working_directory
        )
    
    def check_syntax(self, 
                    compiler: str,
                    source_files: Union[str, List[str]],
                    working_directory: Optional[str] = None) -> IntegrationResult:
        """Check syntax of source files."""
        compiler_integration = self.get_integration(f'compiler_{compiler}')
        if not compiler_integration or not compiler_integration.is_available():
            return IntegrationResult(
                success=False,
                message=f"Compiler {compiler} integration is not available"
            )
        
        return compiler_integration.check_syntax(source_files, working_directory)
    
    def get_compiler_version(self, compiler: str) -> IntegrationResult:
        """Get compiler version."""
        compiler_integration = self.get_integration(f'compiler_{compiler}')
        if not compiler_integration or not compiler_integration.is_available():
            return IntegrationResult(
                success=False,
                message=f"Compiler {compiler} integration is not available"
            )
        
        return compiler_integration.get_version()
    
    # Utility methods
    def validate_project_structure(self, project_path: str) -> Dict[str, Any]:
        """Validate project structure and suggest tools."""
        project_path = Path(project_path)
        validation_result = {
            'project_type': 'unknown',
            'detected_files': [],
            'suggested_tools': [],
            'missing_tools': [],
            'recommendations': []
        }
        
        # Detect project type based on files
        if (project_path / 'package.json').exists():
            validation_result['project_type'] = 'nodejs'
            validation_result['detected_files'].append('package.json')
            validation_result['suggested_tools'].extend(['node', 'npm'])
            
            if (project_path / 'yarn.lock').exists():
                validation_result['detected_files'].append('yarn.lock')
                validation_result['suggested_tools'].append('yarn')
        
        elif (project_path / 'requirements.txt').exists() or (project_path / 'setup.py').exists():
            validation_result['project_type'] = 'python'
            validation_result['detected_files'].extend(['requirements.txt', 'setup.py'])
            validation_result['suggested_tools'].extend(['python', 'pip'])
        
        elif any((project_path / f).exists() for f in ['*.c', '*.cpp', '*.h', '*.hpp']):
            validation_result['project_type'] = 'c_cpp'
            validation_result['suggested_tools'].extend(['gcc', 'clang', 'make'])
        
        elif (project_path / 'pom.xml').exists() or any((project_path / f).exists() for f in ['*.java']):
            validation_result['project_type'] = 'java'
            validation_result['detected_files'].append('pom.xml')
            validation_result['suggested_tools'].extend(['java', 'javac', 'maven'])
        
        # Check for Git repository
        if (project_path / '.git').exists():
            validation_result['detected_files'].append('.git')
            validation_result['suggested_tools'].append('git')
        
        # Check which suggested tools are missing
        for tool in validation_result['suggested_tools']:
            if not self.is_tool_available(tool):
                validation_result['missing_tools'].append(tool)
        
        # Generate recommendations
        if validation_result['missing_tools']:
            validation_result['recommendations'].append(
                f"Install missing tools: {', '.join(validation_result['missing_tools'])}"
            )
        
        if validation_result['project_type'] == 'unknown':
            validation_result['recommendations'].append(
                "Project type could not be determined. Consider adding standard project files."
            )
        
        return validation_result
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system and tool information."""
        return {
            'available_tools': self.get_available_tools(),
            'integrations': self.get_available_integrations(),
            'tool_discovery': self._discovery.get_system_info(),
            'executor_info': {
                'max_concurrent_processes': self._executor._max_concurrent_processes,
                'default_timeout': self._executor._default_timeout
            }
        }
    
    # IToolIntegrator interface implementation
    def execute_command(self, command: str, args: List[str], cwd: Optional[str] = None) -> Dict[str, Any]:
        """Execute an external command."""
        try:
            result = self._executor.execute(command, args, working_directory=cwd)
            return {
                'success': result.success,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'exit_code': result.exit_code,
                'execution_time': result.execution_time
            }
        except Exception as e:
            return {
                'success': False,
                'stdout': '',
                'stderr': str(e),
                'exit_code': -1,
                'execution_time': 0.0
            }
    
    def install_dependencies(self, project_path: str, dependencies: List[str]) -> bool:
        """Install project dependencies."""
        try:
            result = self.install_packages(
                packages=dependencies,
                working_directory=project_path
            )
            return result.success
        except Exception as e:
            self._logger.error(f"Failed to install dependencies: {e}")
            return False
    
    def run_build(self, project_path: str) -> Dict[str, Any]:
        """Run build process for a project."""
        project_path = Path(project_path)
        build_result = {
            'success': False,
            'message': '',
            'output': '',
            'build_artifacts': []
        }
        
        try:
            # Detect project type and run appropriate build command
            if (project_path / 'package.json').exists():
                # Node.js project
                result = self.execute_command('npm', ['run', 'build'], str(project_path))
                build_result.update({
                    'success': result['success'],
                    'message': 'Node.js build completed' if result['success'] else 'Node.js build failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            elif (project_path / 'setup.py').exists():
                # Python project
                result = self.execute_command('python', ['setup.py', 'build'], str(project_path))
                build_result.update({
                    'success': result['success'],
                    'message': 'Python build completed' if result['success'] else 'Python build failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            elif (project_path / 'Makefile').exists():
                # Make-based project
                result = self.execute_command('make', [], str(project_path))
                build_result.update({
                    'success': result['success'],
                    'message': 'Make build completed' if result['success'] else 'Make build failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            elif (project_path / 'pom.xml').exists():
                # Maven project
                result = self.execute_command('mvn', ['compile'], str(project_path))
                build_result.update({
                    'success': result['success'],
                    'message': 'Maven build completed' if result['success'] else 'Maven build failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            else:
                build_result['message'] = 'No recognized build system found'
                
        except Exception as e:
            build_result.update({
                'success': False,
                'message': f'Build failed with error: {str(e)}',
                'output': str(e)
            })
        
        return build_result
    
    def run_tests(self, project_path: str) -> Dict[str, Any]:
        """Run tests for a project."""
        project_path = Path(project_path)
        test_result = {
            'success': False,
            'message': '',
            'output': '',
            'tests_run': 0,
            'tests_passed': 0,
            'tests_failed': 0
        }
        
        try:
            # Detect project type and run appropriate test command
            if (project_path / 'package.json').exists():
                # Node.js project
                result = self.execute_command('npm', ['test'], str(project_path))
                test_result.update({
                    'success': result['success'],
                    'message': 'Node.js tests completed' if result['success'] else 'Node.js tests failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            elif (project_path / 'setup.py').exists() or (project_path / 'pytest.ini').exists():
                # Python project
                if self.is_tool_available('pytest'):
                    result = self.execute_command('pytest', ['-v'], str(project_path))
                else:
                    result = self.execute_command('python', ['-m', 'unittest', 'discover'], str(project_path))
                
                test_result.update({
                    'success': result['success'],
                    'message': 'Python tests completed' if result['success'] else 'Python tests failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            elif (project_path / 'pom.xml').exists():
                # Maven project
                result = self.execute_command('mvn', ['test'], str(project_path))
                test_result.update({
                    'success': result['success'],
                    'message': 'Maven tests completed' if result['success'] else 'Maven tests failed',
                    'output': result['stdout'] + result['stderr']
                })
            
            else:
                test_result['message'] = 'No recognized test framework found'
                
        except Exception as e:
            test_result.update({
                'success': False,
                'message': f'Tests failed with error: {str(e)}',
                'output': str(e)
            })
        
        return test_result
    
    def cleanup(self) -> None:
        """Cleanup resources."""
        try:
            self._executor.cleanup()
            self._logger.info("Tool manager cleanup completed")
        except Exception as e:
            self._logger.error(f"Error during cleanup: {e}")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()