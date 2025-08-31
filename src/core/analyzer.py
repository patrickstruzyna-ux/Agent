"""Project analysis implementation for CodeMaster Agent."""

import os
import json
import ast
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
import logging
from dataclasses import asdict

from .interfaces import (
    IProjectAnalyzer, ProjectInfo, AnalysisResult, 
    ProjectType, Language
)


class ProjectAnalyzer(IProjectAnalyzer):
    """Implementation of project analysis functionality."""
    
    def __init__(self):
        self._logger = logging.getLogger(__name__)
        
        # File extensions for different languages
        self._language_extensions = {
            Language.PYTHON: ['.py', '.pyw'],
            Language.JAVASCRIPT: ['.js', '.jsx', '.mjs', '.ts', '.tsx'],
            Language.JAVA: ['.java'],
            Language.CSHARP: ['.cs'],
            Language.HTML: ['.html', '.htm'],
            Language.CSS: ['.css', '.scss', '.sass', '.less']
        }
        
        # Project type indicators
        self._project_indicators = {
            ProjectType.WEB_APP: {
                'files': ['package.json', 'index.html', 'webpack.config.js', 'vite.config.js'],
                'directories': ['public', 'src', 'dist', 'build'],
                'patterns': [r'react', r'vue', r'angular', r'svelte']
            },
            ProjectType.DESKTOP_APP: {
                'files': ['setup.py', 'main.py', 'app.py', '*.exe', '*.app'],
                'directories': ['src', 'lib', 'resources'],
                'patterns': [r'tkinter', r'qt', r'gtk', r'electron']
            },
            ProjectType.MOBILE_APP: {
                'files': ['package.json', 'app.json', 'expo.json', 'android', 'ios'],
                'directories': ['android', 'ios', 'src', 'components'],
                'patterns': [r'react-native', r'expo', r'flutter', r'ionic']
            },
            ProjectType.PYTHON_APP: {
                'files': ['setup.py', 'pyproject.toml', 'main.py', 'app.py', 'requirements.txt'],
                'directories': ['src', 'lib', 'dist', 'build'],
                'patterns': [r'flask', r'django', r'fastapi', r'click', r'argparse']
            },
            ProjectType.BLOCKCHAIN_APP: {
                'files': ['truffle-config.js', 'hardhat.config.js', 'contracts'],
                'directories': ['contracts', 'migrations', 'test'],
                'patterns': [r'solidity', r'web3', r'ethereum', r'blockchain']
            },
            ProjectType.GAME_APP: {
                'files': ['main.py', 'game.py', 'engine.py'],
                'directories': ['assets', 'sprites', 'sounds', 'levels'],
                'patterns': [r'pygame', r'unity', r'godot', r'game']
            }
        }
    
    def analyze_project(self, project_path: str) -> AnalysisResult:
        """Analyze a project and return detailed information."""
        try:
            self._logger.info(f"Analyzing project at: {project_path}")
            
            if not os.path.exists(project_path):
                return AnalysisResult(
                    project_info=ProjectInfo(
                        path=project_path,
                        name="",
                        project_type=ProjectType.PYTHON_APP,
                        language=Language.PYTHON,
                        dependencies=[],
                        structure={},
                        metadata={}
                    ),
                    issues=[f"Project path does not exist: {project_path}"],
                    suggestions=[],
                    complexity_score=0.0,
                    success=False,
                    error_message="Project path does not exist"
                )
            
            # Detect project type and language
            project_type = self.detect_project_type(project_path)
            language = self._detect_primary_language(project_path)
            
            # Get project structure
            structure = self._analyze_structure(project_path)
            
            # Check if structure analysis failed (empty structure indicates failure)
            if not structure or structure.get('total_files', 0) == 0:
                # If we can't analyze the structure, it's likely a permission or access issue
                if os.path.exists(project_path):
                    raise PermissionError("Unable to access project directory")
            
            # Extract dependencies
            dependencies = self._extract_dependencies(project_path, language)
            
            # Calculate complexity
            complexity_score = self._calculate_complexity(project_path, structure)
            
            # Generate issues and suggestions
            issues = self._identify_issues(project_path, structure)
            suggestions = self._generate_suggestions(project_path, structure, project_type)
            
            # Create project info
            project_info = ProjectInfo(
                path=project_path,
                name=os.path.basename(project_path),
                project_type=project_type or ProjectType.PYTHON_APP,
                language=language,
                dependencies=dependencies,
                structure=structure,
                metadata=self._extract_metadata(project_path)
            )
            
            return AnalysisResult(
                project_info=project_info,
                issues=issues,
                suggestions=suggestions,
                complexity_score=complexity_score,
                success=True
            )
            
        except Exception as e:
            self._logger.error(f"Error analyzing project {project_path}: {str(e)}")
            return AnalysisResult(
                project_info=ProjectInfo(
                    path=project_path,
                    name=os.path.basename(project_path),
                    project_type=ProjectType.PYTHON_APP,
                    language=Language.PYTHON,
                    dependencies=[],
                    structure={},
                    metadata={}
                ),
                issues=[f"Analysis failed: {str(e)}"],
                suggestions=[],
                complexity_score=0.0,
                success=False,
                error_message=str(e)
            )
    
    def scan_directory(self, directory_path: str) -> List[ProjectInfo]:
        """Scan a directory for projects."""
        projects = []
        
        try:
            for item in os.listdir(directory_path):
                item_path = os.path.join(directory_path, item)
                
                if os.path.isdir(item_path) and not item.startswith('.'):
                    # Check if this directory contains a project
                    if self._is_project_directory(item_path):
                        analysis = self.analyze_project(item_path)
                        if analysis.success:
                            projects.append(analysis.project_info)
                    
                    # Recursively scan subdirectories (limited depth)
                    if len(item_path.split(os.sep)) - len(directory_path.split(os.sep)) < 2:
                        projects.extend(self.scan_directory(item_path))
                        
        except Exception as e:
            self._logger.error(f"Error scanning directory {directory_path}: {str(e)}")
        
        return projects
    
    def detect_project_type(self, project_path: str) -> Optional[ProjectType]:
        """Detect the type of project at the given path."""
        try:
            files = set()
            directories = set()
            content = ""
            
            # Collect files and directories
            for root, dirs, filenames in os.walk(project_path):
                # Limit depth to avoid deep scanning
                level = root.replace(project_path, '').count(os.sep)
                if level >= 3:
                    dirs[:] = []
                    continue
                
                for filename in filenames:
                    files.add(filename.lower())
                    
                    # Read some content for pattern matching
                    if len(content) < 10000:  # Limit content size
                        try:
                            file_path = os.path.join(root, filename)
                            if os.path.getsize(file_path) < 1000:  # Small files only
                                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                    content += f.read()[:500]  # First 500 chars
                        except:
                            pass
                
                for dirname in dirs:
                    directories.add(dirname.lower())
            
            # Score each project type
            scores = {}
            for project_type, indicators in self._project_indicators.items():
                score = 0
                
                # Check files
                for file_pattern in indicators['files']:
                    if '*' in file_pattern:
                        pattern = file_pattern.replace('*', '.*')
                        if any(re.match(pattern, f) for f in files):
                            score += 2
                    elif file_pattern.lower() in files:
                        score += 2
                
                # Check directories
                for dir_name in indicators['directories']:
                    if dir_name.lower() in directories:
                        score += 1
                
                # Check content patterns
                for pattern in indicators['patterns']:
                    if re.search(pattern, content, re.IGNORECASE):
                        score += 1
                
                scores[project_type] = score
            
            # Return the highest scoring type (if score > 0)
            if scores:
                best_type = max(scores, key=scores.get)
                if scores[best_type] > 0:
                    return best_type
            
            return None
            
        except Exception as e:
            self._logger.error(f"Error detecting project type for {project_path}: {str(e)}")
            return None
    
    def _detect_primary_language(self, project_path: str) -> Language:
        """Detect the primary programming language used in the project."""
        language_counts = {lang: 0 for lang in Language}
        
        try:
            for root, _, files in os.walk(project_path):
                # Limit depth
                level = root.replace(project_path, '').count(os.sep)
                if level >= 3:
                    continue
                
                for file in files:
                    file_ext = os.path.splitext(file)[1].lower()
                    
                    for language, extensions in self._language_extensions.items():
                        if file_ext in extensions:
                            language_counts[language] += 1
                            break
            
            # Return the most common language
            if any(language_counts.values()):
                return max(language_counts, key=language_counts.get)
            
        except Exception as e:
            self._logger.error(f"Error detecting language for {project_path}: {str(e)}")
        
        return Language.PYTHON  # Default
    
    def _analyze_structure(self, project_path: str) -> Dict[str, Any]:
        """Analyze the project structure."""
        structure = {
            'total_files': 0,
            'total_directories': 0,
            'file_types': {},
            'directory_tree': {},
            'large_files': [],
            'empty_directories': []
        }
        
        try:
            for root, dirs, files in os.walk(project_path):
                # Limit depth
                level = root.replace(project_path, '').count(os.sep)
                if level >= 4:
                    dirs[:] = []
                    continue
                
                structure['total_directories'] += len(dirs)
                structure['total_files'] += len(files)
                
                # Track empty directories
                if not dirs and not files:
                    rel_path = os.path.relpath(root, project_path)
                    structure['empty_directories'].append(rel_path)
                
                # Analyze files
                for file in files:
                    file_path = os.path.join(root, file)
                    file_ext = os.path.splitext(file)[1].lower()
                    
                    # Count file types
                    if file_ext:
                        structure['file_types'][file_ext] = structure['file_types'].get(file_ext, 0) + 1
                    
                    # Track large files
                    try:
                        file_size = os.path.getsize(file_path)
                        if file_size > 100000:  # > 100KB
                            rel_path = os.path.relpath(file_path, project_path)
                            structure['large_files'].append({
                                'path': rel_path,
                                'size': file_size
                            })
                    except:
                        pass
                
                # Build directory tree (simplified)
                rel_path = os.path.relpath(root, project_path)
                if rel_path != '.':
                    parts = rel_path.split(os.sep)
                    current = structure['directory_tree']
                    for part in parts:
                        if part not in current:
                            current[part] = {}
                        current = current[part]
        
        except Exception as e:
            self._logger.error(f"Error analyzing structure for {project_path}: {str(e)}")
        
        return structure
    
    def _extract_dependencies(self, project_path: str, language: Language) -> List[str]:
        """Extract project dependencies."""
        dependencies = []
        
        try:
            if language == Language.PYTHON:
                dependencies.extend(self._extract_python_dependencies(project_path))
            elif language == Language.JAVASCRIPT:
                dependencies.extend(self._extract_js_dependencies(project_path))
            elif language == Language.JAVA:
                dependencies.extend(self._extract_java_dependencies(project_path))
            elif language == Language.CSHARP:
                dependencies.extend(self._extract_csharp_dependencies(project_path))
        
        except Exception as e:
            self._logger.error(f"Error extracting dependencies for {project_path}: {str(e)}")
        
        return list(set(dependencies))  # Remove duplicates
    
    def _extract_python_dependencies(self, project_path: str) -> List[str]:
        """Extract Python dependencies from requirements.txt, setup.py, etc."""
        dependencies = []
        
        # Check requirements.txt
        req_file = os.path.join(project_path, 'requirements.txt')
        if os.path.exists(req_file):
            try:
                with open(req_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Extract package name (before version specifiers)
                            pkg_name = re.split(r'[>=<!=~]', line)[0].strip()
                            if pkg_name:
                                dependencies.append(pkg_name)
            except Exception as e:
                self._logger.warning(f"Error reading requirements.txt: {str(e)}")
        
        # Check setup.py
        setup_file = os.path.join(project_path, 'setup.py')
        if os.path.exists(setup_file):
            try:
                with open(setup_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Look for install_requires
                    matches = re.findall(r'install_requires\s*=\s*\[(.*?)\]', content, re.DOTALL)
                    for match in matches:
                        # Extract package names from strings
                        pkg_matches = re.findall(r'["\']([^"\'><=!,\s]+)', match)
                        dependencies.extend([pkg.strip() for pkg in pkg_matches if pkg.strip()])
            except Exception as e:
                self._logger.warning(f"Error reading setup.py: {str(e)}")
        
        # Check pyproject.toml
        pyproject_file = os.path.join(project_path, 'pyproject.toml')
        if os.path.exists(pyproject_file):
            try:
                with open(pyproject_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Simple regex to find dependencies
                    matches = re.findall(r'dependencies\s*=\s*\[(.*?)\]', content, re.DOTALL)
                    for match in matches:
                        pkg_matches = re.findall(r'["\']([^"\'><=!,\s]+)', match)
                        dependencies.extend([pkg.strip() for pkg in pkg_matches if pkg.strip()])
            except Exception as e:
                self._logger.warning(f"Error reading pyproject.toml: {str(e)}")
        
        return dependencies
    
    def _extract_js_dependencies(self, project_path: str) -> List[str]:
        """Extract JavaScript dependencies from package.json."""
        dependencies = []
        
        package_file = os.path.join(project_path, 'package.json')
        if os.path.exists(package_file):
            try:
                with open(package_file, 'r', encoding='utf-8') as f:
                    package_data = json.load(f)
                    
                    # Get dependencies and devDependencies
                    for dep_type in ['dependencies', 'devDependencies', 'peerDependencies']:
                        if dep_type in package_data:
                            dependencies.extend(package_data[dep_type].keys())
            except Exception as e:
                self._logger.warning(f"Error reading package.json: {str(e)}")
        
        return dependencies
    
    def _extract_java_dependencies(self, project_path: str) -> List[str]:
        """Extract Java dependencies from pom.xml or build.gradle."""
        dependencies = []
        
        # Check Maven pom.xml
        pom_file = os.path.join(project_path, 'pom.xml')
        if os.path.exists(pom_file):
            try:
                with open(pom_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Simple regex to find artifactId
                    matches = re.findall(r'<artifactId>(.*?)</artifactId>', content)
                    dependencies.extend(matches)
            except Exception as e:
                self._logger.warning(f"Error reading pom.xml: {str(e)}")
        
        # Check Gradle build.gradle
        gradle_file = os.path.join(project_path, 'build.gradle')
        if os.path.exists(gradle_file):
            try:
                with open(gradle_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Look for implementation/compile dependencies
                    matches = re.findall(r'(?:implementation|compile)\s+["\']([^:"\']*):', content)
                    dependencies.extend(matches)
            except Exception as e:
                self._logger.warning(f"Error reading build.gradle: {str(e)}")
        
        return dependencies
    
    def _extract_csharp_dependencies(self, project_path: str) -> List[str]:
        """Extract C# dependencies from .csproj files."""
        dependencies = []
        
        # Find .csproj files
        for root, _, files in os.walk(project_path):
            for file in files:
                if file.endswith('.csproj'):
                    csproj_file = os.path.join(root, file)
                    try:
                        with open(csproj_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                            # Look for PackageReference
                            matches = re.findall(r'<PackageReference\s+Include="([^"]+)"', content)
                            dependencies.extend(matches)
                    except Exception as e:
                        self._logger.warning(f"Error reading {csproj_file}: {str(e)}")
        
        return dependencies
    
    def _calculate_complexity(self, project_path: str, structure: Dict[str, Any]) -> float:
        """Calculate project complexity score."""
        try:
            score = 0.0
            
            # Base score from file count
            file_count = structure.get('total_files', 0)
            score += min(file_count / 10.0, 5.0)  # Max 5 points for files
            
            # Directory depth and count
            dir_count = structure.get('total_directories', 0)
            score += min(dir_count / 5.0, 3.0)  # Max 3 points for directories
            
            # File type diversity
            file_types = len(structure.get('file_types', {}))
            score += min(file_types / 3.0, 2.0)  # Max 2 points for diversity
            
            # Large files penalty
            large_files = len(structure.get('large_files', []))
            score += min(large_files / 2.0, 2.0)  # Max 2 points for large files
            
            # Dependency count
            # This would need to be passed in or calculated separately
            
            return min(score, 10.0)  # Cap at 10
            
        except Exception as e:
            self._logger.error(f"Error calculating complexity: {str(e)}")
            return 5.0  # Default medium complexity
    
    def _identify_issues(self, project_path: str, structure: Dict[str, Any]) -> List[str]:
        """Identify potential issues in the project."""
        issues = []
        
        try:
            # Check for empty directories
            empty_dirs = structure.get('empty_directories', [])
            if empty_dirs:
                issues.append(f"Found {len(empty_dirs)} empty directories")
            
            # Check for very large files
            large_files = structure.get('large_files', [])
            very_large = [f for f in large_files if f.get('size', 0) > 1000000]  # > 1MB
            if very_large:
                issues.append(f"Found {len(very_large)} very large files (>1MB)")
            
            # Check for missing common files
            common_files = ['README.md', 'README.txt', 'LICENSE', '.gitignore']
            missing_files = []
            for file in common_files:
                if not os.path.exists(os.path.join(project_path, file)):
                    missing_files.append(file)
            
            if missing_files:
                issues.append(f"Missing common files: {', '.join(missing_files)}")
            
            # Check file count
            total_files = structure.get('total_files', 0)
            if total_files == 0:
                issues.append("No files found in project")
            elif total_files > 1000:
                issues.append(f"Very large project with {total_files} files")
        
        except Exception as e:
            self._logger.error(f"Error identifying issues: {str(e)}")
            issues.append(f"Error during analysis: {str(e)}")
        
        return issues
    
    def _generate_suggestions(self, project_path: str, structure: Dict[str, Any], project_type: Optional[ProjectType]) -> List[str]:
        """Generate improvement suggestions."""
        suggestions = []
        
        try:
            # Suggest adding missing documentation
            if not os.path.exists(os.path.join(project_path, 'README.md')):
                suggestions.append("Add a README.md file to document the project")
            
            # Suggest adding version control
            if not os.path.exists(os.path.join(project_path, '.git')):
                suggestions.append("Initialize Git repository for version control")
            
            # Suggest adding tests
            test_dirs = ['tests', 'test', '__tests__', 'spec']
            has_tests = any(os.path.exists(os.path.join(project_path, test_dir)) for test_dir in test_dirs)
            if not has_tests:
                suggestions.append("Add test directory and unit tests")
            
            # Project-specific suggestions
            if project_type == ProjectType.WEB_APP:
                if not os.path.exists(os.path.join(project_path, 'package.json')):
                    suggestions.append("Add package.json for dependency management")
            
            elif project_type == ProjectType.PYTHON_APP:
                if not os.path.exists(os.path.join(project_path, 'setup.py')):
                    suggestions.append("Add setup.py for package distribution")
            
            # Code organization suggestions
            total_files = structure.get('total_files', 0)
            if total_files > 50 and not structure.get('directory_tree'):
                suggestions.append("Consider organizing code into subdirectories")
            
            # Performance suggestions
            large_files = structure.get('large_files', [])
            if len(large_files) > 5:
                suggestions.append("Consider splitting large files into smaller modules")
        
        except Exception as e:
            self._logger.error(f"Error generating suggestions: {str(e)}")
        
        return suggestions
    
    def _extract_metadata(self, project_path: str) -> Dict[str, Any]:
        """Extract project metadata."""
        metadata = {
            'created_time': None,
            'modified_time': None,
            'size_bytes': 0,
            'git_info': {},
            'package_info': {}
        }
        
        try:
            # Get directory stats
            stat = os.stat(project_path)
            metadata['created_time'] = stat.st_ctime
            metadata['modified_time'] = stat.st_mtime
            
            # Calculate total size
            total_size = 0
            for root, _, files in os.walk(project_path):
                for file in files:
                    try:
                        file_path = os.path.join(root, file)
                        total_size += os.path.getsize(file_path)
                    except:
                        pass
            metadata['size_bytes'] = total_size
            
            # Git information
            git_dir = os.path.join(project_path, '.git')
            if os.path.exists(git_dir):
                metadata['git_info']['has_git'] = True
                # Could add more git info here (branch, commits, etc.)
            
            # Package information
            package_files = ['package.json', 'setup.py', 'pyproject.toml', 'pom.xml']
            for pkg_file in package_files:
                pkg_path = os.path.join(project_path, pkg_file)
                if os.path.exists(pkg_path):
                    metadata['package_info'][pkg_file] = True
        
        except Exception as e:
            self._logger.error(f"Error extracting metadata: {str(e)}")
        
        return metadata
    
    def _is_project_directory(self, directory_path: str) -> bool:
        """Check if a directory contains a project."""
        try:
            # Look for common project indicators
            project_files = [
                'package.json', 'setup.py', 'pyproject.toml', 'pom.xml',
                'build.gradle', 'Cargo.toml', 'go.mod', 'composer.json',
                'requirements.txt', 'Gemfile', 'Pipfile'
            ]
            
            for file in project_files:
                if os.path.exists(os.path.join(directory_path, file)):
                    return True
            
            # Check for source directories
            src_dirs = ['src', 'lib', 'app', 'source']
            for src_dir in src_dirs:
                src_path = os.path.join(directory_path, src_dir)
                if os.path.exists(src_path) and os.path.isdir(src_path):
                    # Check if src directory has code files
                    for root, _, files in os.walk(src_path):
                        for file in files:
                            ext = os.path.splitext(file)[1].lower()
                            if ext in ['.py', '.js', '.java', '.cs', '.cpp', '.c', '.go', '.rs']:
                                return True
            
            return False
            
        except Exception:
            return False