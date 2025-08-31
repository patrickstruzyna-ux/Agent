#!/usr/bin/env python3
"""Unit tests for the structured logging system."""

import unittest
import logging
import json
import tempfile
import os
import sys
from unittest.mock import Mock, patch, MagicMock
from io import StringIO
from datetime import datetime
from pathlib import Path

from src.core.structured_logging import (
    LogLevel,
    LogEntry,
    StructuredFormatter,
    ConsoleFormatter,
    ProgressAwareLogger,
    LoggingConfig,
    get_logger,
    setup_logging,
    with_operation_logging,
    OperationLoggingContext
)


class TestLogEntry(unittest.TestCase):
    """Test cases for LogEntry dataclass."""
    
    def test_log_entry_creation(self):
        """Test creating a LogEntry instance."""
        entry = LogEntry(
            timestamp="2023-01-01T12:00:00",
            level="INFO",
            message="Test message",
            operation_id="op_123",
            component="TestComponent",
            metadata={"key": "value"}
        )
        
        self.assertEqual(entry.timestamp, "2023-01-01T12:00:00")
        self.assertEqual(entry.level, "INFO")
        self.assertEqual(entry.message, "Test message")
        self.assertEqual(entry.operation_id, "op_123")
        self.assertEqual(entry.component, "TestComponent")
        self.assertEqual(entry.metadata, {"key": "value"})
    
    def test_to_dict(self):
        """Test converting LogEntry to dictionary."""
        entry = LogEntry(
            timestamp="2023-01-01T12:00:00",
            level="INFO",
            message="Test message",
            operation_id="op_123",
            metadata={"key": "value"}
        )
        
        result = entry.to_dict()
        expected = {
            "timestamp": "2023-01-01T12:00:00",
            "level": "INFO",
            "message": "Test message",
            "operation_id": "op_123",
            "metadata": {"key": "value"}
        }
        
        self.assertEqual(result, expected)
    
    def test_to_dict_excludes_none(self):
        """Test that to_dict excludes None values."""
        entry = LogEntry(
            timestamp="2023-01-01T12:00:00",
            level="INFO",
            message="Test message",
            operation_id=None,
            component=None
        )
        
        result = entry.to_dict()
        self.assertNotIn("operation_id", result)
        self.assertNotIn("component", result)
    
    def test_to_json(self):
        """Test converting LogEntry to JSON."""
        entry = LogEntry(
            timestamp="2023-01-01T12:00:00",
            level="INFO",
            message="Test message"
        )
        
        result = entry.to_json()
        parsed = json.loads(result)
        
        self.assertEqual(parsed["timestamp"], "2023-01-01T12:00:00")
        self.assertEqual(parsed["level"], "INFO")
        self.assertEqual(parsed["message"], "Test message")


