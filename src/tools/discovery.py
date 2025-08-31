"""Tool discovery system for finding available development tools."""

import logging
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
import platform


@dataclass
class ToolInfo:
    """Information about a discovered tool."""
    name: str
    path: str
    version: Optional[str]
    description: Optional[str]
    category: str
    is_available: bool
    requirements: List[str]
    aliases: List[str]


class ToolDiscovery:
    """Discovers and validates available development tools."""
    
    def __init__(self):
        self._logger = logging.getLogger(__name__)
        self._discovered_tools: Dict[str, ToolInfo] = {}
        self._tool_cache: Dict[str, str] = {}  # name -> path cache
        
        # Common development tools to look for
        self._common_tools = {
            # Version Control
            'git': {
                'category': 'version_control',
                'description': 'Git version control system',
                'version_args': ['--version'],
                'aliases': ['git.exe']
            },
            'svn': {
                'category': 'version_control', 
                'description': 'Subversion version control',
                'version_args': ['--version'],
                'aliases': ['svn.exe']
            },
            
            # Python Tools
            'python': {
                'category': 'python',
                'description': 'Python interpreter',
                'version_args': ['--version'],
                'aliases': ['python.exe', 'python3', 'python3.exe', 'py']
            },
            'pip': {
                'category': 'python',
                'description': 'Python package installer',
                'version_args': ['--version'],
                'aliases': ['pip.exe', 'pip3', 'pip3.exe']
            },
            'pipenv': {
                'category': 'python',
                'description': 'Python dependency management',
                'version_args': ['--version'],
                'aliases': ['pipenv.exe']
            },
            'poetry': {
                'category': 'python',
                'description': 'Python dependency management and packaging',
                'version_args': ['--version'],
                'aliases': ['poetry.exe']
            },
            
            # Node.js Tools
            'node': {
                'category': 'nodejs',
                'description': 'Node.js runtime',
                'version_args': ['--version'],
                'aliases': ['node.exe']
            },
            'npm': {
                'category': 'nodejs',
                'description': 'Node.js package manager',
                'version_args': ['--version'],
                'aliases': ['npm.exe', 'npm.cmd']
            },
            'yarn': {
                'category': 'nodejs',
                'description': 'Alternative Node.js package manager',
                'version_args': ['--version'],
                'aliases': ['yarn.exe', 'yarn.cmd']
            },
            'pnpm': {
                'category': 'nodejs',
                'description': 'Fast Node.js package manager',
                'version_args': ['--version'],
                'aliases': ['pnpm.exe', 'pnpm.cmd']
            },
            
            # Build Tools
            'make': {
                'category': 'build',
                'description': 'GNU Make build tool',
                'version_args': ['--version'],
                'aliases': ['make.exe', 'mingw32-make', 'mingw32-make.exe']
            },
            'cmake': {
                'category': 'build',
                'description': 'Cross-platform build system',
                'version_args': ['--version'],
                'aliases': ['cmake.exe']
            },
            'gradle': {
                'category': 'build',
                'description': 'Gradle build tool',
                'version_args': ['--version'],
                'aliases': ['gradle.exe', 'gradle.bat']
            },
            'maven': {
                'category': 'build',
                'description': 'Apache Maven build tool',
                'version_args': ['--version'],
                'aliases': ['mvn', 'mvn.exe', 'mvn.cmd']
            },
            
            # Compilers
            'gcc': {
                'category': 'compiler',
                'description': 'GNU Compiler Collection',
                'version_args': ['--version'],
                'aliases': ['gcc.exe']
            },
            'clang': {
                'category': 'compiler',
                'description': 'Clang C/C++ compiler',
                'version_args': ['--version'],
                'aliases': ['clang.exe']
            },
            'javac': {
                'category': 'compiler',
                'description': 'Java compiler',
                'version_args': ['-version'],
                'aliases': ['javac.exe']
            },
            
            # Database Tools
            'mysql': {
                'category': 'database',
                'description': 'MySQL client',
                'version_args': ['--version'],
                'aliases': ['mysql.exe']
            },
            'psql': {
                'category': 'database',
                'description': 'PostgreSQL client',
                'version_args': ['--version'],
                'aliases': ['psql.exe']
            },
            
            # Container Tools
            'docker': {
                'category': 'container',
                'description': 'Docker container platform',
                'version_args': ['--version'],
                'aliases': ['docker.exe']
            },
            'docker-compose': {
                'category': 'container',
                'description': 'Docker Compose',
                'version_args': ['--version'],
                'aliases': ['docker-compose.exe']
            },
            
            # Other Tools
            'curl': {
                'category': 'network',
                'description': 'Command line HTTP client',
                'version_args': ['--version'],
                'aliases': ['curl.exe']
            },
            'wget': {
                'category': 'network',
                'description': 'Web content retriever',
                'version_args': ['--version'],
                'aliases': ['wget.exe']
            }
        }
    
    def discover_all_tools(self, force_refresh: bool = False) -> Dict[str, ToolInfo]:
        """Discover all available development tools."""
        if not force_refresh and self._discovered_tools:
            return self._discovered_tools
        
        self._logger.info("Starting tool discovery...")
        self._discovered_tools.clear()
        self._tool_cache.clear()
        
        for tool_name, tool_config in self._common_tools.items():
            try:
                tool_info = self._discover_tool(tool_name, tool_config)
                if tool_info:
                    self._discovered_tools[tool_name] = tool_info
                    if tool_info.is_available:
                        self._tool_cache[tool_name] = tool_info.path
            except Exception as e:
                self._logger.debug(f"Error discovering tool {tool_name}: {e}")
        
        self._logger.info(f"Discovered {len(self._discovered_tools)} tools")
        return self._discovered_tools
    
    def discover_tool(self, tool_name: str, force_refresh: bool = False) -> Optional[ToolInfo]:
        """Discover a specific tool."""
        if not force_refresh and tool_name in self._discovered_tools:
            return self._discovered_tools[tool_name]
        
        if tool_name in self._common_tools:
            tool_config = self._common_tools[tool_name]
            tool_info = self._discover_tool(tool_name, tool_config)
            if tool_info:
                self._discovered_tools[tool_name] = tool_info
                if tool_info.is_available:
                    self._tool_cache[tool_name] = tool_info.path
            return tool_info
        
        # Try to discover unknown tool
        return self._discover_unknown_tool(tool_name)
    
    def _discover_tool(self, tool_name: str, tool_config: Dict) -> Optional[ToolInfo]:
        """Discover a specific tool with configuration."""
        
        # Try to find the tool
        tool_path = self._find_tool_path(tool_name, tool_config.get('aliases', []))
        
        if not tool_path:
            return ToolInfo(
                name=tool_name,
                path="",
                version=None,
                description=tool_config.get('description', ''),
                category=tool_config.get('category', 'unknown'),
                is_available=False,
                requirements=[],
                aliases=tool_config.get('aliases', [])
            )
        
        # Get version information
        version = self._get_tool_version(tool_path, tool_config.get('version_args', ['--version']))
        
        return ToolInfo(
            name=tool_name,
            path=tool_path,
            version=version,
            description=tool_config.get('description', ''),
            category=tool_config.get('category', 'unknown'),
            is_available=True,
            requirements=tool_config.get('requirements', []),
            aliases=tool_config.get('aliases', [])
        )
    
    def _discover_unknown_tool(self, tool_name: str) -> Optional[ToolInfo]:
        """Try to discover an unknown tool."""
        tool_path = self._find_tool_path(tool_name, [])
        
        if not tool_path:
            return None
        
        version = self._get_tool_version(tool_path, ['--version'])
        
        return ToolInfo(
            name=tool_name,
            path=tool_path,
            version=version,
            description=f"Unknown tool: {tool_name}",
            category='unknown',
            is_available=True,
            requirements=[],
            aliases=[]
        )
    
    def _find_tool_path(self, tool_name: str, aliases: List[str]) -> Optional[str]:
        """Find the path to a tool executable."""
        
        # List of names to try
        names_to_try = [tool_name] + aliases
        
        for name in names_to_try:
            # Try using shutil.which first
            path = shutil.which(name)
            if path:
                return path
        
        # Try common installation paths
        common_paths = self._get_common_tool_paths()
        
        for base_path in common_paths:
            for name in names_to_try:
                full_path = Path(base_path) / name
                if full_path.exists() and full_path.is_file():
                    return str(full_path)
        
        return None
    
    def _get_common_tool_paths(self) -> List[str]:
        """Get common paths where tools might be installed."""
        paths = []
        
        # Add PATH directories
        path_env = os.environ.get('PATH', '')
        if path_env:
            paths.extend(path_env.split(os.pathsep))
        
        # Add platform-specific common paths
        if platform.system() == 'Windows':
            paths.extend([
                r'C:\Program Files\Git\bin',
                r'C:\Program Files\Git\cmd',
                r'C:\Program Files (x86)\Git\bin',
                r'C:\Program Files (x86)\Git\cmd',
                r'C:\Python39\Scripts',
                r'C:\Python38\Scripts',
                r'C:\Python37\Scripts',
                r'C:\Users\{}\AppData\Local\Programs\Python\Python39\Scripts'.format(os.getenv('USERNAME', '')),
                r'C:\Program Files\nodejs',
                r'C:\Program Files (x86)\nodejs',
                r'C:\Program Files\Docker\Docker\resources\bin',
                r'C:\ProgramData\chocolatey\bin'
            ])
        else:
            paths.extend([
                '/usr/bin',
                '/usr/local/bin',
                '/opt/local/bin',
                '/home/{}/.local/bin'.format(os.getenv('USER', '')),
                '/usr/local/go/bin',
                '/usr/local/node/bin'
            ])
        
        # Filter out non-existent paths
        return [p for p in paths if p and Path(p).exists()]
    
    def _get_tool_version(self, tool_path: str, version_args: List[str]) -> Optional[str]:
        """Get version information for a tool."""
        try:
            for args in [version_args, ['--version'], ['-v'], ['-V'], ['version']]:
                try:
                    result = subprocess.run(
                        [tool_path] + args,
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    
                    if result.returncode == 0:
                        output = result.stdout.strip()
                        if output:
                            # Extract version from output (first line usually contains version)
                            first_line = output.split('\n')[0]
                            return first_line[:100]  # Limit length
                    
                except subprocess.TimeoutExpired:
                    continue
                except Exception:
                    continue
            
            return None
            
        except Exception as e:
            self._logger.debug(f"Failed to get version for {tool_path}: {e}")
            return None
    
    def get_tool_path(self, tool_name: str) -> Optional[str]:
        """Get the path to a specific tool."""
        if tool_name in self._tool_cache:
            return self._tool_cache[tool_name]
        
        tool_info = self.discover_tool(tool_name)
        if tool_info and tool_info.is_available:
            return tool_info.path
        
        return None
    
    def is_tool_available(self, tool_name: str) -> bool:
        """Check if a tool is available."""
        tool_info = self.discover_tool(tool_name)
        return tool_info is not None and tool_info.is_available
    
    def get_tools_by_category(self, category: str) -> List[ToolInfo]:
        """Get all tools in a specific category."""
        if not self._discovered_tools:
            self.discover_all_tools()
        
        return [tool for tool in self._discovered_tools.values() 
                if tool.category == category]
    
    def get_available_tools(self) -> List[ToolInfo]:
        """Get all available tools."""
        if not self._discovered_tools:
            self.discover_all_tools()
        
        return [tool for tool in self._discovered_tools.values() 
                if tool.is_available]
    
    def get_categories(self) -> List[str]:
        """Get all tool categories."""
        if not self._discovered_tools:
            self.discover_all_tools()
        
        categories = set(tool.category for tool in self._discovered_tools.values())
        return sorted(list(categories))
    
    def validate_tool_requirements(self, tool_name: str) -> Tuple[bool, List[str]]:
        """Validate that a tool's requirements are met."""
        tool_info = self.discover_tool(tool_name)
        
        if not tool_info or not tool_info.is_available:
            return False, [f"Tool '{tool_name}' is not available"]
        
        missing_requirements = []
        
        for requirement in tool_info.requirements:
            if not self.is_tool_available(requirement):
                missing_requirements.append(requirement)
        
        return len(missing_requirements) == 0, missing_requirements
    
    def get_tool_suggestions(self, partial_name: str) -> List[str]:
        """Get tool name suggestions based on partial input."""
        if not self._discovered_tools:
            self.discover_all_tools()
        
        suggestions = []
        partial_lower = partial_name.lower()
        
        for tool_name in self._discovered_tools.keys():
            if partial_lower in tool_name.lower():
                suggestions.append(tool_name)
        
        return sorted(suggestions)
    
    def refresh_cache(self) -> None:
        """Refresh the tool discovery cache."""
        self.discover_all_tools(force_refresh=True)
    
    def get_statistics(self) -> Dict[str, int]:
        """Get discovery statistics."""
        if not self._discovered_tools:
            self.discover_all_tools()
        
        stats = {
            'total_tools': len(self._discovered_tools),
            'available_tools': len([t for t in self._discovered_tools.values() if t.is_available]),
            'unavailable_tools': len([t for t in self._discovered_tools.values() if not t.is_available])
        }
        
        # Count by category
        for category in self.get_categories():
            category_tools = self.get_tools_by_category(category)
            stats[f'{category}_tools'] = len(category_tools)
            stats[f'{category}_available'] = len([t for t in category_tools if t.is_available])
        
        return stats