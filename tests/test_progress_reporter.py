#!/usr/bin/env python3
"""Unit tests for the progress reporting system."""

import unittest
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from io import StringIO
import threading

from src.core.progress_reporter import (
    OperationStatus,
    ProgressLevel,
    OperationProgress,
    IProgressReporter,
    ConsoleProgressReporter,
    MultiOperationProgressManager,
    OperationContext,
    get_progress_manager,
    set_progress_manager,
    create_operation,
    track_progress
)


class TestOperationProgress(unittest.TestCase):
    """Test cases for OperationProgress dataclass."""
    
    def test_operation_progress_creation(self):
        """Test creating an OperationProgress instance."""
        progress = OperationProgress(
            operation_id="test_op",
            title="Test Operation",
            description="Test operation description",
            current=5,
            total=10,
            status=OperationStatus.RUNNING
        )
        
        self.assertEqual(progress.operation_id, "test_op")
        self.assertEqual(progress.title, "Test Operation")
        self.assertEqual(progress.description, "Test operation description")
        self.assertEqual(progress.current, 5)
        self.assertEqual(progress.total, 10)
        self.assertEqual(progress.status, OperationStatus.RUNNING)
        self.assertEqual(progress.percentage, 50.0)
        self.assertIsNone(progress.start_time)
        self.assertIsNone(progress.end_time)
    
    def test_percentage_calculation(self):
        """Test percentage calculation."""
        # Normal case
        progress = OperationProgress(
            operation_id="test",
            title="Test",
            current=3,
            total=10
        )
        self.assertEqual(progress.percentage, 30.0)
        
        # Edge case: zero total
        progress.total = 0
        self.assertEqual(progress.percentage, 0.0)
        
        # Edge case: current > total
        progress.total = 10
        progress.current = 15
        self.assertEqual(progress.percentage, 100.0)
        
        # Edge case: negative total
        progress.total = -5
        self.assertEqual(progress.percentage, 0.0)
    
    def test_elapsed_time(self):
        """Test elapsed time calculation."""
        start_time = datetime(2023, 1, 1, 12, 0, 0)
        
        # No start time
        progress = OperationProgress(operation_id="test", title="Test")
        self.assertIsNone(progress.elapsed_time)
        
        # With start time, no end time (should use current time)
        progress.start_time = start_time
        with patch('src.core.progress_reporter.datetime') as mock_datetime:
            mock_datetime.now.return_value = start_time + timedelta(seconds=30)
            elapsed = progress.elapsed_time
            self.assertEqual(elapsed, timedelta(seconds=30))
        
        # With both start and end time
        progress.end_time = start_time + timedelta(seconds=60)
        elapsed = progress.elapsed_time
        self.assertEqual(elapsed, timedelta(seconds=60))
    
    def test_estimated_remaining(self):
        """Test estimated remaining time calculation."""
        start_time = datetime(2023, 1, 1, 12, 0, 0)
        
        progress = OperationProgress(
            operation_id="test",
            title="Test",
            current=2,
            total=10,
            start_time=start_time
        )
        
        with patch('src.core.progress_reporter.datetime') as mock_datetime:
            # Simulate 4 seconds elapsed for 2 steps (2 seconds per step)
            mock_datetime.now.return_value = start_time + timedelta(seconds=4)
            
            estimated = progress.estimated_remaining
            # 8 remaining steps * 2 seconds per step = 16 seconds
            self.assertEqual(estimated, timedelta(seconds=16))
        
        # Test with zero current step
        progress.current = 0
        self.assertIsNone(progress.estimated_remaining)
        
        # Test with 100% completion
        progress.current = 10
        self.assertIsNone(progress.estimated_remaining)