class TestStructuredFormatter(unittest.TestCase):
    """Test cases for StructuredFormatter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.formatter = StructuredFormatter(include_progress=True)
    
    def test_format_basic_record(self):
        """Test formatting a basic log record."""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=(),
            exc_info=None
        )
        
        result = self.formatter.format(record)
        parsed = json.loads(result)
        
        self.assertEqual(parsed["level"], "INFO")
        self.assertEqual(parsed["message"], "Test message")
        self.assertIn("timestamp", parsed)
    
    def test_format_record_with_extras(self):
        """Test formatting a record with extra fields."""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=(),
            exc_info=None
        )
        
        # Add extra fields
        record.operation_id = "op_123"
        record.component = "TestComponent"
        record.metadata = {"key": "value"}
        record.progress_info = {"current": 5, "total": 10}
        
        result = self.formatter.format(record)
        parsed = json.loads(result)
        
        self.assertEqual(parsed["operation_id"], "op_123")
        self.assertEqual(parsed["component"], "TestComponent")
        self.assertEqual(parsed["metadata"], {"key": "value"})
        self.assertEqual(parsed["progress_info"], {"current": 5, "total": 10})
    
    def test_format_record_with_exception(self):
        """Test formatting a record with exception info."""
        try:
            raise ValueError("Test error")
        except ValueError:
            exc_info = sys.exc_info()
        
        record = logging.LogRecord(
            name="test",
            level=logging.ERROR,
            pathname="test.py",
            lineno=1,
            msg="Error occurred",
            args=(),
            exc_info=exc_info
        )
        
        result = self.formatter.format(record)
        parsed = json.loads(result)
        
        self.assertEqual(parsed["level"], "ERROR")
        self.assertEqual(parsed["message"], "Error occurred")
        self.assertIn("stack_trace", parsed)
        self.assertIn("ValueError: Test error", parsed["stack_trace"])
    
    def test_exclude_progress_info(self):
        """Test excluding progress info when include_progress=False."""
        formatter = StructuredFormatter(include_progress=False)
        
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=(),
            exc_info=None
        )
        record.progress_info = {"current": 5, "total": 10}
        
        result = formatter.format(record)
        parsed = json.loads(result)
        
        self.assertNotIn("progress_info", parsed)


class TestConsoleFormatter(unittest.TestCase):
    """Test cases for ConsoleFormatter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.formatter = ConsoleFormatter(show_progress=True, colored=False)
    
    def test_format_basic_record(self):
        """Test formatting a basic log record."""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=(),
            exc_info=None
        )
        
        result = self.formatter.format(record)
        
        self.assertIn("INFO", result)
        self.assertIn("Test message", result)
        # Should contain timestamp
        self.assertRegex(result, r'\d{2}:\d{2}:\d{2}')
    
    def test_format_record_with_operation_id(self):
        """Test formatting a record with operation ID."""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=(),
            exc_info=None
        )
        record.operation_id = "op_123"
        
        result = self.formatter.format(record)
        
        self.assertIn("[op_123]", result)
    
    def test_format_record_with_component(self):
        """Test formatting a record with component."""
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=(),
            exc_info=None
        )
        record.component = "TestComponent"
        
        result = self.formatter.format(record)
        
        self.assertIn("(TestComponent)", result)
    
    def test_format_progress_record(self):
        """Test formatting a progress record."""
        record = logging.LogRecord(
            name="test",
            level=25,  # PROGRESS level
            pathname="test.py",
            lineno=1,
            msg="Progress update",
            args=(),
            exc_info=None
        )
        record.levelname = "PROGRESS"
        record.progress_info = {
            "current": 5,
            "total": 10,
            "eta": "2 minutes",
            "rate": "2.5 items/sec"
        }
        
        result = self.formatter.format(record)
        
        self.assertIn("Progress update", result)
        self.assertIn("5/10 (50.0%)", result)
        self.assertIn("ETA: 2 minutes", result)
        self.assertIn("Rate: 2.5 items/sec", result)
    
    def test_skip_progress_when_disabled(self):
        """Test skipping progress messages when show_progress=False."""
        formatter = ConsoleFormatter(show_progress=False, colored=False)
        
        record = logging.LogRecord(
            name="test",
            level=25,  # PROGRESS level
            pathname="test.py",
            lineno=1,
            msg="Progress update",
            args=(),
            exc_info=None
        )
        record.levelname = "PROGRESS"
        
        result = formatter.format(record)
        
        self.assertEqual(result, "")


