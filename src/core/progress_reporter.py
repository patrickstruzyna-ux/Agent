"""Live Status and Progress Reporting System.

This module provides real-time status updates and progress tracking for long-running operations.
It includes console-based visualization, structured logging, operation cancellation,
time estimation, and multi-operation tracking capabilities.
"""

import time
import threading
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any, Union
from enum import Enum
from datetime import datetime, timedelta
import sys
import os


class OperationStatus(Enum):
    """Status of an operation."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class ProgressLevel(Enum):
    """Progress reporting levels."""
    SILENT = "silent"
    MINIMAL = "minimal"
    NORMAL = "normal"
    VERBOSE = "verbose"
    DEBUG = "debug"


@dataclass
class OperationProgress:
    """Progress information for an operation."""
    operation_id: str
    title: str
    description: str = ""
    current: int = 0
    total: int = 100
    status: OperationStatus = OperationStatus.PENDING
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    sub_operations: List[str] = field(default_factory=list)
    parent_operation: Optional[str] = None
    
    @property
    def percentage(self) -> float:
        """Calculate completion percentage."""
        if self.total <= 0:
            return 0.0
        return min(100.0, (self.current / self.total) * 100.0)
    
    @property
    def elapsed_time(self) -> Optional[timedelta]:
        """Calculate elapsed time."""
        if not self.start_time:
            return None
        end = self.end_time or datetime.now()
        return end - self.start_time
    
    @property
    def estimated_remaining(self) -> Optional[timedelta]:
        """Estimate remaining time based on current progress."""
        if not self.start_time or self.current <= 0 or self.percentage >= 100:
            return None
        
        elapsed = self.elapsed_time
        if not elapsed:
            return None
        
        rate = self.current / elapsed.total_seconds()
        remaining_items = self.total - self.current
        estimated_seconds = remaining_items / rate if rate > 0 else 0
        
        return timedelta(seconds=estimated_seconds)


class IProgressReporter(ABC):
    """Interface for progress reporting implementations."""
    
    @abstractmethod
    def start_operation(self, operation_id: str, title: str, total: int = 100, 
                       description: str = "", parent_id: Optional[str] = None) -> None:
        """Start tracking a new operation."""
        pass
    
    @abstractmethod
    def update_progress(self, operation_id: str, current: int, 
                       message: Optional[str] = None) -> None:
        """Update progress for an operation."""
        pass
    
    @abstractmethod
    def complete_operation(self, operation_id: str, message: Optional[str] = None) -> None:
        """Mark an operation as completed."""
        pass
    
    @abstractmethod
    def fail_operation(self, operation_id: str, error_message: str) -> None:
        """Mark an operation as failed."""
        pass
    
    @abstractmethod
    def cancel_operation(self, operation_id: str, message: Optional[str] = None) -> None:
        """Cancel an operation."""
        pass
    
    @abstractmethod
    def get_operation_status(self, operation_id: str) -> Optional[OperationProgress]:
        """Get current status of an operation."""
        pass


class ConsoleProgressReporter(IProgressReporter):
    """Console-based progress reporter with visual progress bars."""
    
    def __init__(self, level: ProgressLevel = ProgressLevel.NORMAL, 
                 width: int = 50, show_eta: bool = True):
        self.level = level
        self.width = width
        self.show_eta = show_eta
        self.operations: Dict[str, OperationProgress] = {}
        self.lock = threading.Lock()
        self.logger = logging.getLogger(__name__)
        self._last_output_lines = 0
        
    def start_operation(self, operation_id: str, title: str, total: int = 100,
                       description: str = "", parent_id: Optional[str] = None) -> None:
        """Start tracking a new operation."""
        with self.lock:
            operation = OperationProgress(
                operation_id=operation_id,
                title=title,
                description=description,
                total=total,
                status=OperationStatus.RUNNING,
                start_time=datetime.now(),
                parent_operation=parent_id
            )
            
            self.operations[operation_id] = operation
            
            # Add to parent's sub-operations if applicable
            if parent_id and parent_id in self.operations:
                self.operations[parent_id].sub_operations.append(operation_id)
            
            if self.level != ProgressLevel.SILENT:
                self._log_operation_start(operation)
                self._render_progress()
    
    def update_progress(self, operation_id: str, current: int,
                       message: Optional[str] = None) -> None:
        """Update progress for an operation."""
        with self.lock:
            if operation_id not in self.operations:
                return
            
            operation = self.operations[operation_id]
            operation.current = min(current, operation.total)
            
            if message:
                operation.metadata['last_message'] = message
            
            if self.level in [ProgressLevel.NORMAL, ProgressLevel.VERBOSE, ProgressLevel.DEBUG]:
                self._render_progress()
            
            if message and self.level == ProgressLevel.VERBOSE:
                self.logger.info(f"[{operation_id}] {message}")
    
    def complete_operation(self, operation_id: str, message: Optional[str] = None) -> None:
        """Mark an operation as completed."""
        with self.lock:
            if operation_id not in self.operations:
                return
            
            operation = self.operations[operation_id]
            operation.status = OperationStatus.COMPLETED
            operation.current = operation.total
            operation.end_time = datetime.now()
            
            if message:
                operation.metadata['completion_message'] = message
            
            if self.level != ProgressLevel.SILENT:
                self._log_operation_complete(operation)
                self._render_progress()
    
    def fail_operation(self, operation_id: str, error_message: str) -> None:
        """Mark an operation as failed."""
        with self.lock:
            if operation_id not in self.operations:
                return
            
            operation = self.operations[operation_id]
            operation.status = OperationStatus.FAILED
            operation.error_message = error_message
            operation.end_time = datetime.now()
            
            if self.level != ProgressLevel.SILENT:
                self._log_operation_error(operation)
                self._render_progress()
    
    def cancel_operation(self, operation_id: str, message: Optional[str] = None) -> None:
        """Cancel an operation."""
        with self.lock:
            if operation_id not in self.operations:
                return
            
            operation = self.operations[operation_id]
            operation.status = OperationStatus.CANCELLED
            operation.end_time = datetime.now()
            
            if message:
                operation.metadata['cancellation_message'] = message
            
            # Cancel all sub-operations
            for sub_id in operation.sub_operations:
                if sub_id in self.operations:
                    self.cancel_operation(sub_id, "Parent operation cancelled")
            
            if self.level != ProgressLevel.SILENT:
                self._log_operation_cancelled(operation)
                self._render_progress()
    
    def get_operation_status(self, operation_id: str) -> Optional[OperationProgress]:
        """Get current status of an operation."""
        with self.lock:
            return self.operations.get(operation_id)
    
    def get_all_operations(self) -> Dict[str, OperationProgress]:
        """Get all tracked operations."""
        with self.lock:
            return self.operations.copy()
    
    def _render_progress(self) -> None:
        """Render progress bars to console."""
        if self.level == ProgressLevel.SILENT:
            return
        
        # Clear previous output
        if self._last_output_lines > 0:
            for _ in range(self._last_output_lines):
                sys.stdout.write('\033[F\033[K')  # Move up and clear line
        
        lines = []
        
        # Show only top-level operations (no parent)
        top_level_ops = [op for op in self.operations.values() if not op.parent_operation]
        
        for operation in top_level_ops:
            lines.extend(self._format_operation_display(operation))
        
        output = '\n'.join(lines)
        if output:
            print(output)
        
        self._last_output_lines = len(lines)
    
    def _format_operation_display(self, operation: OperationProgress, indent: int = 0) -> List[str]:
        """Format operation display with progress bar."""
        lines = []
        prefix = "  " * indent
        
        # Status indicator
        status_char = {
            OperationStatus.RUNNING: "⏳",
            OperationStatus.COMPLETED: "✅",
            OperationStatus.FAILED: "❌",
            OperationStatus.CANCELLED: "🚫",
            OperationStatus.PAUSED: "⏸️"
        }.get(operation.status, "❓")
        
        # Progress bar
        filled = int(operation.percentage * self.width / 100)
        bar = "█" * filled + "░" * (self.width - filled)
        
        # Time information
        time_info = ""
        if self.show_eta and operation.status == OperationStatus.RUNNING:
            if operation.estimated_remaining:
                eta = operation.estimated_remaining
                time_info = f" ETA: {self._format_timedelta(eta)}"
            elif operation.elapsed_time:
                elapsed = operation.elapsed_time
                time_info = f" Elapsed: {self._format_timedelta(elapsed)}"
        
        # Main operation line
        line = f"{prefix}{status_char} {operation.title} [{bar}] {operation.percentage:.1f}%{time_info}"
        lines.append(line)
        
        # Description or last message
        if operation.description and self.level in [ProgressLevel.VERBOSE, ProgressLevel.DEBUG]:
            lines.append(f"{prefix}   {operation.description}")
        
        last_message = operation.metadata.get('last_message')
        if last_message and self.level == ProgressLevel.VERBOSE:
            lines.append(f"{prefix}   {last_message}")
        
        # Sub-operations
        if operation.sub_operations and self.level in [ProgressLevel.VERBOSE, ProgressLevel.DEBUG]:
            for sub_id in operation.sub_operations:
                if sub_id in self.operations:
                    sub_op = self.operations[sub_id]
                    lines.extend(self._format_operation_display(sub_op, indent + 1))
        
        return lines
    
    def _format_timedelta(self, td: timedelta) -> str:
        """Format timedelta for display."""
        total_seconds = int(td.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"
    
    def _log_operation_start(self, operation: OperationProgress) -> None:
        """Log operation start."""
        self.logger.info(f"Started operation: {operation.title} [{operation.operation_id}]")
    
    def _log_operation_complete(self, operation: OperationProgress) -> None:
        """Log operation completion."""
        elapsed = operation.elapsed_time
        elapsed_str = self._format_timedelta(elapsed) if elapsed else "unknown"
        self.logger.info(f"Completed operation: {operation.title} [{operation.operation_id}] in {elapsed_str}")
    
    def _log_operation_error(self, operation: OperationProgress) -> None:
        """Log operation error."""
        self.logger.error(f"Failed operation: {operation.title} [{operation.operation_id}] - {operation.error_message}")
    
    def _log_operation_cancelled(self, operation: OperationProgress) -> None:
        """Log operation cancellation."""
        self.logger.warning(f"Cancelled operation: {operation.title} [{operation.operation_id}]")


class MultiOperationProgressManager:
    """Manager for tracking multiple concurrent operations."""
    
    def __init__(self, reporter: IProgressReporter):
        self.reporter = reporter
        self.operation_callbacks: Dict[str, List[Callable]] = {}
        self.cancellation_tokens: Dict[str, threading.Event] = {}
        self.lock = threading.Lock()
    
    def create_operation(self, operation_id: str, title: str, total: int = 100,
                        description: str = "", parent_id: Optional[str] = None) -> 'OperationContext':
        """Create a new operation context."""
        with self.lock:
            self.cancellation_tokens[operation_id] = threading.Event()
        
        self.reporter.start_operation(operation_id, title, total, description, parent_id)
        return OperationContext(self, operation_id)
    
    def update_operation(self, operation_id: str, current: int, message: Optional[str] = None) -> None:
        """Update operation progress."""
        self.reporter.update_progress(operation_id, current, message)
        self._trigger_callbacks(operation_id, 'progress', current, message)
    
    def complete_operation(self, operation_id: str, message: Optional[str] = None) -> None:
        """Complete an operation."""
        self.reporter.complete_operation(operation_id, message)
        self._trigger_callbacks(operation_id, 'complete', message)
        self._cleanup_operation(operation_id)
    
    def fail_operation(self, operation_id: str, error_message: str) -> None:
        """Fail an operation."""
        self.reporter.fail_operation(operation_id, error_message)
        self._trigger_callbacks(operation_id, 'error', error_message)
        self._cleanup_operation(operation_id)
    
    def cancel_operation(self, operation_id: str, message: Optional[str] = None) -> None:
        """Cancel an operation."""
        with self.lock:
            if operation_id in self.cancellation_tokens:
                self.cancellation_tokens[operation_id].set()
        
        self.reporter.cancel_operation(operation_id, message)
        self._trigger_callbacks(operation_id, 'cancel', message)
        self._cleanup_operation(operation_id)
    
    def is_cancelled(self, operation_id: str) -> bool:
        """Check if an operation is cancelled."""
        with self.lock:
            token = self.cancellation_tokens.get(operation_id)
            return token.is_set() if token else False
    
    def add_callback(self, operation_id: str, callback: Callable) -> None:
        """Add a callback for operation events."""
        with self.lock:
            if operation_id not in self.operation_callbacks:
                self.operation_callbacks[operation_id] = []
            self.operation_callbacks[operation_id].append(callback)
    
    def _trigger_callbacks(self, operation_id: str, event_type: str, *args) -> None:
        """Trigger callbacks for an operation event."""
        with self.lock:
            callbacks = self.operation_callbacks.get(operation_id, [])
        
        for callback in callbacks:
            try:
                callback(operation_id, event_type, *args)
            except Exception as e:
                logging.getLogger(__name__).error(f"Callback error for {operation_id}: {e}")
    
    def _cleanup_operation(self, operation_id: str) -> None:
        """Clean up operation resources."""
        with self.lock:
            self.operation_callbacks.pop(operation_id, None)
            self.cancellation_tokens.pop(operation_id, None)


class OperationContext:
    """Context manager for operations with automatic cleanup."""
    
    def __init__(self, manager: MultiOperationProgressManager, operation_id: str):
        self.manager = manager
        self.operation_id = operation_id
        self._completed = False
    
    def update(self, current: int, message: Optional[str] = None) -> None:
        """Update operation progress."""
        if not self._completed:
            self.manager.update_operation(self.operation_id, current, message)
    
    def complete(self, message: Optional[str] = None) -> None:
        """Complete the operation."""
        if not self._completed:
            self.manager.complete_operation(self.operation_id, message)
            self._completed = True
    
    def fail(self, error_message: str) -> None:
        """Fail the operation."""
        if not self._completed:
            self.manager.fail_operation(self.operation_id, error_message)
            self._completed = True
    
    def cancel(self, message: Optional[str] = None) -> None:
        """Cancel the operation."""
        if not self._completed:
            self.manager.cancel_operation(self.operation_id, message)
            self._completed = True
    
    def is_cancelled(self) -> bool:
        """Check if operation is cancelled."""
        return self.manager.is_cancelled(self.operation_id)
    
    def add_callback(self, callback: Callable) -> None:
        """Add a callback for this operation."""
        self.manager.add_callback(self.operation_id, callback)
    
    def __enter__(self) -> 'OperationContext':
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if not self._completed:
            if exc_type:
                self.fail(f"Operation failed: {exc_val}")
            else:
                self.complete()


# Global progress manager instance
_global_progress_manager: Optional[MultiOperationProgressManager] = None


def get_progress_manager() -> MultiOperationProgressManager:
    """Get the global progress manager instance."""
    global _global_progress_manager
    if _global_progress_manager is None:
        reporter = ConsoleProgressReporter()
        _global_progress_manager = MultiOperationProgressManager(reporter)
    return _global_progress_manager


def set_progress_manager(manager: MultiOperationProgressManager) -> None:
    """Set the global progress manager instance."""
    global _global_progress_manager
    _global_progress_manager = manager


def create_operation(operation_id: str, title: str, total: int = 100,
                    description: str = "", parent_id: Optional[str] = None) -> OperationContext:
    """Create a new operation using the global progress manager."""
    return get_progress_manager().create_operation(operation_id, title, total, description, parent_id)


def track_progress(operation_id: str, iterable, title: str = "Processing",
                  description: str = "") -> Any:
    """Track progress of an iterable operation."""
    items = list(iterable)
    total = len(items)
    
    with create_operation(operation_id, title, total, description) as op:
        for i, item in enumerate(items):
            if op.is_cancelled():
                break
            
            op.update(i + 1, f"Processing item {i + 1}/{total}")
            yield item