class TestConsoleProgressReporter(unittest.TestCase):
    """Test cases for ConsoleProgressReporter."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.reporter = ConsoleProgressReporter(
            level=ProgressLevel.NORMAL,
            width=30,
            show_eta=True
        )
    
    def test_start_operation(self):
        """Test starting an operation."""
        self.reporter.start_operation(
            "test_op",
            "Test operation",
            total=10
        )
        
        # Check that operation is tracked
        status = self.reporter.get_operation_status("test_op")
        self.assertIsNotNone(status)
        self.assertEqual(status.title, "Test operation")
        self.assertEqual(status.status, OperationStatus.RUNNING)
        self.assertEqual(status.total, 10)
    
    def test_update_progress(self):
        """Test updating operation progress."""
        self.reporter.start_operation(
            "test_op",
            "Test operation",
            total=5
        )
        
        # Update progress
        self.reporter.update_progress("test_op", 3, "Processing step 3")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.current, 3)
        self.assertEqual(status.metadata.get('last_message'), "Processing step 3")
    
    def test_complete_operation(self):
        """Test completing an operation."""
        self.reporter.start_operation("test_op", "Test operation", total=5)
        self.reporter.complete_operation("test_op", "Operation completed successfully")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.status, OperationStatus.COMPLETED)
        self.assertEqual(status.current, status.total)
        self.assertEqual(status.metadata.get('completion_message'), "Operation completed successfully")
        self.assertIsNotNone(status.end_time)
    
    def test_fail_operation(self):
        """Test failing an operation."""
        self.reporter.start_operation("test_op", "Test operation")
        self.reporter.fail_operation("test_op", "Something went wrong")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.status, OperationStatus.FAILED)
        self.assertEqual(status.error_message, "Something went wrong")
        self.assertIsNotNone(status.end_time)
    
    def test_cancel_operation(self):
        """Test cancelling an operation."""
        self.reporter.start_operation("test_op", "Test operation")
        self.reporter.cancel_operation("test_op", "User cancelled")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.status, OperationStatus.CANCELLED)
        self.assertEqual(status.metadata.get('cancellation_message'), "User cancelled")
        self.assertIsNotNone(status.end_time)
    
    def test_nonexistent_operation(self):
        """Test operations on non-existent operation IDs."""
        # Should not raise exceptions
        self.reporter.update_progress("nonexistent", 5)
        self.reporter.complete_operation("nonexistent")
        self.reporter.fail_operation("nonexistent", "error")
        self.reporter.cancel_operation("nonexistent")
        
        # Should return None
        status = self.reporter.get_operation_status("nonexistent")
        self.assertIsNone(status)


class TestMultiOperationProgressManager(unittest.TestCase):
    """Test cases for MultiOperationProgressManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.reporter = ConsoleProgressReporter(level=ProgressLevel.VERBOSE)
        self.manager = MultiOperationProgressManager(self.reporter)
    
    def test_create_operation(self):
        """Test creating an operation context."""
        context = self.manager.create_operation(
            "test_op",
            "Test Operation",
            total=10,
            description="Test description"
        )
        
        self.assertIsInstance(context, OperationContext)
        self.assertEqual(context.operation_id, "test_op")
        
        # Check that operation was started
        status = self.reporter.get_operation_status("test_op")
        self.assertIsNotNone(status)
        self.assertEqual(status.title, "Test Operation")
    
    def test_nested_operations(self):
        """Test creating nested operations."""
        parent_context = self.manager.create_operation(
            "parent_op",
            "Parent Operation",
            total=5
        )
        
        child_context = self.manager.create_operation(
            "child_op",
            "Child Operation",
            total=3,
            parent_id="parent_op"
        )
        
        # Check parent-child relationship
        parent_status = self.reporter.get_operation_status("parent_op")
        child_status = self.reporter.get_operation_status("child_op")
        
        self.assertIn("child_op", parent_status.sub_operations)
        self.assertEqual(child_status.parent_operation, "parent_op")
    
    def test_get_active_operations(self):
        """Test getting active operations."""
        # Initially no active operations
        all_ops = self.reporter.get_all_operations()
        active = [op for op in all_ops.values() if op.status == OperationStatus.RUNNING]
        self.assertEqual(len(active), 0)
        
        # Create some operations
        self.manager.create_operation("op1", "Operation 1")
        self.manager.create_operation("op2", "Operation 2")
        
        all_ops = self.reporter.get_all_operations()
        active = [op for op in all_ops.values() if op.status == OperationStatus.RUNNING]
        self.assertEqual(len(active), 2)
        
        # Complete one operation
        self.manager.complete_operation("op1")
        all_ops = self.reporter.get_all_operations()
        active = [op for op in all_ops.values() if op.status == OperationStatus.RUNNING]
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0].operation_id, "op2")
    
    def test_get_all_operations(self):
        """Test getting all operations."""
        self.manager.create_operation("op1", "Operation 1")
        self.manager.create_operation("op2", "Operation 2")
        self.manager.complete_operation("op1")
        
        all_ops = self.reporter.get_all_operations()
        self.assertEqual(len(all_ops), 2)
        
        # Check that both completed and active operations are included
        op_ids = list(all_ops.keys())
        self.assertIn("op1", op_ids)
        self.assertIn("op2", op_ids)


