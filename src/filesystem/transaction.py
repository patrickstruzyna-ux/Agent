"""File transaction system for atomic operations."""

import logging
import tempfile
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum


class OperationType(Enum):
    """Types of file operations."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    MOVE = "move"
    COPY = "copy"


@dataclass
class FileOperation:
    """Represents a single file operation."""
    operation_type: OperationType
    target_path: str
    content: Optional[str] = None
    source_path: Optional[str] = None
    backup_path: Optional[str] = None
    encoding: str = 'utf-8'
    completed: bool = False


class FileTransaction:
    """Manages atomic file operations with rollback capability."""
    
    def __init__(self, file_manager: 'FileSystemManager'):
        self._logger = logging.getLogger(__name__)
        self._file_manager = file_manager
        self._operations: List[FileOperation] = []
        self._temp_dir: Optional[Path] = None
        self._committed = False
        self._rolled_back = False
    
    def __enter__(self):
        """Context manager entry."""
        self._temp_dir = Path(tempfile.mkdtemp(prefix='codemaster_tx_'))
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with automatic rollback on exception."""
        if exc_type is not None and not self._committed:
            self.rollback()
        
        # Clean up temporary directory
        if self._temp_dir and self._temp_dir.exists():
            import shutil
            try:
                shutil.rmtree(self._temp_dir)
            except Exception as e:
                self._logger.warning(f"Failed to clean up temp directory: {e}")
    
    def create_file(self, file_path: str, content: str, encoding: str = 'utf-8') -> 'FileTransaction':
        """Add a file creation operation to the transaction."""
        operation = FileOperation(
            operation_type=OperationType.CREATE,
            target_path=file_path,
            content=content,
            encoding=encoding
        )
        self._operations.append(operation)
        return self
    
    def update_file(self, file_path: str, content: str, encoding: str = 'utf-8') -> 'FileTransaction':
        """Add a file update operation to the transaction."""
        operation = FileOperation(
            operation_type=OperationType.UPDATE,
            target_path=file_path,
            content=content,
            encoding=encoding
        )
        self._operations.append(operation)
        return self
    
    def delete_file(self, file_path: str) -> 'FileTransaction':
        """Add a file deletion operation to the transaction."""
        operation = FileOperation(
            operation_type=OperationType.DELETE,
            target_path=file_path
        )
        self._operations.append(operation)
        return self
    
    def move_file(self, source_path: str, target_path: str) -> 'FileTransaction':
        """Add a file move operation to the transaction."""
        operation = FileOperation(
            operation_type=OperationType.MOVE,
            source_path=source_path,
            target_path=target_path
        )
        self._operations.append(operation)
        return self
    
    def copy_file(self, source_path: str, target_path: str) -> 'FileTransaction':
        """Add a file copy operation to the transaction."""
        operation = FileOperation(
            operation_type=OperationType.COPY,
            source_path=source_path,
            target_path=target_path
        )
        self._operations.append(operation)
        return self
    
    def commit(self) -> bool:
        """Execute all operations atomically."""
        if self._committed:
            self._logger.warning("Transaction already committed")
            return True
        
        if self._rolled_back:
            self._logger.error("Cannot commit a rolled back transaction")
            return False
        
        try:
            # Phase 1: Prepare all operations (create backups, validate)
            if not self._prepare_operations():
                self.rollback()
                return False
            
            # Phase 2: Execute all operations
            if not self._execute_operations():
                self.rollback()
                return False
            
            self._committed = True
            self._logger.info(f"Transaction committed successfully with {len(self._operations)} operations")
            return True
            
        except Exception as e:
            self._logger.error(f"Transaction commit failed: {e}")
            self.rollback()
            return False
    
    def rollback(self) -> bool:
        """Rollback all completed operations."""
        if self._rolled_back:
            self._logger.warning("Transaction already rolled back")
            return True
        
        try:
            # Rollback operations in reverse order
            for operation in reversed(self._operations):
                if operation.completed:
                    self._rollback_operation(operation)
            
            self._rolled_back = True
            self._logger.info(f"Transaction rolled back successfully")
            return True
            
        except Exception as e:
            self._logger.error(f"Transaction rollback failed: {e}")
            return False
    
    def _prepare_operations(self) -> bool:
        """Prepare all operations by creating backups and validating."""
        for operation in self._operations:
            try:
                if operation.operation_type in [OperationType.UPDATE, OperationType.DELETE]:
                    # Create backup for existing files
                    target_path = Path(operation.target_path)
                    if target_path.exists():
                        backup_path = self._create_backup(operation.target_path)
                        operation.backup_path = backup_path
                
                elif operation.operation_type == OperationType.MOVE:
                    # Validate source exists
                    source_path = Path(operation.source_path)
                    if not source_path.exists():
                        self._logger.error(f"Source file does not exist: {operation.source_path}")
                        return False
                    
                    # Create backup if target exists
                    target_path = Path(operation.target_path)
                    if target_path.exists():
                        backup_path = self._create_backup(operation.target_path)
                        operation.backup_path = backup_path
                
                elif operation.operation_type == OperationType.COPY:
                    # Validate source exists
                    source_path = Path(operation.source_path)
                    if not source_path.exists():
                        self._logger.error(f"Source file does not exist: {operation.source_path}")
                        return False
                    
                    # Create backup if target exists
                    target_path = Path(operation.target_path)
                    if target_path.exists():
                        backup_path = self._create_backup(operation.target_path)
                        operation.backup_path = backup_path
                
                # Validate target directory can be created
                target_path = Path(operation.target_path)
                if not self._file_manager.is_safe_path(str(target_path), str(Path.cwd())):
                    self._logger.error(f"Unsafe target path: {operation.target_path}")
                    return False
                
            except Exception as e:
                self._logger.error(f"Failed to prepare operation {operation.operation_type}: {e}")
                return False
        
        return True
    
    def _execute_operations(self) -> bool:
        """Execute all prepared operations."""
        for operation in self._operations:
            try:
                success = False
                
                if operation.operation_type == OperationType.CREATE:
                    success = self._file_manager.create_file(
                        operation.target_path, 
                        operation.content, 
                        operation.encoding,
                        backup=False  # We handle backups in transaction
                    )
                
                elif operation.operation_type == OperationType.UPDATE:
                    success = self._file_manager.write_file(
                        operation.target_path, 
                        operation.content, 
                        operation.encoding,
                        backup=False  # We handle backups in transaction
                    )
                
                elif operation.operation_type == OperationType.DELETE:
                    success = self._file_manager.delete_file(
                        operation.target_path,
                        backup=False  # We handle backups in transaction
                    )
                
                elif operation.operation_type == OperationType.MOVE:
                    success = self._file_manager.move_file(
                        operation.source_path,
                        operation.target_path,
                        backup=False  # We handle backups in transaction
                    )
                
                elif operation.operation_type == OperationType.COPY:
                    success = self._file_manager.copy_file(
                        operation.source_path,
                        operation.target_path,
                        backup=False  # We handle backups in transaction
                    )
                
                if not success:
                    self._logger.error(f"Failed to execute operation {operation.operation_type} on {operation.target_path}")
                    return False
                
                operation.completed = True
                
            except Exception as e:
                self._logger.error(f"Exception during operation {operation.operation_type}: {e}")
                return False
        
        return True
    
    def _rollback_operation(self, operation: FileOperation) -> None:
        """Rollback a single operation."""
        try:
            if operation.operation_type == OperationType.CREATE:
                # Remove created file
                target_path = Path(operation.target_path)
                if target_path.exists():
                    target_path.unlink()
            
            elif operation.operation_type == OperationType.UPDATE:
                # Restore from backup
                if operation.backup_path:
                    self._restore_backup(operation.backup_path, operation.target_path)
            
            elif operation.operation_type == OperationType.DELETE:
                # Restore from backup
                if operation.backup_path:
                    self._restore_backup(operation.backup_path, operation.target_path)
            
            elif operation.operation_type == OperationType.MOVE:
                # Move back to original location
                target_path = Path(operation.target_path)
                source_path = Path(operation.source_path)
                
                if target_path.exists():
                    # If target exists, move it back to source
                    if not source_path.exists():
                        target_path.rename(source_path)
                    
                    # Restore original target if backup exists
                    if operation.backup_path:
                        self._restore_backup(operation.backup_path, operation.target_path)
            
            elif operation.operation_type == OperationType.COPY:
                # Remove copied file and restore original target if backup exists
                target_path = Path(operation.target_path)
                if target_path.exists():
                    target_path.unlink()
                
                if operation.backup_path:
                    self._restore_backup(operation.backup_path, operation.target_path)
            
        except Exception as e:
            self._logger.error(f"Failed to rollback operation {operation.operation_type}: {e}")
    
    def _create_backup(self, file_path: str) -> str:
        """Create a backup of a file in the transaction temp directory."""
        source_path = Path(file_path)
        backup_name = f"{source_path.name}_{len(self._operations)}"
        backup_path = self._temp_dir / backup_name
        
        import shutil
        if source_path.is_file():
            shutil.copy2(source_path, backup_path)
        elif source_path.is_dir():
            shutil.copytree(source_path, backup_path)
        
        return str(backup_path)
    
    def _restore_backup(self, backup_path: str, target_path: str) -> None:
        """Restore a file from backup."""
        backup = Path(backup_path)
        target = Path(target_path)
        
        # Ensure target directory exists
        target.parent.mkdir(parents=True, exist_ok=True)
        
        import shutil
        if backup.is_file():
            shutil.copy2(backup, target)
        elif backup.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(backup, target)
    
    @property
    def operation_count(self) -> int:
        """Get the number of operations in this transaction."""
        return len(self._operations)
    
    @property
    def is_committed(self) -> bool:
        """Check if transaction is committed."""
        return self._committed
    
    @property
    def is_rolled_back(self) -> bool:
        """Check if transaction is rolled back."""
        return self._rolled_back
    
    def get_operations_summary(self) -> List[Dict[str, Any]]:
        """Get a summary of all operations in the transaction."""
        summary = []
        for i, op in enumerate(self._operations):
            summary.append({
                'index': i,
                'type': op.operation_type.value,
                'target': op.target_path,
                'source': op.source_path,
                'completed': op.completed,
                'has_backup': op.backup_path is not None
            })
        return summary