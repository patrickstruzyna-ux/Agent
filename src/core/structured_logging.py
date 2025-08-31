"""Structured Logging System with Progress Integration.

This module provides structured logging capabilities that integrate with the progress
reporting system, allowing for detailed operation tracking and debugging.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum
import threading
from pathlib import Path


class LogLevel(Enum):
    """Custom log levels for structured logging."""
    TRACE = 5
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40
    CRITICAL = 50
    PROGRESS = 25  # Custom level for progress events


@dataclass
class LogEntry:
    """Structured log entry."""
    timestamp: str
    level: str
    message: str
    operation_id: Optional[str] = None
    component: Optional[str] = None
    metadata: Dict[str, Any] = None
    stack_trace: Optional[str] = None
    progress_info: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {k: v for k, v in asdict(self).items() if v is not None}
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), default=str)


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured logging."""
    
    def __init__(self, include_progress: bool = True):
        super().__init__()
        self.include_progress = include_progress
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON."""
        
        # Extract custom fields from record
        operation_id = getattr(record, 'operation_id', None)
        component = getattr(record, 'component', None)
        metadata = getattr(record, 'metadata', None)
        progress_info = getattr(record, 'progress_info', None)
        
        # Create structured log entry
        entry = LogEntry(
            timestamp=datetime.fromtimestamp(record.created).isoformat(),
            level=record.levelname,
            message=record.getMessage(),
            operation_id=operation_id,
            component=component,
            metadata=metadata,
            progress_info=progress_info if self.include_progress else None
        )
        
        # Add stack trace for errors
        if record.exc_info:
            entry.stack_trace = self.formatException(record.exc_info)
        
        return entry.to_json()


class ConsoleFormatter(logging.Formatter):
    """Human-readable console formatter."""
    
    def __init__(self, show_progress: bool = False, colored: bool = True):
        super().__init__()
        self.show_progress = show_progress
        self.colored = colored and sys.stdout.isatty()
        
        # ANSI color codes
        self.colors = {
            'DEBUG': '\033[36m',     # Cyan
            'INFO': '\033[32m',      # Green
            'WARNING': '\033[33m',   # Yellow
            'ERROR': '\033[31m',     # Red
            'CRITICAL': '\033[35m',  # Magenta
            'PROGRESS': '\033[34m',  # Blue
            'RESET': '\033[0m'       # Reset
        }
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record for console output."""
        
        # Skip progress messages if not showing progress
        if not self.show_progress and record.levelname == 'PROGRESS':
            return ""
        
        # Get color for level
        color = self.colors.get(record.levelname, '') if self.colored else ''
        reset = self.colors['RESET'] if self.colored else ''
        
        # Format timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%H:%M:%S')
        
        # Get operation ID if available
        operation_id = getattr(record, 'operation_id', None)
        op_part = f"[{operation_id}] " if operation_id else ""
        
        # Get component if available
        component = getattr(record, 'component', None)
        comp_part = f"({component}) " if component else ""
        
        # Format main message
        message = f"{color}{timestamp} {record.levelname:8} {op_part}{comp_part}{record.getMessage()}{reset}"
        
        # Add progress info if available and showing progress
        progress_info = getattr(record, 'progress_info', None)
        if self.show_progress and progress_info:
            progress_msg = self._format_progress_info(progress_info)
            if progress_msg:
                message += f"\n  Progress: {progress_msg}"
        
        # Add metadata if available (for debug level)
        if record.levelno <= logging.DEBUG:
            metadata = getattr(record, 'metadata', None)
            if metadata:
                metadata_str = json.dumps(metadata, indent=2, default=str)
                message += f"\n  Metadata: {metadata_str}"
        
        return message
    
    def _format_progress_info(self, progress_info: Dict[str, Any]) -> str:
        """Format progress information for display."""
        parts = []
        
        if 'current' in progress_info and 'total' in progress_info:
            current = progress_info['current']
            total = progress_info['total']
            percentage = (current / total * 100) if total > 0 else 0
            parts.append(f"{current}/{total} ({percentage:.1f}%)")
        
        if 'eta' in progress_info:
            parts.append(f"ETA: {progress_info['eta']}")
        
        if 'rate' in progress_info:
            parts.append(f"Rate: {progress_info['rate']}")
        
        return " | ".join(parts)