class TestOperationContext(unittest.TestCase):
    """Test cases for OperationContext."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.reporter = ConsoleProgressReporter()
        self.manager = MultiOperationProgressManager(self.reporter)
        self.context = OperationContext(
            manager=self.manager,
            operation_id="test_op"
        )
        # Start the operation manually for testing
        self.reporter.start_operation("test_op", "Test Operation", total=10)
    
    def test_context_manager(self):
        """Test using OperationContext as a context manager."""
        with self.manager.create_operation("ctx_test", "Context Test", total=5) as ctx:
            self.assertIsInstance(ctx, OperationContext)
            ctx.update(3, "Halfway done")
            
            status = self.reporter.get_operation_status("ctx_test")
            self.assertEqual(status.current, 3)
        
        # Should be completed after exiting context
        status = self.reporter.get_operation_status("ctx_test")
        self.assertEqual(status.status, OperationStatus.COMPLETED)
    
    def test_context_manager_with_exception(self):
        """Test context manager behavior with exceptions."""
        try:
            with self.manager.create_operation("ctx_error", "Error Test") as ctx:
                ctx.update(2, "Before error")
                raise ValueError("Test error")
        except ValueError:
            pass
        
        # Should be marked as failed
        status = self.reporter.get_operation_status("ctx_error")
        self.assertEqual(status.status, OperationStatus.FAILED)
        self.assertIn("Test error", status.error_message)
    
    def test_update_progress(self):
        """Test updating progress through context."""
        self.context.update(5, "Halfway done")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.current, 5)
        self.assertEqual(status.metadata.get('last_message'), "Halfway done")
    
    def test_complete(self):
        """Test completing operation through context."""
        self.context.complete("All done!")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.status, OperationStatus.COMPLETED)
        self.assertEqual(status.metadata.get('completion_message'), "All done!")
        
        # Should not allow further updates
        self.context.update(8)  # Should be ignored
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.current, status.total)  # Should remain at completion value
    
    def test_fail(self):
        """Test failing operation through context."""
        self.context.fail("Something went wrong")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.status, OperationStatus.FAILED)
        self.assertEqual(status.error_message, "Something went wrong")
    
    def test_cancel(self):
        """Test cancelling operation through context."""
        self.context.cancel("User requested cancellation")
        
        status = self.reporter.get_operation_status("test_op")
        self.assertEqual(status.status, OperationStatus.CANCELLED)
        self.assertEqual(status.metadata.get('cancellation_message'), "User requested cancellation")


class TestProgressReporterIntegration(unittest.TestCase):
    """Integration tests for the progress reporting system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.reporter = ConsoleProgressReporter(level=ProgressLevel.VERBOSE)
        self.manager = MultiOperationProgressManager(self.reporter)
    
    def test_complete_workflow(self):
        """Test a complete workflow with nested operations."""
        # Start main operation
        with self.manager.create_operation("main", "Main Task", total=3) as main_ctx:
            main_ctx.update(1, "Starting subtasks")
            
            # First subtask
            with self.manager.create_operation("sub1", "Subtask 1", total=5, parent_id="main") as sub1_ctx:
                for i in range(1, 6):
                    sub1_ctx.update(i, f"Step {i}/5")
                    time.sleep(0.01)  # Small delay to simulate work
            
            main_ctx.update(2, "First subtask complete")
            
            # Second subtask
            with self.manager.create_operation("sub2", "Subtask 2", total=3, parent_id="main") as sub2_ctx:
                for i in range(1, 4):
                    sub2_ctx.update(i, f"Processing {i}/3")
                    time.sleep(0.01)
            
            main_ctx.update(3, "All subtasks complete")
        
        # Verify final states
        main_status = self.reporter.get_operation_status("main")
        sub1_status = self.reporter.get_operation_status("sub1")
        sub2_status = self.reporter.get_operation_status("sub2")
        
        self.assertEqual(main_status.status, OperationStatus.COMPLETED)
        self.assertEqual(sub1_status.status, OperationStatus.COMPLETED)
        self.assertEqual(sub2_status.status, OperationStatus.COMPLETED)
        
        # Check parent-child relationships
        self.assertIn("sub1", main_status.sub_operations)
        self.assertIn("sub2", main_status.sub_operations)
        self.assertEqual(sub1_status.parent_operation, "main")
        self.assertEqual(sub2_status.parent_operation, "main")
    
    def test_error_handling_workflow(self):
        """Test error handling in workflows."""
        try:
            with self.manager.create_operation("error_test", "Error Test", total=5) as ctx:
                ctx.update(2, "Working...")
                raise RuntimeError("Simulated error")
        except RuntimeError:
            pass
        
        status = self.reporter.get_operation_status("error_test")
        self.assertEqual(status.status, OperationStatus.FAILED)
        self.assertIn("Simulated error", status.error_message)


