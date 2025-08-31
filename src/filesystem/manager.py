"""File system manager implementation for CodeMaster."""

import os
import shutil
import hashlib
import logging
from pathlib import Path
from typing import List, Dict, Optional, Set, Union, Any
from datetime import datetime
import fnmatch
import chardet

from ..core.interfaces import IFileSystemManager
from .backup import BackupManager
from .transaction import FileTransaction


class FileSystemManager(IFileSystemManager):
    """Manages all file system operations with safety mechanisms."""
    
    def __init__(self, backup_dir: Optional[str] = None, enable_backups: bool = True):
        self._logger = logging.getLogger(__name__)
        self._backup_manager = BackupManager(backup_dir) if enable_backups else None
        self._ignored_patterns: Set[str] = set()
        self._load_default_ignore_patterns()
        
    def _load_default_ignore_patterns(self) -> None:
        """Load default ignore patterns similar to gitignore."""
        default_patterns = {
            # Version control
            '.git', '.svn', '.hg', '.bzr',
            # Python
            '__pycache__', '*.pyc', '*.pyo', '*.pyd', '.Python',
            'build', 'develop-eggs', 'dist', 'downloads', 'eggs', '.eggs',
            'lib', 'lib64', 'parts', 'sdist', 'var', 'wheels',
            '*.egg-info', '.installed.cfg', '*.egg',
            # Virtual environments
            'venv', 'env', '.venv', '.env',
            # IDE
            '.vscode', '.idea', '*.swp', '*.swo', '*~',
            # OS
            '.DS_Store', 'Thumbs.db', 'desktop.ini',
            # Logs
            '*.log', 'logs',
            # Temporary files
            'tmp', 'temp', '.tmp', '.temp'
        }
        self._ignored_patterns.update(default_patterns)
    
    def create_file(self, file_path: str, content: str, encoding: str = 'utf-8', 
                   backup: bool = True) -> bool:
        """Create a new file with the given content."""
        try:
            path = Path(file_path)
            
            # Create backup if file exists and backup is enabled
            if backup and path.exists() and self._backup_manager:
                self._backup_manager.create_backup(str(path))
            
            # Ensure parent directory exists
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file with proper encoding
            with open(path, 'w', encoding=encoding) as f:
                f.write(content)
            
            self._logger.info(f"Created file: {file_path}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to create file {file_path}: {e}")
            return False
    
    def read_file(self, file_path: str, encoding: Optional[str] = None) -> Optional[str]:
        """Read file content with automatic encoding detection."""
        try:
            path = Path(file_path)
            
            if not path.exists():
                self._logger.warning(f"File does not exist: {file_path}")
                return None
            
            # Auto-detect encoding if not specified
            if encoding is None:
                with open(path, 'rb') as f:
                    raw_data = f.read()
                    detected = chardet.detect(raw_data)
                    encoding = detected.get('encoding', 'utf-8')
            
            with open(path, 'r', encoding=encoding) as f:
                content = f.read()
            
            self._logger.debug(f"Read file: {file_path} (encoding: {encoding})")
            return content
            
        except Exception as e:
            self._logger.error(f"Failed to read file {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str, encoding: str = 'utf-8',
                  backup: bool = True) -> bool:
        """Write content to an existing file."""
        return self.create_file(file_path, content, encoding, backup)
    
    def delete_file(self, file_path: str, backup: bool = True) -> bool:
        """Delete a file with optional backup."""
        try:
            path = Path(file_path)
            
            if not path.exists():
                self._logger.warning(f"File does not exist: {file_path}")
                return True
            
            # Create backup before deletion
            if backup and self._backup_manager:
                self._backup_manager.create_backup(str(path))
            
            path.unlink()
            self._logger.info(f"Deleted file: {file_path}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to delete file {file_path}: {e}")
            return False
    
    def create_directory(self, dir_path: str) -> bool:
        """Create a directory and all parent directories."""
        try:
            path = Path(dir_path)
            path.mkdir(parents=True, exist_ok=True)
            self._logger.info(f"Created directory: {dir_path}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to create directory {dir_path}: {e}")
            return False
    
    def delete_directory(self, dir_path: str, backup: bool = True) -> bool:
        """Delete a directory and all its contents."""
        try:
            path = Path(dir_path)
            
            if not path.exists():
                self._logger.warning(f"Directory does not exist: {dir_path}")
                return True
            
            # Create backup of entire directory
            if backup and self._backup_manager:
                self._backup_manager.create_backup(str(path))
            
            shutil.rmtree(path)
            self._logger.info(f"Deleted directory: {dir_path}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to delete directory {dir_path}: {e}")
            return False
    
    def copy_file(self, source: str, destination: str, backup: bool = True) -> bool:
        """Copy a file from source to destination."""
        try:
            src_path = Path(source)
            dst_path = Path(destination)
            
            if not src_path.exists():
                self._logger.error(f"Source file does not exist: {source}")
                return False
            
            # Create backup if destination exists
            if backup and dst_path.exists() and self._backup_manager:
                self._backup_manager.create_backup(str(dst_path))
            
            # Ensure destination directory exists
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.copy2(src_path, dst_path)
            self._logger.info(f"Copied file: {source} -> {destination}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to copy file {source} -> {destination}: {e}")
            return False
    
    def move_file(self, source: str, destination: str, backup: bool = True) -> bool:
        """Move a file from source to destination."""
        try:
            src_path = Path(source)
            dst_path = Path(destination)
            
            if not src_path.exists():
                self._logger.error(f"Source file does not exist: {source}")
                return False
            
            # Create backup if destination exists
            if backup and dst_path.exists() and self._backup_manager:
                self._backup_manager.create_backup(str(dst_path))
            
            # Ensure destination directory exists
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            
            shutil.move(str(src_path), str(dst_path))
            self._logger.info(f"Moved file: {source} -> {destination}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to move file {source} -> {destination}: {e}")
            return False
    
    def list_files(self, directory: str, pattern: Optional[str] = None, 
                  recursive: bool = False) -> List[str]:
        """List files in a directory with optional pattern matching."""
        try:
            path = Path(directory)
            
            if not path.exists() or not path.is_dir():
                self._logger.warning(f"Directory does not exist: {directory}")
                return []
            
            files = []
            
            if recursive:
                for file_path in path.rglob('*'):
                    if file_path.is_file() and not self._is_ignored(str(file_path)):
                        if pattern is None or fnmatch.fnmatch(file_path.name, pattern):
                            files.append(str(file_path))
            else:
                for file_path in path.iterdir():
                    if file_path.is_file() and not self._is_ignored(str(file_path)):
                        if pattern is None or fnmatch.fnmatch(file_path.name, pattern):
                            files.append(str(file_path))
            
            return sorted(files)
            
        except Exception as e:
            self._logger.error(f"Failed to list files in {directory}: {e}")
            return []
    
    def list_directories(self, directory: str, recursive: bool = False) -> List[str]:
        """List directories in a directory."""
        try:
            path = Path(directory)
            
            if not path.exists() or not path.is_dir():
                self._logger.warning(f"Directory does not exist: {directory}")
                return []
            
            directories = []
            
            if recursive:
                for dir_path in path.rglob('*'):
                    if dir_path.is_dir() and not self._is_ignored(str(dir_path)):
                        directories.append(str(dir_path))
            else:
                for dir_path in path.iterdir():
                    if dir_path.is_dir() and not self._is_ignored(str(dir_path)):
                        directories.append(str(dir_path))
            
            return sorted(directories)
            
        except Exception as e:
            self._logger.error(f"Failed to list directories in {directory}: {e}")
            return []
    
    def get_file_info(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a file."""
        try:
            path = Path(file_path)
            
            if not path.exists():
                return None
            
            stat = path.stat()
            
            info = {
                'path': str(path.absolute()),
                'name': path.name,
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime),
                'modified': datetime.fromtimestamp(stat.st_mtime),
                'accessed': datetime.fromtimestamp(stat.st_atime),
                'is_file': path.is_file(),
                'is_directory': path.is_dir(),
                'is_symlink': path.is_symlink(),
                'permissions': oct(stat.st_mode)[-3:],
            }
            
            # Add file hash for files
            if path.is_file():
                info['hash'] = self._calculate_file_hash(str(path))
                
                # Detect encoding
                with open(path, 'rb') as f:
                    raw_data = f.read(1024)  # Read first 1KB for detection
                    detected = chardet.detect(raw_data)
                    info['encoding'] = detected.get('encoding')
                    info['encoding_confidence'] = detected.get('confidence')
            
            return info
            
        except Exception as e:
            self._logger.error(f"Failed to get file info for {file_path}: {e}")
            return None
    
    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA256 hash of a file."""
        try:
            hash_sha256 = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception:
            return ""
    
    def normalize_path(self, path: str) -> str:
        """Normalize a file path for the current OS."""
        return str(Path(path).resolve())
    
    def resolve_path(self, path: str, base_path: Optional[str] = None) -> str:
        """Resolve a relative path against a base path."""
        if base_path:
            return str(Path(base_path) / path)
        return str(Path(path).resolve())
    
    def is_safe_path(self, path: str, allowed_base: str) -> bool:
        """Check if a path is safe (within allowed base directory)."""
        try:
            resolved_path = Path(path).resolve()
            allowed_base_path = Path(allowed_base).resolve()
            
            # Check if the resolved path is within the allowed base
            return str(resolved_path).startswith(str(allowed_base_path))
            
        except Exception:
            return False
    
    def add_ignore_pattern(self, pattern: str) -> None:
        """Add a pattern to ignore list."""
        self._ignored_patterns.add(pattern)
    
    def remove_ignore_pattern(self, pattern: str) -> None:
        """Remove a pattern from ignore list."""
        self._ignored_patterns.discard(pattern)
    
    def _is_ignored(self, path: str) -> bool:
        """Check if a path should be ignored."""
        path_obj = Path(path)
        
        # Check each part of the path against ignore patterns
        for part in path_obj.parts:
            for pattern in self._ignored_patterns:
                if fnmatch.fnmatch(part, pattern):
                    return True
        
        # Check the full filename against patterns
        for pattern in self._ignored_patterns:
            if fnmatch.fnmatch(path_obj.name, pattern):
                return True
        
        return False
    
    def create_transaction(self) -> 'FileTransaction':
        """Create a new file transaction for atomic operations."""
        return FileTransaction(self)
    
    def scan_project_structure(self, directory: str) -> Dict[str, Any]:
        """Scan and analyze project structure."""
        try:
            path = Path(directory)
            
            if not path.exists() or not path.is_dir():
                return {}
            
            structure = {
                'root': str(path.absolute()),
                'files': [],
                'directories': [],
                'total_files': 0,
                'total_size': 0,
                'file_types': {},
                'languages': set(),
                'config_files': [],
                'build_files': []
            }
            
            # Language detection patterns
            language_patterns = {
                'python': ['*.py', '*.pyw'],
                'javascript': ['*.js', '*.jsx', '*.mjs'],
                'typescript': ['*.ts', '*.tsx'],
                'java': ['*.java'],
                'c++': ['*.cpp', '*.cxx', '*.cc', '*.hpp', '*.hxx'],
                'c': ['*.c', '*.h'],
                'go': ['*.go'],
                'rust': ['*.rs'],
                'php': ['*.php'],
                'ruby': ['*.rb'],
                'swift': ['*.swift'],
                'kotlin': ['*.kt', '*.kts']
            }
            
            # Config file patterns
            config_patterns = [
                'package.json', 'requirements.txt', 'Pipfile', 'poetry.lock',
                'Cargo.toml', 'go.mod', 'pom.xml', 'build.gradle',
                '.gitignore', '.dockerignore', 'Dockerfile',
                'tsconfig.json', 'webpack.config.js', '.eslintrc*',
                'setup.py', 'setup.cfg', 'pyproject.toml'
            ]
            
            for file_path in path.rglob('*'):
                if self._is_ignored(str(file_path)):
                    continue
                
                if file_path.is_file():
                    rel_path = file_path.relative_to(path)
                    structure['files'].append(str(rel_path))
                    structure['total_files'] += 1
                    
                    # File size
                    try:
                        size = file_path.stat().st_size
                        structure['total_size'] += size
                    except Exception:
                        pass
                    
                    # File extension
                    ext = file_path.suffix.lower()
                    if ext:
                        structure['file_types'][ext] = structure['file_types'].get(ext, 0) + 1
                    
                    # Language detection
                    for lang, patterns in language_patterns.items():
                        for pattern in patterns:
                            if fnmatch.fnmatch(file_path.name, pattern):
                                structure['languages'].add(lang)
                                break
                    
                    # Config files
                    for pattern in config_patterns:
                        if fnmatch.fnmatch(file_path.name, pattern):
                            structure['config_files'].append(str(rel_path))
                            break
                
                elif file_path.is_dir():
                    rel_path = file_path.relative_to(path)
                    structure['directories'].append(str(rel_path))
            
            # Convert set to list for JSON serialization
            structure['languages'] = list(structure['languages'])
            
            return structure
            
        except Exception as e:
            self._logger.error(f"Failed to scan project structure in {directory}: {e}")
            return {}
    
    @property
    def backup_manager(self) -> Optional['BackupManager']:
        """Get the backup manager instance."""
        return self._backup_manager