class ProgressAwareLogger:
    """Logger that integrates with progress reporting system."""
    
    def __init__(self, name: str, progress_manager=None):
        self.logger = logging.getLogger(name)
        self.progress_manager = progress_manager
        self._local = threading.local()
    
    def set_operation_context(self, operation_id: str, component: Optional[str] = None) -> None:
        """Set the current operation context for this thread."""
        self._local.operation_id = operation_id
        self._local.component = component
    
    def clear_operation_context(self) -> None:
        """Clear the operation context for this thread."""
        self._local.operation_id = None
        self._local.component = None
    
    def _log_with_context(self, level: int, message: str, 
                         operation_id: Optional[str] = None,
                         component: Optional[str] = None,
                         metadata: Optional[Dict[str, Any]] = None,
                         progress_info: Optional[Dict[str, Any]] = None) -> None:
        """Log message with operation context."""
        
        # Use provided context or fall back to thread-local context
        op_id = operation_id or getattr(self._local, 'operation_id', None)
        comp = component or getattr(self._local, 'component', None)
        
        # Create log record with extra fields
        extra = {
            'operation_id': op_id,
            'component': comp,
            'metadata': metadata,
            'progress_info': progress_info
        }
        
        # Remove None values
        extra = {k: v for k, v in extra.items() if v is not None}
        
        self.logger.log(level, message, extra=extra)
    
    def trace(self, message: str, **kwargs) -> None:
        """Log trace message."""
        self._log_with_context(LogLevel.TRACE.value, message, **kwargs)
    
    def debug(self, message: str, **kwargs) -> None:
        """Log debug message."""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        """Log info message."""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        """Log warning message."""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs) -> None:
        """Log error message."""
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs) -> None:
        """Log critical message."""
        self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    def progress(self, message: str, current: Optional[int] = None, 
                total: Optional[int] = None, **kwargs) -> None:
        """Log progress message."""
        progress_info = {}
        if current is not None:
            progress_info['current'] = current
        if total is not None:
            progress_info['total'] = total
        
        # Get additional progress info from progress manager if available
        if self.progress_manager and hasattr(self._local, 'operation_id'):
            op_id = self._local.operation_id
            if op_id:
                operation = self.progress_manager.reporter.get_operation_status(op_id)
                if operation:
                    progress_info.update({
                        'percentage': operation.percentage,
                        'elapsed': str(operation.elapsed_time) if operation.elapsed_time else None,
                        'eta': str(operation.estimated_remaining) if operation.estimated_remaining else None
                    })
        
        self._log_with_context(LogLevel.PROGRESS.value, message, 
                              progress_info=progress_info, **kwargs)


class LoggingConfig:
    """Configuration for structured logging system."""
    
    def __init__(self, 
                 log_level: LogLevel = LogLevel.INFO,
                 log_file: Optional[str] = None,
                 console_output: bool = True,
                 structured_format: bool = True,
                 show_progress: bool = False,
                 colored_output: bool = True,
                 max_file_size: int = 10 * 1024 * 1024,  # 10MB
                 backup_count: int = 5):
        
        self.log_level = log_level
        self.log_file = log_file
        self.console_output = console_output
        self.structured_format = structured_format
        self.show_progress = show_progress
        self.colored_output = colored_output
        self.max_file_size = max_file_size
        self.backup_count = backup_count
    
    def setup_logging(self) -> None:
        """Setup logging configuration."""
        
        # Add custom log level
        logging.addLevelName(LogLevel.PROGRESS.value, 'PROGRESS')
        logging.addLevelName(LogLevel.TRACE.value, 'TRACE')
        
        # Get root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(self.log_level.value)
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Setup console handler
        if self.console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            
            if self.structured_format:
                console_formatter = StructuredFormatter(include_progress=self.show_progress)
            else:
                console_formatter = ConsoleFormatter(
                    show_progress=self.show_progress,
                    colored=self.colored_output
                )
            
            console_handler.setFormatter(console_formatter)
            root_logger.addHandler(console_handler)
        
        # Setup file handler
        if self.log_file:
            from logging.handlers import RotatingFileHandler
            
            # Ensure log directory exists
            log_path = Path(self.log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = RotatingFileHandler(
                self.log_file,
                maxBytes=self.max_file_size,
                backupCount=self.backup_count
            )
            
            # Always use structured format for file output
            file_formatter = StructuredFormatter(include_progress=True)
            file_handler.setFormatter(file_formatter)
            root_logger.addHandler(file_handler)


def get_logger(name: str, progress_manager=None) -> ProgressAwareLogger:
    """Get a progress-aware logger instance."""
    return ProgressAwareLogger(name, progress_manager)


def setup_logging(config: LoggingConfig) -> None:
    """Setup logging with the given configuration."""
    config.setup_logging()


# Context manager for operation logging
class OperationLoggingContext:
    """Context manager for operation-specific logging."""
    
    def __init__(self, logger: ProgressAwareLogger, operation_id: str, 
                 component: Optional[str] = None):
        self.logger = logger
        self.operation_id = operation_id
        self.component = component
        self._previous_context = None
    
    def __enter__(self) -> ProgressAwareLogger:
        # Save previous context
        self._previous_context = (
            getattr(self.logger._local, 'operation_id', None),
            getattr(self.logger._local, 'component', None)
        )
        
        # Set new context
        self.logger.set_operation_context(self.operation_id, self.component)
        return self.logger
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        # Restore previous context
        if self._previous_context[0] is not None:
            self.logger.set_operation_context(*self._previous_context)
        else:
            self.logger.clear_operation_context()


def with_operation_logging(logger: ProgressAwareLogger, operation_id: str,
                          component: Optional[str] = None) -> OperationLoggingContext:
    """Create an operation logging context."""
    return OperationLoggingContext(logger, operation_id, component)