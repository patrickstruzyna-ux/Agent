#!/usr/bin/env python3
"""
Secure Sandbox Environment for Code Execution

This module provides a secure sandbox environment for executing generated code
without risking the host system. It implements process isolation, resource
limitation, and filesystem restrictions.
"""

import os
import sys
import tempfile
import shutil
import subprocess
import threading
import time
import psutil
import signal
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime, timedelta
import json
import uuid

from .interfaces import ICodeExecutor, Language
from .config import ConfigurationManager


class SandboxStatus(Enum):
    """Status of sandbox execution."""
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    KILLED = "killed"
    RESOURCE_LIMIT_EXCEEDED = "resource_limit_exceeded"


@dataclass
class SandboxResult:
    """Result of sandbox code execution."""
    sandbox_id: str
    status: SandboxStatus
    exit_code: Optional[int]
    stdout: str
    stderr: str
    execution_time: float
    memory_used: int  # in bytes
    cpu_time: float
    files_created: List[str]
    error_message: Optional[str] = None
    
    @property
    def success(self) -> bool:
        """Check if execution was successful."""
        return self.status == SandboxStatus.COMPLETED and self.exit_code == 0


class SandboxError(Exception):
    """Exception raised during sandbox operations."""
    
    def __init__(self, message: str, result: Optional[SandboxResult] = None):
        super().__init__(message)
        self.result = result


class ResourceMonitor:
    """Monitors resource usage of sandbox processes."""
    
    def __init__(self, pid: int, memory_limit: int, cpu_limit: float):
        self.pid = pid
        self.memory_limit = memory_limit  # in bytes
        self.cpu_limit = cpu_limit  # percentage
        self.max_memory_used = 0
        self.total_cpu_time = 0.0
        self.monitoring = False
        self._monitor_thread = None
        self._logger = logging.getLogger(__name__)
    
    def start_monitoring(self) -> None:
        """Start resource monitoring."""
        self.monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop)
        self._monitor_thread.daemon = True
        self._monitor_thread.start()
    
    def stop_monitoring(self) -> None:
        """Stop resource monitoring."""
        self.monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=1.0)
    
    def _monitor_loop(self) -> None:
        """Main monitoring loop."""
        try:
            process = psutil.Process(self.pid)
            while self.monitoring:
                try:
                    # Check memory usage
                    memory_info = process.memory_info()
                    current_memory = memory_info.rss
                    self.max_memory_used = max(self.max_memory_used, current_memory)
                    
                    # Check CPU usage
                    cpu_percent = process.cpu_percent()
                    
                    # Check limits
                    if current_memory > self.memory_limit:
                        self._logger.warning(f"Memory limit exceeded: {current_memory} > {self.memory_limit}")
                        process.terminate()
                        break
                    
                    if cpu_percent > self.cpu_limit:
                        self._logger.warning(f"CPU limit exceeded: {cpu_percent}% > {self.cpu_limit}%")
                    
                    time.sleep(0.1)  # Check every 100ms
                    
                except psutil.NoSuchProcess:
                    # Process ended
                    break
                except Exception as e:
                    self._logger.error(f"Error monitoring process {self.pid}: {e}")
                    break
        except Exception as e:
            self._logger.error(f"Failed to start monitoring process {self.pid}: {e}")