class TestGlobalProgressManager(unittest.TestCase):
    """Test cases for global progress manager functions."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Reset global manager
        set_progress_manager(None)
    
    def tearDown(self):
        """Clean up test fixtures."""
        # Reset global manager
        set_progress_manager(None)
    
    def test_get_progress_manager(self):
        """Test getting the global progress manager."""
        manager1 = get_progress_manager()
        manager2 = get_progress_manager()
        
        # Should return the same instance
        self.assertIs(manager1, manager2)
        self.assertIsInstance(manager1, MultiOperationProgressManager)
    
    def test_set_progress_manager(self):
        """Test setting a custom progress manager."""
        custom_reporter = ConsoleProgressReporter(level=ProgressLevel.SILENT)
        custom_manager = MultiOperationProgressManager(custom_reporter)
        
        set_progress_manager(custom_manager)
        
        retrieved_manager = get_progress_manager()
        self.assertIs(retrieved_manager, custom_manager)
    
    def test_create_operation_global(self):
        """Test creating operations using global functions."""
        context = create_operation("global_test", "Global Test", total=10)
        
        self.assertIsInstance(context, OperationContext)
        self.assertEqual(context.operation_id, "global_test")
    
    def test_track_progress_function(self):
        """Test the track_progress utility function."""
        items = [1, 2, 3, 4, 5]
        processed_items = []
        
        for item in track_progress("track_test", items, "Processing Items"):
            processed_items.append(item)
        
        self.assertEqual(processed_items, items)
        
        # Check that operation was completed
        manager = get_progress_manager()
        status = manager.reporter.get_operation_status("track_test")
        self.assertEqual(status.status, OperationStatus.COMPLETED)
        self.assertEqual(status.current, len(items))


if __name__ == '__main__':
    unittest.main()