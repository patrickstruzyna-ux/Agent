#!/usr/bin/env python3
"""Demo script for the Live Status and Progress Reporting System.

This script demonstrates the comprehensive progress reporting and structured logging
system, including console visualization, multi-operation tracking, and error handling.
"""

import asyncio
import time
import random
from pathlib import Path
from typing import List, Dict, Any

# Import our progress reporting system
from src.core.progress_reporter import (
    ConsoleProgressReporter,
    MultiOperationProgressManager,
    OperationContext,
    OperationStatus,
    ProgressLevel
)

# Import structured logging system
from src.core.structured_logging import (
    LoggingConfig,
    LogLevel,
    get_logger,
    setup_logging,
    with_operation_logging
)


class DemoCodeGenerator:
    """Demo code generator that simulates code generation with progress reporting."""
    
    def __init__(self, progress_manager: MultiOperationProgressManager):
        self.progress_manager = progress_manager
        self.logger = get_logger(__name__, progress_manager)
    
    async def generate_project(self, project_name: str, components: List[str]) -> Dict[str, Any]:
        """Simulate generating a complete project with multiple components."""
        
        operation = self.progress_manager.create_operation(
            f"generate_project_{project_name}",
            f"Generating {project_name} project",
            total=len(components) + 2  # +2 for setup and finalization
        )
        try:
            
            with with_operation_logging(self.logger, operation.operation_id, "ProjectGenerator") as logger:
                logger.info(f"Starting project generation for {project_name}")
                
                # Setup phase
                logger.info("Setting up project structure")
                await self._simulate_work("Setting up directories", 2)
                operation.update(1, "Project structure created")
                
                # Generate each component
                generated_files = []
                for i, component in enumerate(components):
                    logger.info(f"Generating component: {component}")
                    
                    # Simulate component generation with sub-progress
                    files = await self._generate_component(component, operation.operation_id)
                    generated_files.extend(files)
                    
                    operation.update(
                        i + 2, 
                        f"Generated {component} ({len(files)} files)"
                    )
                    
                    logger.progress(
                        f"Component {component} completed",
                        current=i + 1,
                        total=len(components),
                        metadata={"component": component, "files_generated": len(files)}
                    )
                
                # Finalization
                logger.info("Finalizing project")
                await self._simulate_work("Running final checks", 1)
                operation.complete(f"Project {project_name} generated successfully")
                
                logger.info(f"Project generation completed. Generated {len(generated_files)} files.")
                
                return {
                    "project_name": project_name,
                    "files_generated": generated_files,
                    "total_files": len(generated_files)
                }
        except Exception as e:
            operation.fail(f"Project generation failed: {str(e)}")
            raise
    
    async def _generate_component(self, component: str, parent_operation_id: str) -> List[str]:
        """Generate a single component with detailed progress."""
        
        # Create sub-operation for component generation
        operation = self.progress_manager.create_operation(
            f"generate_{component}",
            f"Generating {component}",
            total=4
        )
        try:
            
            with with_operation_logging(self.logger, operation.operation_id, f"ComponentGenerator:{component}") as logger:
                
                files = []
                
                # Step 1: Analyze requirements
                logger.debug(f"Analyzing requirements for {component}")
                await self._simulate_work("Analyzing requirements", 0.5)
                operation.update(1, "Requirements analyzed")
                
                # Step 2: Generate core files
                logger.debug(f"Generating core files for {component}")
                core_files = await self._generate_files(f"{component}_core", 3)
                files.extend(core_files)
                operation.update(2, f"Generated {len(core_files)} core files")
                
                # Step 3: Generate test files
                logger.debug(f"Generating test files for {component}")
                test_files = await self._generate_files(f"{component}_test", 2)
                files.extend(test_files)
                operation.update(3, f"Generated {len(test_files)} test files")
                
                # Step 4: Generate documentation
                logger.debug(f"Generating documentation for {component}")
                doc_files = await self._generate_files(f"{component}_docs", 1)
                files.extend(doc_files)
                operation.complete(f"Component {component} completed")
                
                logger.info(f"Component {component} generated with {len(files)} files")
                
                return files
        except Exception as e:
            operation.fail(f"Component {component} generation failed: {str(e)}")
            raise
    
    async def _generate_files(self, prefix: str, count: int) -> List[str]:
        """Simulate generating multiple files."""
        files = []
        for i in range(count):
            # Simulate variable processing time
            await self._simulate_work(f"Generating {prefix}_{i+1}", random.uniform(0.2, 0.8))
            files.append(f"{prefix}_{i+1}.py")
        return files
    
    async def _simulate_work(self, description: str, duration: float) -> None:
        """Simulate work with realistic timing."""
        await asyncio.sleep(duration)