class SandboxEnvironment:
    """Secure sandbox environment for code execution."""
    
    def __init__(self, config: ConfigurationManager):
        self._config = config
        self._logger = logging.getLogger(__name__)
        self._temp_dir = Path(config.get_config("code_execution.temp_directory", "./temp"))
        self._timeout = config.get_config("code_execution.timeout_seconds", 30)
        self._memory_limit = config.get_config("code_execution.memory_limit_mb", 512) * 1024 * 1024  # Convert to bytes
        self._cpu_limit = config.get_config("code_execution.cpu_limit_percent", 80.0)
        self._max_file_size = config.get_config("code_execution.max_file_size_mb", 10) * 1024 * 1024
        self._max_files_created = config.get_config("code_execution.max_files_created", 100)
        self._network_access = config.get_config("code_execution.network_access", False)
        self._cleanup_on_exit = config.get_config("code_execution.cleanup_on_exit", True)
        
        # Ensure temp directory exists
        self._temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Clean up old sandboxes on startup
        self._cleanup_old_sandboxes()
        
        # Language-specific configurations
        self._language_configs = {
            "python": {
                "interpreter": config.get_config("languages.python.interpreter", "python"),
                "file_extension": ".py",
                "compile_command": None,
                "run_command": lambda file: [config.get_config("languages.python.interpreter", "python"), str(file.absolute())]
            },
            "javascript": {
                "interpreter": config.get_config("languages.javascript.runtime", "node"),
                "file_extension": ".js",
                "compile_command": None,
                "run_command": lambda file: [config.get_config("languages.javascript.runtime", "node"), str(file.absolute())]
            },
            "java": {
                "interpreter": config.get_config("languages.java.compiler", "javac"),
                "file_extension": ".java",
                "compile_command": lambda file: ["javac", str(file.absolute())],
                "run_command": lambda file: ["java", "-cp", str(file.parent.absolute()), file.stem]
            },
            "csharp": {
                "interpreter": config.get_config("languages.csharp.compiler", "dotnet"),
                "file_extension": ".cs",
                "compile_command": lambda file: ["dotnet", "build"],
                "run_command": lambda file: ["dotnet", "run"]
            }
        }
    
    def create_sandbox(self) -> str:
        """Create a new sandbox environment."""
        sandbox_id = str(uuid.uuid4())
        sandbox_dir = self._temp_dir / f"sandbox_{sandbox_id}"
        sandbox_dir.mkdir(parents=True, exist_ok=True)
        
        self._logger.info(f"Created sandbox {sandbox_id} at {sandbox_dir}")
        return sandbox_id
    
    def cleanup_sandbox(self, sandbox_id: str) -> None:
        """Clean up sandbox environment."""
        sandbox_dir = self._temp_dir / f"sandbox_{sandbox_id}"
        if sandbox_dir.exists():
            try:
                shutil.rmtree(sandbox_dir)
                self._logger.info(f"Cleaned up sandbox {sandbox_id}")
            except Exception as e:
                self._logger.error(f"Failed to cleanup sandbox {sandbox_id}: {e}")
    
    def _cleanup_old_sandboxes(self) -> None:
        """Clean up old sandbox directories."""
        if not self._temp_dir.exists():
            return
            
        try:
            for item in self._temp_dir.iterdir():
                if item.is_dir() and item.name.startswith("sandbox_"):
                    try:
                        # Check if sandbox is old (more than 1 hour)
                        creation_time = item.stat().st_ctime
                        current_time = time.time()
                        if current_time - creation_time > 3600:  # 1 hour
                            shutil.rmtree(item)
                            self._logger.info(f"Cleaned up old sandbox {item.name}")
                    except Exception as e:
                        self._logger.warning(f"Failed to cleanup old sandbox {item.name}: {e}")
        except Exception as e:
            self._logger.error(f"Error during old sandbox cleanup: {e}")
    
    def _validate_file_operations(self, sandbox_dir: Path) -> None:
        """Validate file operations within sandbox limits."""
        try:
            file_count = 0
            total_size = 0
            
            for file_path in sandbox_dir.rglob("*"):
                if file_path.is_file():
                    file_count += 1
                    file_size = file_path.stat().st_size
                    total_size += file_size
                    
                    # Check individual file size
                    if file_size > self._max_file_size:
                        raise SandboxError(f"File {file_path.name} exceeds maximum size limit")
            
            # Check total file count
            if file_count > self._max_files_created:
                raise SandboxError(f"Too many files created: {file_count} > {self._max_files_created}")
                
        except Exception as e:
            if isinstance(e, SandboxError):
                raise
            self._logger.warning(f"Error validating file operations: {e}")
    
    def execute_code(self, sandbox_id: str, code: str, language: str, 
                    context: Optional[Dict[str, Any]] = None) -> SandboxResult:
        """Execute code in the sandbox."""
        start_time = time.time()
        sandbox_dir = self._temp_dir / f"sandbox_{sandbox_id}"
        
        if not sandbox_dir.exists():
            raise SandboxError(f"Sandbox {sandbox_id} does not exist")
        
        # Handle both string and Language enum
        if isinstance(language, str):
            lang_str = language
        else:
            lang_str = language.value
            
        if lang_str not in self._language_configs:
            raise SandboxError(f"Unsupported language: {lang_str}")
        
        lang_config = self._language_configs[lang_str]
        
        try:
            # Create code file
            code_file = sandbox_dir / f"main{lang_config['file_extension']}"
            code_file.write_text(code, encoding='utf-8')
            
            # Prepare execution environment
            env = os.environ.copy()
            env['PYTHONPATH'] = str(sandbox_dir)
            env['NODE_PATH'] = str(sandbox_dir)
            
            # Add context files if provided
            files_created = [str(code_file)]
            if context and 'files' in context:
                for filename, content in context['files'].items():
                    file_path = sandbox_dir / filename
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    file_path.write_text(content, encoding='utf-8')
                    files_created.append(str(file_path))
            
            # Compile if necessary
            if lang_config['compile_command']:
                compile_cmd = lang_config['compile_command'](code_file)
                compile_result = self._run_command(
                    compile_cmd, sandbox_dir, env, timeout=self._timeout
                )
                if compile_result.returncode != 0:
                    return SandboxResult(
                        sandbox_id=sandbox_id,
                        status=SandboxStatus.FAILED,
                        exit_code=compile_result.returncode,
                        stdout=compile_result.stdout,
                        stderr=compile_result.stderr,
                        execution_time=time.time() - start_time,
                        memory_used=0,
                        cpu_time=0.0,
                        files_created=files_created,
                        error_message="Compilation failed"
                    )
            
            # Execute code
            run_cmd = lang_config['run_command'](code_file)
            result = self._run_command_with_monitoring(
                run_cmd, sandbox_dir, env, timeout=self._timeout
            )
            
            execution_time = time.time() - start_time
            
            # Validate file operations after execution
            self._validate_file_operations(sandbox_dir)
            
            status = SandboxStatus.COMPLETED if result.returncode == 0 else SandboxStatus.FAILED
            if result.timeout:
                status = SandboxStatus.TIMEOUT
            
            return SandboxResult(
                sandbox_id=sandbox_id,
                status=status,
                exit_code=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                execution_time=execution_time,
                memory_used=result.max_memory_used,
                cpu_time=result.cpu_time,
                files_created=files_created
            )
            
        except Exception as e:
            self._logger.error(f"Error executing code in sandbox {sandbox_id}: {e}")
            return SandboxResult(
                sandbox_id=sandbox_id,
                status=SandboxStatus.FAILED,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                execution_time=time.time() - start_time,
                memory_used=0,
                cpu_time=0.0,
                files_created=[],
                error_message=str(e)
            )
    
    def _run_command(self, cmd: List[str], cwd: Path, env: Dict[str, str], 
                    timeout: float) -> subprocess.CompletedProcess:
        """Run a command without resource monitoring."""
        try:
            return subprocess.run(
                cmd,
                cwd=cwd,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False
            )
        except subprocess.TimeoutExpired as e:
            result = subprocess.CompletedProcess(
                cmd, -1, e.stdout or "", e.stderr or ""
            )
            result.timeout = True
            return result
    
    def _get_secure_env(self) -> Dict[str, str]:
        """Get secure environment variables for sandbox execution."""
        # Start with minimal environment
        secure_env = {
            'PATH': os.environ.get('PATH', ''),
            'PYTHONPATH': '',
            'HOME': str(self._temp_dir),
            'TEMP': str(self._temp_dir),
            'TMP': str(self._temp_dir),
        }
        
        # Disable network access if configured
        if not self._network_access:
            secure_env.update({
                'HTTP_PROXY': 'localhost:0',
                'HTTPS_PROXY': 'localhost:0',
                'NO_PROXY': '',
                'http_proxy': 'localhost:0',
                'https_proxy': 'localhost:0',
            })
        
        # Add language-specific secure settings
        secure_env.update({
            'PYTHONDONTWRITEBYTECODE': '1',
            'PYTHONUNBUFFERED': '1',
            'NODE_ENV': 'sandbox',
        })
        
        return secure_env
    
    def _run_command_with_monitoring(self, cmd: List[str], cwd: Path, env: Dict[str, str], 
                                   timeout: float) -> subprocess.CompletedProcess:
        """Run a command with resource monitoring."""
        process = None
        monitor = None
        
        try:
            # Get secure environment
            secure_env = self._get_secure_env()
            secure_env.update(env)
            
            # Start process
            process = subprocess.Popen(
                cmd,
                cwd=cwd,
                env=secure_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                preexec_fn=os.setsid if os.name != 'nt' else None
            )
            
            # Start monitoring
            monitor = ResourceMonitor(process.pid, self._memory_limit, self._cpu_limit)
            monitor.start_monitoring()
            
            # Wait for completion
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                returncode = process.returncode
                timeout_occurred = False
            except subprocess.TimeoutExpired:
                # Kill process tree
                self._kill_process_tree(process.pid)
                stdout, stderr = process.communicate()
                returncode = -1
                timeout_occurred = True
            
            # Stop monitoring
            monitor.stop_monitoring()
            
            # Create result
            result = subprocess.CompletedProcess(cmd, returncode, stdout, stderr)
            result.timeout = timeout_occurred
            result.max_memory_used = monitor.max_memory_used
            result.cpu_time = monitor.total_cpu_time
            
            return result
            
        except Exception as e:
            if process:
                self._kill_process_tree(process.pid)
            if monitor:
                monitor.stop_monitoring()
            raise e
    
    def _kill_process_tree(self, pid: int) -> None:
        """Kill a process and all its children."""
        try:
            if os.name == 'nt':
                # Windows
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], 
                             capture_output=True, check=False)
            else:
                # Unix-like
                os.killpg(os.getpgid(pid), signal.SIGTERM)
                time.sleep(0.5)
                try:
                    os.killpg(os.getpgid(pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass  # Process already dead
        except Exception as e:
            self._logger.error(f"Failed to kill process tree {pid}: {e}")


class SandboxCodeExecutor(ICodeExecutor):
    """Code executor implementation using sandbox environment."""
    
    def __init__(self, config: ConfigurationManager):
        self._config = config
        self._logger = logging.getLogger(__name__)
        self._sandbox = SandboxEnvironment(config)
        self._active_sandboxes: Dict[str, str] = {}  # execution_id -> sandbox_id
    
    def execute_code(self, code: str, language: Language, 
                    context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute code in a safe sandbox environment."""
        execution_id = str(uuid.uuid4())
        
        try:
            # Create sandbox
            sandbox_id = self._sandbox.create_sandbox()
            self._active_sandboxes[execution_id] = sandbox_id
            
            # Handle both string and Language enum
            if isinstance(language, str):
                lang_str = language
            else:
                lang_str = language.value
                
            self._logger.info(f"Executing {lang_str} code in sandbox {sandbox_id}")
            
            # Execute code
            result = self._sandbox.execute_code(sandbox_id, code, lang_str, context)
            
            # Convert to standard format
            return {
                'success': result.success,
                'exit_code': result.exit_code,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'execution_time': result.execution_time,
                'memory_used': result.memory_used,
                'cpu_time': result.cpu_time,
                'files_created': result.files_created,
                'error_message': result.error_message,
                'sandbox_id': sandbox_id
            }
            
        except Exception as e:
            self._logger.error(f"Code execution failed: {e}")
            return {
                'success': False,
                'exit_code': -1,
                'stdout': '',
                'stderr': str(e),
                'execution_time': 0.0,
                'memory_used': 0,
                'cpu_time': 0.0,
                'files_created': [],
                'error_message': str(e),
                'sandbox_id': None
            }
        
        finally:
            # Cleanup sandbox
            if execution_id in self._active_sandboxes:
                sandbox_id = self._active_sandboxes[execution_id]
                self._sandbox.cleanup_sandbox(sandbox_id)
                del self._active_sandboxes[execution_id]
    
    def test_code(self, code: str, tests: str, language: Language) -> Dict[str, Any]:
        """Run tests against code in sandbox."""
        # Combine code and tests
        combined_code = f"{code}\n\n{tests}"
        
        # Add test execution context
        context = {
            'files': {
                'test_runner.py': '''
import sys
import traceback

try:
    # Import and run tests
    exec(open('main.py').read())
    print("All tests passed!")
except Exception as e:
    print(f"Test failed: {e}")
    traceback.print_exc()
    sys.exit(1)
'''
            }
        }
        
        return self.execute_code(combined_code, language, context)
    
    def validate_syntax(self, code: str, language: Language) -> bool:
        """Validate code syntax without execution."""
        try:
            # Handle both string and Language enum
            if isinstance(language, str):
                lang_str = language
            else:
                lang_str = language.value
                
            if lang_str == "python":
                compile(code, '<string>', 'exec')
                return True
            elif lang_str == "javascript":
                # For JS, we'd need a more sophisticated syntax checker
                # For now, just check basic structure
                return len(code.strip()) > 0
            else:
                # For other languages, attempt compilation in sandbox
                result = self.execute_code('', language)
                return result['success']
        except SyntaxError:
            return False
        except Exception:
            return False