class TestProgressAwareLogger(unittest.TestCase):
    """Test cases for ProgressAwareLogger."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Register custom log levels
        logging.addLevelName(25, 'PROGRESS')
        logging.addLevelName(5, 'TRACE')
        
        self.mock_progress_manager = Mock()
        self.logger = ProgressAwareLogger("test_logger", self.mock_progress_manager)
        
        # Capture log output
        self.log_output = StringIO()
        handler = logging.StreamHandler(self.log_output)
        handler.setFormatter(StructuredFormatter())
        self.logger.logger.addHandler(handler)
        self.logger.logger.setLevel(logging.DEBUG)
    
    def test_set_operation_context(self):
        """Test setting operation context."""
        self.logger.set_operation_context("op_123", "TestComponent")
        
        # Log a message
        self.logger.info("Test message")
        
        # Check that context was included
        output = self.log_output.getvalue()
        parsed = json.loads(output.strip())
        
        self.assertEqual(parsed["operation_id"], "op_123")
        self.assertEqual(parsed["component"], "TestComponent")
    
    def test_clear_operation_context(self):
        """Test clearing operation context."""
        self.logger.set_operation_context("op_123", "TestComponent")
        self.logger.clear_operation_context()
        
        # Log a message
        self.logger.info("Test message")
        
        # Check that context was cleared
        output = self.log_output.getvalue()
        parsed = json.loads(output.strip())
        
        self.assertNotIn("operation_id", parsed)
        self.assertNotIn("component", parsed)
    
    def test_log_with_metadata(self):
        """Test logging with metadata."""
        self.logger.info(
            "Test message",
            metadata={"key": "value", "count": 42}
        )
        
        output = self.log_output.getvalue()
        parsed = json.loads(output.strip())
        
        self.assertEqual(parsed["metadata"], {"key": "value", "count": 42})
    
    def test_progress_logging(self):
        """Test progress-specific logging."""
        # Mock progress manager to return operation info
        mock_operation = Mock()
        mock_operation.percentage = 75.0
        mock_operation.elapsed_time = None
        mock_operation.estimated_remaining = None
        
        self.mock_progress_manager.reporter.get_operation_status.return_value = mock_operation
        
        self.logger.set_operation_context("op_123")
        self.logger.progress("Progress update", current=3, total=4)
        
        output = self.log_output.getvalue()
        parsed = json.loads(output.strip())
        
        self.assertEqual(parsed["level"], "PROGRESS")
        self.assertEqual(parsed["message"], "Progress update")
        self.assertIn("progress_info", parsed)
        self.assertEqual(parsed["progress_info"]["current"], 3)
        self.assertEqual(parsed["progress_info"]["total"], 4)
        self.assertEqual(parsed["progress_info"]["percentage"], 75.0)
    
    def test_all_log_levels(self):
        """Test all log levels."""
        test_cases = [
            (self.logger.trace, "TRACE"),
            (self.logger.debug, "DEBUG"),
            (self.logger.info, "INFO"),
            (self.logger.warning, "WARNING"),
            (self.logger.error, "ERROR"),
            (self.logger.critical, "CRITICAL")
        ]
        
        for log_method, expected_level in test_cases:
            with self.subTest(level=expected_level):
                # Clear previous output
                self.log_output.seek(0)
                self.log_output.truncate(0)
                
                log_method(f"Test {expected_level} message")
                
                output = self.log_output.getvalue().strip()
                if output:  # Some levels might be filtered out
                    parsed = json.loads(output)
                    self.assertEqual(parsed["level"], expected_level)
                    self.assertEqual(parsed["message"], f"Test {expected_level} message")


class TestOperationLoggingContext(unittest.TestCase):
    """Test cases for OperationLoggingContext."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.logger = ProgressAwareLogger("test_logger")
    
    def test_context_manager(self):
        """Test using OperationLoggingContext as context manager."""
        # Set initial context
        self.logger.set_operation_context("initial_op", "InitialComponent")
        
        with with_operation_logging(self.logger, "op_123", "TestComponent") as context_logger:
            # Should be the same logger instance
            self.assertIs(context_logger, self.logger)
            
            # Context should be set
            self.assertEqual(self.logger._local.operation_id, "op_123")
            self.assertEqual(self.logger._local.component, "TestComponent")
        
        # Context should be restored
        self.assertEqual(self.logger._local.operation_id, "initial_op")
        self.assertEqual(self.logger._local.component, "InitialComponent")
    
    def test_context_manager_no_previous_context(self):
        """Test context manager when no previous context exists."""
        with with_operation_logging(self.logger, "op_123", "TestComponent"):
            self.assertEqual(self.logger._local.operation_id, "op_123")
            self.assertEqual(self.logger._local.component, "TestComponent")
        
        # Context should be cleared
        self.assertIsNone(getattr(self.logger._local, 'operation_id', None))
        self.assertIsNone(getattr(self.logger._local, 'component', None))


