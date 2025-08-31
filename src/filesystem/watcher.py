"""File system watcher for monitoring changes."""

import logging
import threading
import time
from pathlib import Path
from typing import Dict, Set, Optional, Callable, Any, List
from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class FileEventType(Enum):
    """Types of file system events."""
    CREATED = "created"
    MODIFIED = "modified"
    DELETED = "deleted"
    MOVED = "moved"


@dataclass
class FileEvent:
    """Represents a file system event."""
    event_type: FileEventType
    file_path: str
    timestamp: datetime
    old_path: Optional[str] = None  # For move events
    file_size: Optional[int] = None
    file_hash: Optional[str] = None


class FileWatcher:
    """Monitors file system changes in specified directories."""
    
    def __init__(self, poll_interval: float = 1.0):
        self._logger = logging.getLogger(__name__)
        self._poll_interval = poll_interval
        self._watched_paths: Dict[str, Dict[str, Any]] = {}
        self._file_states: Dict[str, Dict[str, Any]] = {}
        self._event_handlers: List[Callable[[FileEvent], None]] = []
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()
        
        # Ignore patterns (similar to gitignore)
        self._ignore_patterns: Set[str] = {
            '__pycache__', '*.pyc', '*.pyo', '*.pyd',
            '.git', '.svn', '.hg',
            '*.tmp', '*.temp', '*~',
            '.DS_Store', 'Thumbs.db'
        }
    
    def add_watch(self, path: str, recursive: bool = True, 
                  include_patterns: Optional[List[str]] = None,
                  exclude_patterns: Optional[List[str]] = None) -> bool:
        """Add a path to watch for changes."""
        try:
            watch_path = Path(path).resolve()
            
            if not watch_path.exists():
                self._logger.error(f"Path does not exist: {path}")
                return False
            
            with self._lock:
                watch_config = {
                    'path': str(watch_path),
                    'recursive': recursive,
                    'include_patterns': include_patterns or [],
                    'exclude_patterns': exclude_patterns or [],
                    'added_at': datetime.now()
                }
                
                self._watched_paths[str(watch_path)] = watch_config
                
                # Initialize file states for this path
                self._scan_and_update_states(str(watch_path), recursive)
            
            self._logger.info(f"Added watch for: {path} (recursive: {recursive})")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to add watch for {path}: {e}")
            return False
    
    def remove_watch(self, path: str) -> bool:
        """Remove a path from watching."""
        try:
            watch_path = str(Path(path).resolve())
            
            with self._lock:
                if watch_path in self._watched_paths:
                    del self._watched_paths[watch_path]
                    
                    # Remove file states for this path
                    paths_to_remove = [p for p in self._file_states.keys() 
                                     if p.startswith(watch_path)]
                    for p in paths_to_remove:
                        del self._file_states[p]
                    
                    self._logger.info(f"Removed watch for: {path}")
                    return True
                else:
                    self._logger.warning(f"Path not being watched: {path}")
                    return False
            
        except Exception as e:
            self._logger.error(f"Failed to remove watch for {path}: {e}")
            return False
    
    def add_event_handler(self, handler: Callable[[FileEvent], None]) -> None:
        """Add an event handler function."""
        with self._lock:
            self._event_handlers.append(handler)
    
    def remove_event_handler(self, handler: Callable[[FileEvent], None]) -> None:
        """Remove an event handler function."""
        with self._lock:
            if handler in self._event_handlers:
                self._event_handlers.remove(handler)
    
    def start(self) -> bool:
        """Start watching for file changes."""
        if self._running:
            self._logger.warning("File watcher is already running")
            return True
        
        try:
            self._running = True
            self._thread = threading.Thread(target=self._watch_loop, daemon=True)
            self._thread.start()
            
            self._logger.info("File watcher started")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to start file watcher: {e}")
            self._running = False
            return False
    
    def stop(self) -> bool:
        """Stop watching for file changes."""
        if not self._running:
            self._logger.warning("File watcher is not running")
            return True
        
        try:
            self._running = False
            
            if self._thread and self._thread.is_alive():
                self._thread.join(timeout=5.0)
                
                if self._thread.is_alive():
                    self._logger.warning("File watcher thread did not stop gracefully")
            
            self._logger.info("File watcher stopped")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to stop file watcher: {e}")
            return False
    
    def _watch_loop(self) -> None:
        """Main watching loop that runs in a separate thread."""
        while self._running:
            try:
                self._check_for_changes()
                time.sleep(self._poll_interval)
            except Exception as e:
                self._logger.error(f"Error in watch loop: {e}")
                time.sleep(self._poll_interval)
    
    def _check_for_changes(self) -> None:
        """Check all watched paths for changes."""
        with self._lock:
            for watch_path, config in self._watched_paths.items():
                try:
                    self._check_path_changes(watch_path, config['recursive'])
                except Exception as e:
                    self._logger.error(f"Error checking changes in {watch_path}: {e}")
    
    def _check_path_changes(self, watch_path: str, recursive: bool) -> None:
        """Check for changes in a specific path."""
        path = Path(watch_path)
        
        if not path.exists():
            # Path was deleted
            if watch_path in self._file_states:
                self._emit_event(FileEvent(
                    event_type=FileEventType.DELETED,
                    file_path=watch_path,
                    timestamp=datetime.now()
                ))
                del self._file_states[watch_path]
            return
        
        # Get current files
        current_files = set()
        
        if path.is_file():
            current_files.add(str(path))
        elif path.is_dir():
            if recursive:
                for file_path in path.rglob('*'):
                    if file_path.is_file() and not self._should_ignore(str(file_path)):
                        current_files.add(str(file_path))
            else:
                for file_path in path.iterdir():
                    if file_path.is_file() and not self._should_ignore(str(file_path)):
                        current_files.add(str(file_path))
        
        # Get previously known files for this watch path
        known_files = set(p for p in self._file_states.keys() 
                         if p.startswith(watch_path))
        
        # Check for new files
        new_files = current_files - known_files
        for file_path in new_files:
            self._add_file_state(file_path)
            self._emit_event(FileEvent(
                event_type=FileEventType.CREATED,
                file_path=file_path,
                timestamp=datetime.now(),
                file_size=self._get_file_size(file_path)
            ))
        
        # Check for deleted files
        deleted_files = known_files - current_files
        for file_path in deleted_files:
            if file_path in self._file_states:
                del self._file_states[file_path]
            self._emit_event(FileEvent(
                event_type=FileEventType.DELETED,
                file_path=file_path,
                timestamp=datetime.now()
            ))
        
        # Check for modified files
        for file_path in current_files & known_files:
            if self._is_file_modified(file_path):
                self._update_file_state(file_path)
                self._emit_event(FileEvent(
                    event_type=FileEventType.MODIFIED,
                    file_path=file_path,
                    timestamp=datetime.now(),
                    file_size=self._get_file_size(file_path)
                ))
    
    def _scan_and_update_states(self, watch_path: str, recursive: bool) -> None:
        """Scan a path and update file states."""
        path = Path(watch_path)
        
        if not path.exists():
            return
        
        if path.is_file():
            self._add_file_state(str(path))
        elif path.is_dir():
            if recursive:
                for file_path in path.rglob('*'):
                    if file_path.is_file() and not self._should_ignore(str(file_path)):
                        self._add_file_state(str(file_path))
            else:
                for file_path in path.iterdir():
                    if file_path.is_file() and not self._should_ignore(str(file_path)):
                        self._add_file_state(str(file_path))
    
    def _add_file_state(self, file_path: str) -> None:
        """Add or update file state information."""
        try:
            path = Path(file_path)
            if path.exists() and path.is_file():
                stat = path.stat()
                self._file_states[file_path] = {
                    'size': stat.st_size,
                    'mtime': stat.st_mtime,
                    'ctime': stat.st_ctime
                }
        except Exception as e:
            self._logger.debug(f"Failed to add file state for {file_path}: {e}")
    
    def _update_file_state(self, file_path: str) -> None:
        """Update file state information."""
        self._add_file_state(file_path)
    
    def _is_file_modified(self, file_path: str) -> bool:
        """Check if a file has been modified since last check."""
        try:
            path = Path(file_path)
            if not path.exists() or not path.is_file():
                return False
            
            if file_path not in self._file_states:
                return True
            
            stat = path.stat()
            old_state = self._file_states[file_path]
            
            return (stat.st_size != old_state['size'] or 
                   stat.st_mtime != old_state['mtime'])
            
        except Exception:
            return False
    
    def _get_file_size(self, file_path: str) -> Optional[int]:
        """Get file size safely."""
        try:
            return Path(file_path).stat().st_size
        except Exception:
            return None
    
    def _should_ignore(self, file_path: str) -> bool:
        """Check if a file should be ignored based on patterns."""
        path = Path(file_path)
        
        # Check against ignore patterns
        for pattern in self._ignore_patterns:
            import fnmatch
            if fnmatch.fnmatch(path.name, pattern):
                return True
            
            # Check each part of the path
            for part in path.parts:
                if fnmatch.fnmatch(part, pattern):
                    return True
        
        return False
    
    def _emit_event(self, event: FileEvent) -> None:
        """Emit a file system event to all handlers."""
        for handler in self._event_handlers:
            try:
                handler(event)
            except Exception as e:
                self._logger.error(f"Error in event handler: {e}")
    
    def add_ignore_pattern(self, pattern: str) -> None:
        """Add a pattern to ignore list."""
        with self._lock:
            self._ignore_patterns.add(pattern)
    
    def remove_ignore_pattern(self, pattern: str) -> None:
        """Remove a pattern from ignore list."""
        with self._lock:
            self._ignore_patterns.discard(pattern)
    
    def get_watched_paths(self) -> List[str]:
        """Get list of currently watched paths."""
        with self._lock:
            return list(self._watched_paths.keys())
    
    def get_file_count(self) -> int:
        """Get the number of files being monitored."""
        with self._lock:
            return len(self._file_states)
    
    def is_running(self) -> bool:
        """Check if the watcher is currently running."""
        return self._running
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get watcher statistics."""
        with self._lock:
            return {
                'running': self._running,
                'watched_paths_count': len(self._watched_paths),
                'monitored_files_count': len(self._file_states),
                'poll_interval': self._poll_interval,
                'event_handlers_count': len(self._event_handlers),
                'ignore_patterns_count': len(self._ignore_patterns)
            }