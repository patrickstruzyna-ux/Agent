"""File system management components for CodeMaster."""

from .manager import FileSystemManager
from .backup import BackupManager
from .transaction import FileTransaction
from .watcher import FileWatcher, FileEvent, FileEventType

__all__ = [
    'FileSystemManager',
    'BackupManager', 
    'FileTransaction',
    'FileWatcher',
    'FileEvent',
    'FileEventType'
]