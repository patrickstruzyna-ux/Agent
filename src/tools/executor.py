"""Tool executor for running external processes safely."""

import asyncio
import logging
import os
import subprocess
import threading
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Union, Callable, Any, Tuple
from datetime import datetime, timedelta


class ToolStatus(Enum):
    """Status of tool execution."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


@dataclass
class ToolResult:
    """Result of tool execution."""
    command: str
    args: List[str]
    status: ToolStatus
    exit_code: Optional[int]
    stdout: str
    stderr: str
    execution_time: float
    started_at: datetime
    finished_at: Optional[datetime]
    working_directory: Optional[str] = None
    environment: Optional[Dict[str, str]] = None
    error_message: Optional[str] = None
    
    @property
    def success(self) -> bool:
        """Check if execution was successful."""
        return self.status == ToolStatus.COMPLETED and self.exit_code == 0
    
    @property
    def full_command(self) -> str:
        """Get the full command string."""
        return f"{self.command} {' '.join(self.args)}"


class ToolError(Exception):
    """Exception raised during tool execution."""
    
    def __init__(self, message: str, result: Optional[ToolResult] = None):
        super().__init__(message)
        self.result = result


class ToolExecutor:
    """Executes external tools and processes safely."""
    
    def __init__(self, 
                 default_timeout: float = 300.0,
                 max_output_size: int = 10 * 1024 * 1024,  # 10MB
                 allowed_commands: Optional[List[str]] = None,
                 blocked_commands: Optional[List[str]] = None):
        self._logger = logging.getLogger(__name__)
        self._default_timeout = default_timeout
        self._max_output_size = max_output_size
        self._allowed_commands = set(allowed_commands or [])
        self._blocked_commands = set(blocked_commands or [
            'rm', 'del', 'format', 'fdisk', 'mkfs',
            'shutdown', 'reboot', 'halt', 'poweroff',
            'sudo', 'su', 'passwd', 'chmod', 'chown'
        ])
        
        # Progress tracking
        self._active_processes: Dict[str, subprocess.Popen] = {}
        self._progress_callbacks: Dict[str, Callable[[str, float], None]] = {}
        self._lock = threading.RLock()
    
    def execute(self, 
                command: str,
                args: Optional[List[str]] = None,
                working_directory: Optional[str] = None,
                environment: Optional[Dict[str, str]] = None,
                timeout: Optional[float] = None,
                capture_output: bool = True,
                shell: bool = False,
                progress_callback: Optional[Callable[[str, float], None]] = None) -> ToolResult:
        """Execute a tool synchronously."""
        
        args = args or []
        timeout = timeout or self._default_timeout
        started_at = datetime.now()
        
        # Validate command
        if not self._is_command_allowed(command):
            raise ToolError(f"Command '{command}' is not allowed")
        
        # Prepare environment
        exec_env = os.environ.copy()
        if environment:
            exec_env.update(environment)
        
        # Prepare working directory
        work_dir = None
        if working_directory:
            work_dir = str(Path(working_directory).resolve())
            if not Path(work_dir).exists():
                raise ToolError(f"Working directory does not exist: {work_dir}")
        
        process_id = f"{command}_{int(time.time() * 1000)}"
        
        try:
            # Build command
            if shell:
                cmd = f"{command} {' '.join(args)}"
            else:
                cmd = [command] + args
            
            self._logger.info(f"Executing: {command} {' '.join(args)}")
            
            # Start process
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE if capture_output else None,
                stderr=subprocess.PIPE if capture_output else None,
                cwd=work_dir,
                env=exec_env,
                shell=shell,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            with self._lock:
                self._active_processes[process_id] = process
                if progress_callback:
                    self._progress_callbacks[process_id] = progress_callback
            
            # Wait for completion with timeout
            try:
                if capture_output:
                    stdout, stderr = self._communicate_with_progress(
                        process, timeout, process_id
                    )
                else:
                    process.wait(timeout=timeout)
                    stdout, stderr = "", ""
                
                exit_code = process.returncode
                status = ToolStatus.COMPLETED if exit_code == 0 else ToolStatus.FAILED
                
            except subprocess.TimeoutExpired:
                self._logger.warning(f"Command timed out: {command}")
                process.kill()
                stdout, stderr = process.communicate()
                exit_code = -1
                status = ToolStatus.TIMEOUT
            
            finished_at = datetime.now()
            execution_time = (finished_at - started_at).total_seconds()
            
            # Truncate output if too large
            if len(stdout) > self._max_output_size:
                stdout = stdout[:self._max_output_size] + "\n[OUTPUT TRUNCATED]\n"
            if len(stderr) > self._max_output_size:
                stderr = stderr[:self._max_output_size] + "\n[OUTPUT TRUNCATED]\n"
            
            result = ToolResult(
                command=command,
                args=args,
                status=status,
                exit_code=exit_code,
                stdout=stdout,
                stderr=stderr,
                execution_time=execution_time,
                started_at=started_at,
                finished_at=finished_at,
                working_directory=work_dir,
                environment=environment
            )
            
            if not result.success:
                self._logger.warning(
                    f"Command failed: {command}, exit_code: {exit_code}, stderr: {stderr[:200]}"
                )
            
            return result
            
        except FileNotFoundError:
            error_msg = f"Command not found: {command}"
            self._logger.error(error_msg)
            raise ToolError(error_msg)
        
        except Exception as e:
            error_msg = f"Failed to execute command: {command}, error: {str(e)}"
            self._logger.error(error_msg)
            raise ToolError(error_msg)
        
        finally:
            with self._lock:
                self._active_processes.pop(process_id, None)
                self._progress_callbacks.pop(process_id, None)
    
    async def execute_async(self, 
                           command: str,
                           args: Optional[List[str]] = None,
                           working_directory: Optional[str] = None,
                           environment: Optional[Dict[str, str]] = None,
                           timeout: Optional[float] = None,
                           progress_callback: Optional[Callable[[str, float], None]] = None) -> ToolResult:
        """Execute a tool asynchronously."""
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            lambda: self.execute(
                command, args, working_directory, environment, 
                timeout, True, False, progress_callback
            )
        )
    
    def execute_streaming(self,
                         command: str,
                         args: Optional[List[str]] = None,
                         working_directory: Optional[str] = None,
                         environment: Optional[Dict[str, str]] = None,
                         output_callback: Optional[Callable[[str], None]] = None) -> ToolResult:
        """Execute a tool with real-time output streaming."""
        
        args = args or []
        started_at = datetime.now()
        
        # Validate command
        if not self._is_command_allowed(command):
            raise ToolError(f"Command '{command}' is not allowed")
        
        # Prepare environment
        exec_env = os.environ.copy()
        if environment:
            exec_env.update(environment)
        
        # Prepare working directory
        work_dir = None
        if working_directory:
            work_dir = str(Path(working_directory).resolve())
            if not Path(work_dir).exists():
                raise ToolError(f"Working directory does not exist: {work_dir}")
        
        try:
            cmd = [command] + args
            self._logger.info(f"Streaming execution: {command} {' '.join(args)}")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                cwd=work_dir,
                env=exec_env,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            output_lines = []
            
            # Stream output
            for line in iter(process.stdout.readline, ''):
                output_lines.append(line)
                if output_callback:
                    output_callback(line.rstrip())
            
            process.wait()
            
            finished_at = datetime.now()
            execution_time = (finished_at - started_at).total_seconds()
            
            stdout = ''.join(output_lines)
            
            result = ToolResult(
                command=command,
                args=args,
                status=ToolStatus.COMPLETED if process.returncode == 0 else ToolStatus.FAILED,
                exit_code=process.returncode,
                stdout=stdout,
                stderr="",
                execution_time=execution_time,
                started_at=started_at,
                finished_at=finished_at,
                working_directory=work_dir,
                environment=environment
            )
            
            return result
            
        except Exception as e:
            error_msg = f"Failed to execute streaming command: {command}, error: {str(e)}"
            self._logger.error(error_msg)
            raise ToolError(error_msg)
    
    def cancel_process(self, process_id: str) -> bool:
        """Cancel a running process."""
        with self._lock:
            if process_id in self._active_processes:
                process = self._active_processes[process_id]
                try:
                    process.terminate()
                    # Give it a moment to terminate gracefully
                    time.sleep(1)
                    if process.poll() is None:
                        process.kill()
                    return True
                except Exception as e:
                    self._logger.error(f"Failed to cancel process {process_id}: {e}")
                    return False
        return False
    
    def get_active_processes(self) -> List[str]:
        """Get list of active process IDs."""
        with self._lock:
            return list(self._active_processes.keys())
    
    def _communicate_with_progress(self, 
                                  process: subprocess.Popen, 
                                  timeout: float,
                                  process_id: str) -> Tuple[str, str]:
        """Communicate with process while reporting progress."""
        
        start_time = time.time()
        stdout_lines = []
        stderr_lines = []
        
        # Use select on Unix-like systems, polling on Windows
        if os.name == 'nt':  # Windows
            return self._communicate_windows(process, timeout, process_id)
        else:
            return self._communicate_unix(process, timeout, process_id)
    
    def _communicate_windows(self, 
                           process: subprocess.Popen, 
                           timeout: float,
                           process_id: str) -> Tuple[str, str]:
        """Windows-specific communication with progress."""
        
        start_time = time.time()
        
        def read_output(pipe, lines):
            try:
                for line in iter(pipe.readline, ''):
                    if line:
                        lines.append(line)
                    else:
                        break
            except Exception:
                pass
        
        stdout_lines = []
        stderr_lines = []
        
        # Start threads to read output
        stdout_thread = threading.Thread(
            target=read_output, 
            args=(process.stdout, stdout_lines)
        )
        stderr_thread = threading.Thread(
            target=read_output, 
            args=(process.stderr, stderr_lines)
        )
        
        stdout_thread.start()
        stderr_thread.start()
        
        # Wait for process with progress reporting
        while process.poll() is None:
            elapsed = time.time() - start_time
            if elapsed > timeout:
                raise subprocess.TimeoutExpired(process.args, timeout)
            
            # Report progress
            progress = min(elapsed / timeout, 0.95)  # Cap at 95% until completion
            callback = self._progress_callbacks.get(process_id)
            if callback:
                try:
                    callback(process_id, progress)
                except Exception:
                    pass
            
            time.sleep(0.1)
        
        # Wait for threads to finish
        stdout_thread.join(timeout=1)
        stderr_thread.join(timeout=1)
        
        # Final progress report
        callback = self._progress_callbacks.get(process_id)
        if callback:
            try:
                callback(process_id, 1.0)
            except Exception:
                pass
        
        return ''.join(stdout_lines), ''.join(stderr_lines)
    
    def _communicate_unix(self, 
                         process: subprocess.Popen, 
                         timeout: float,
                         process_id: str) -> Tuple[str, str]:
        """Unix-specific communication with progress."""
        
        # Fallback to simple communicate for Unix systems
        # In a real implementation, you'd use select() for better control
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            
            # Report final progress
            callback = self._progress_callbacks.get(process_id)
            if callback:
                try:
                    callback(process_id, 1.0)
                except Exception:
                    pass
            
            return stdout or '', stderr or ''
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
            return stdout or '', stderr or ''
    
    def _is_command_allowed(self, command: str) -> bool:
        """Check if a command is allowed to be executed."""
        
        # Check blocked commands
        if command in self._blocked_commands:
            return False
        
        # If allowed commands are specified, command must be in the list
        if self._allowed_commands and command not in self._allowed_commands:
            return False
        
        return True
    
    def add_allowed_command(self, command: str) -> None:
        """Add a command to the allowed list."""
        self._allowed_commands.add(command)
    
    def remove_allowed_command(self, command: str) -> None:
        """Remove a command from the allowed list."""
        self._allowed_commands.discard(command)
    
    def add_blocked_command(self, command: str) -> None:
        """Add a command to the blocked list."""
        self._blocked_commands.add(command)
    
    def remove_blocked_command(self, command: str) -> None:
        """Remove a command from the blocked list."""
        self._blocked_commands.discard(command)
    
    def get_allowed_commands(self) -> List[str]:
        """Get list of allowed commands."""
        return list(self._allowed_commands)
    
    def get_blocked_commands(self) -> List[str]:
        """Get list of blocked commands."""
        return list(self._blocked_commands)
    
    def validate_command(self, command: str) -> bool:
        """Validate if a command can be executed."""
        return self._is_command_allowed(command)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get executor statistics."""
        with self._lock:
            return {
                'active_processes': len(self._active_processes),
                'default_timeout': self._default_timeout,
                'max_output_size': self._max_output_size,
                'allowed_commands_count': len(self._allowed_commands),
                'blocked_commands_count': len(self._blocked_commands)
            }