class DemoTestRunner:
    """Demo test runner that simulates running tests with progress reporting."""
    
    def __init__(self, progress_manager: MultiOperationProgressManager):
        self.progress_manager = progress_manager
        self.logger = get_logger(__name__, progress_manager)
    
    async def run_test_suite(self, test_files: List[str]) -> Dict[str, Any]:
        """Run a complete test suite with progress reporting."""
        
        operation = self.progress_manager.create_operation(
            "run_test_suite",
            "Running test suite",
            total=len(test_files)
        )
        try:
            
            with with_operation_logging(self.logger, operation.operation_id, "TestRunner") as logger:
                logger.info(f"Starting test suite with {len(test_files)} test files")
                
                results = {
                    "total_tests": 0,
                    "passed": 0,
                    "failed": 0,
                    "skipped": 0,
                    "failures": []
                }
                
                for i, test_file in enumerate(test_files):
                    logger.info(f"Running tests in {test_file}")
                    
                    try:
                        # Simulate running tests in file
                        file_results = await self._run_test_file(test_file, operation.operation_id)
                        
                        # Update overall results
                        results["total_tests"] += file_results["total"]
                        results["passed"] += file_results["passed"]
                        results["failed"] += file_results["failed"]
                        results["skipped"] += file_results["skipped"]
                        results["failures"].extend(file_results["failures"])
                        
                        operation.update(
                            i + 1,
                            f"Completed {test_file} ({file_results['passed']}/{file_results['total']} passed)"
                        )
                        
                        logger.progress(
                            f"Test file {test_file} completed",
                            current=i + 1,
                            total=len(test_files),
                            metadata=file_results
                        )
                        
                    except Exception as e:
                        logger.error(f"Error running tests in {test_file}: {str(e)}")
                        operation.report_error(f"Failed to run {test_file}: {str(e)}")
                        results["failures"].append({
                            "file": test_file,
                            "error": str(e)
                        })
                
                # Calculate success rate
                success_rate = (results["passed"] / results["total_tests"] * 100) if results["total_tests"] > 0 else 0
                
                if results["failed"] == 0:
                    operation.complete(f"All tests passed! ({results['passed']}/{results['total_tests']})")
                    logger.info(f"Test suite completed successfully. Success rate: {success_rate:.1f}%")
                else:
                    operation.complete(f"Tests completed with {results['failed']} failures")
                    logger.warning(f"Test suite completed with failures. Success rate: {success_rate:.1f}%")
                
                return results
        except Exception as e:
            operation.fail(f"Test suite failed: {str(e)}")
            raise
    
    async def _run_test_file(self, test_file: str, parent_operation_id: str) -> Dict[str, Any]:
        """Run tests in a single file."""
        
        # Simulate variable number of tests per file
        num_tests = random.randint(3, 8)
        
        operation = self.progress_manager.create_operation(
            f"test_{test_file}",
            f"Running {test_file}",
            total=num_tests
        )
        try:
            
            with with_operation_logging(self.logger, operation.operation_id, f"TestFile:{test_file}") as logger:
                
                results = {
                    "total": num_tests,
                    "passed": 0,
                    "failed": 0,
                    "skipped": 0,
                    "failures": []
                }
                
                for i in range(num_tests):
                    test_name = f"test_{i+1}"
                    
                    # Simulate test execution
                    await asyncio.sleep(random.uniform(0.1, 0.3))
                    
                    # Simulate test results (90% pass rate)
                    if random.random() < 0.9:
                        results["passed"] += 1
                        logger.debug(f"Test {test_name} passed")
                    else:
                        results["failed"] += 1
                        error_msg = f"Assertion failed in {test_name}"
                        results["failures"].append({
                            "test": test_name,
                            "error": error_msg
                        })
                        logger.warning(f"Test {test_name} failed: {error_msg}")
                    
                    operation.update(i + 1, f"Completed {test_name}")
                
                operation.complete(f"File {test_file} completed")
                return results
        except Exception as e:
            operation.fail(f"Test file {test_file} failed: {str(e)}")
            raise


async def demonstrate_error_handling(progress_manager: MultiOperationProgressManager) -> None:
    """Demonstrate error handling and recovery."""
    
    logger = get_logger(__name__, progress_manager)
    
    operation = progress_manager.create_operation(
        "error_demo",
        "Demonstrating error handling",
        total=3
    )
    try:
        
        with with_operation_logging(logger, operation.operation_id, "ErrorDemo") as logger:
            
            # Step 1: Normal operation
            logger.info("Performing normal operation")
            await asyncio.sleep(1)
            operation.update(1, "Normal operation completed")
            
            # Step 2: Operation that will fail
            logger.info("Performing operation that will fail")
            try:
                await asyncio.sleep(0.5)
                raise ValueError("Simulated error for demonstration")
            except Exception as e:
                logger.error(f"Operation failed: {str(e)}", metadata={"error_type": type(e).__name__})
                # Continue with recovery instead of failing the operation
            
            # Step 3: Recovery operation
            logger.info("Performing recovery operation")
            await asyncio.sleep(1)
            operation.update(3, "Recovery completed")
            
            operation.complete("Error handling demonstration completed")
    except Exception as e:
        operation.fail(f"Error demo failed: {str(e)}")
        raise