class TestLoggingConfig(unittest.TestCase):
    """Test cases for LoggingConfig."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary directory for log files
        self.temp_dir = tempfile.mkdtemp()
        # Use unique filename for each test
        import uuid
        self.log_file = os.path.join(self.temp_dir, f"test_{uuid.uuid4().hex[:8]}.log")
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Reset logging configuration first
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            handler.close()
            root_logger.removeHandler(handler)
        root_logger.setLevel(logging.WARNING)
        
        # Clean up temporary files
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_console_only_config(self):
        """Test configuration with console output only."""
        config = LoggingConfig(
            log_level=LogLevel.INFO,
            console_output=True,
            log_file=None
        )
        
        config.setup_logging()
        
        root_logger = logging.getLogger()
        self.assertEqual(root_logger.level, LogLevel.INFO.value)
        self.assertEqual(len(root_logger.handlers), 1)
        self.assertIsInstance(root_logger.handlers[0], logging.StreamHandler)
    
    def test_file_only_config(self):
        """Test configuration with file output only."""
        config = LoggingConfig(
            log_level=LogLevel.DEBUG,
            console_output=False,
            log_file=self.log_file
        )
        
        config.setup_logging()
        
        root_logger = logging.getLogger()
        self.assertEqual(root_logger.level, LogLevel.DEBUG.value)
        self.assertEqual(len(root_logger.handlers), 1)
        
        # Should create log file directory
        self.assertTrue(os.path.exists(os.path.dirname(self.log_file)))
    
    def test_both_console_and_file_config(self):
        """Test configuration with both console and file output."""
        config = LoggingConfig(
            log_level=LogLevel.WARNING,
            console_output=True,
            log_file=self.log_file,
            structured_format=True
        )
        
        config.setup_logging()
        
        root_logger = logging.getLogger()
        self.assertEqual(len(root_logger.handlers), 2)
    
    def test_custom_log_levels_added(self):
        """Test that custom log levels are added."""
        config = LoggingConfig()
        config.setup_logging()
        
        # Check that custom levels were added
        self.assertEqual(logging.getLevelName(LogLevel.PROGRESS.value), 'PROGRESS')
        self.assertEqual(logging.getLevelName(LogLevel.TRACE.value), 'TRACE')


class TestLoggingIntegration(unittest.TestCase):
    """Integration tests for the logging system."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Setup logging with string output for testing
        self.log_output = StringIO()
        
        config = LoggingConfig(
            log_level=LogLevel.DEBUG,
            console_output=True,
            structured_format=True,
            show_progress=True
        )
        
        # Override console handler to use our StringIO
        with patch('sys.stdout', self.log_output):
            config.setup_logging()
        
        # Replace the handler with one that writes to our StringIO
        root_logger = logging.getLogger()
        root_logger.handlers.clear()
        
        handler = logging.StreamHandler(self.log_output)
        handler.setFormatter(StructuredFormatter(include_progress=True))
        root_logger.addHandler(handler)
    
    def tearDown(self):
        """Clean up test fixtures."""
        logging.getLogger().handlers.clear()
        logging.getLogger().setLevel(logging.WARNING)
    
    def test_end_to_end_logging(self):
        """Test end-to-end logging with progress integration."""
        # Create mock progress manager
        mock_progress_manager = Mock()
        mock_operation = Mock()
        mock_operation.percentage = 50.0
        mock_operation.elapsed_time = None
        mock_operation.estimated_remaining = None
        mock_progress_manager.reporter.get_operation_status.return_value = mock_operation
        
        # Get logger
        logger = get_logger("test.integration", mock_progress_manager)
        
        # Use operation context
        with with_operation_logging(logger, "integration_test", "IntegrationTest"):
            logger.info("Starting integration test")
            logger.progress("Halfway done", current=5, total=10)
            logger.debug("Debug information", metadata={"step": 5})
            logger.warning("Something might be wrong")
        
        # Parse all log entries
        output_lines = [line.strip() for line in self.log_output.getvalue().split('\n') if line.strip()]
        
        self.assertEqual(len(output_lines), 4)  # 4 log messages
        
        # Check each log entry
        for line in output_lines:
            parsed = json.loads(line)
            self.assertEqual(parsed["operation_id"], "integration_test")
            self.assertEqual(parsed["component"], "IntegrationTest")
        
        # Check specific messages
        info_entry = json.loads(output_lines[0])
        self.assertEqual(info_entry["level"], "INFO")
        self.assertEqual(info_entry["message"], "Starting integration test")
        
        progress_entry = json.loads(output_lines[1])
        self.assertEqual(progress_entry["level"], "PROGRESS")
        self.assertEqual(progress_entry["message"], "Halfway done")
        self.assertIn("progress_info", progress_entry)
        
        debug_entry = json.loads(output_lines[2])
        self.assertEqual(debug_entry["level"], "DEBUG")
        self.assertEqual(debug_entry["metadata"], {"step": 5})


if __name__ == '__main__':
    unittest.main()