async def demonstrate_cancellation(progress_manager: MultiOperationProgressManager) -> None:
    """Demonstrate operation cancellation."""
    
    logger = get_logger(__name__, progress_manager)
    
    operation = progress_manager.create_operation(
        "cancellation_demo",
        "Demonstrating cancellation",
        total=10
    )
    try:
        
        with with_operation_logging(logger, operation.operation_id, "CancellationDemo") as logger:
            
            logger.info("Starting long-running operation")
            
            for i in range(10):
                # Check for cancellation
                if operation.is_cancelled():
                    logger.info("Operation was cancelled")
                    break
                
                logger.debug(f"Processing step {i+1}")
                await asyncio.sleep(0.5)
                operation.update(i + 1, f"Completed step {i+1}")
                
                # Simulate cancellation after 3 steps
                if i == 2:
                    logger.info("Requesting cancellation")
                    operation.cancel("User requested cancellation")
            
            if operation.is_cancelled():
                logger.info("Operation cancelled successfully")
            else:
                operation.complete("Operation completed normally")
    except Exception as e:
        operation.fail(f"Cancellation demo failed: {str(e)}")
        raise


async def main():
    """Main demo function."""
    
    print("🚀 Live Status and Progress Reporting System Demo")
    print("=" * 60)
    
    # Setup logging
    log_config = LoggingConfig(
        log_level=LogLevel.INFO,
        log_file="demo_logs/progress_demo.log",
        console_output=True,
        structured_format=False,  # Use human-readable format for demo
        show_progress=True,
        colored_output=True
    )
    setup_logging(log_config)
    
    # Create progress manager with console reporter
    console_reporter = ConsoleProgressReporter()
    progress_manager = MultiOperationProgressManager(console_reporter)
    logger = get_logger(__name__, progress_manager)
    
    logger.info("Starting Live Status and Progress Reporting Demo")
    
    try:
        # Demo 1: Code Generation
        print("\n📝 Demo 1: Code Generation with Progress Tracking")
        print("-" * 50)
        
        generator = DemoCodeGenerator(progress_manager)
        project_result = await generator.generate_project(
            "MyAwesomeApp",
            ["authentication", "database", "api", "frontend", "tests"]
        )
        
        print(f"✅ Generated project with {project_result['total_files']} files")
        
        # Demo 2: Test Execution
        print("\n🧪 Demo 2: Test Suite Execution")
        print("-" * 50)
        
        test_runner = DemoTestRunner(progress_manager)
        test_files = [f for f in project_result['files_generated'] if 'test' in f]
        
        if test_files:
            test_results = await test_runner.run_test_suite(test_files)
            print(f"✅ Test suite completed: {test_results['passed']}/{test_results['total_tests']} passed")
        else:
            print("⚠️  No test files found to run")
        
        # Demo 3: Error Handling
        print("\n❌ Demo 3: Error Handling")
        print("-" * 50)
        
        await demonstrate_error_handling(progress_manager)
        print("✅ Error handling demonstration completed")
        
        # Demo 4: Cancellation
        print("\n🛑 Demo 4: Operation Cancellation")
        print("-" * 50)
        
        await demonstrate_cancellation(progress_manager)
        print("✅ Cancellation demonstration completed")
        
        # Demo 5: Multi-operation Status
        print("\n📊 Demo 5: Multi-Operation Status Summary")
        print("-" * 50)
        
        # Display final status of all operations
        all_operations = progress_manager.reporter.get_all_operations()
        
        print(f"\nTotal operations tracked: {len(all_operations)}")
        
        status_counts = {}
        operations_list = list(all_operations.values())
        for op in operations_list:
            status = op.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        for status, count in status_counts.items():
            print(f"  {status}: {count}")
        
        # Show recent operations
        print("\nRecent operations:")
        for op in operations_list[-5:]:  # Show last 5 operations
            duration = op.elapsed_time.total_seconds() if op.elapsed_time else 0
            print(f"  [{op.status.value}] {op.description} ({duration:.1f}s)")
        
        logger.info("Demo completed successfully")
        print("\n🎉 Demo completed successfully!")
        print(f"📁 Check 'demo_logs/progress_demo.log' for detailed structured logs")
        
    except Exception as e:
        logger.error(f"Demo failed: {str(e)}")
        print(f"\n❌ Demo failed: {str(e)}")
        raise
    
    finally:
        # No cleanup needed for MultiOperationProgressManager
        pass


if __name__ == "__main__":
    asyncio.run(main())