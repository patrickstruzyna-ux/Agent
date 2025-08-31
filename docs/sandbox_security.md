# Sandbox Security Features

The Agent's sandbox environment provides a secure, isolated execution environment for generated code. This document outlines the security features and implementation details.

## Overview

The sandbox environment is designed to:
- Isolate code execution from the host system
- Limit resource consumption
- Prevent unauthorized file system access
- Restrict network access
- Monitor and control process execution

## Security Features

### 1. File System Isolation

- **Isolated Directories**: Each sandbox execution runs in a unique temporary directory
- **File Size Limits**: Individual files cannot exceed 10MB by default
- **File Count Limits**: Maximum of 100 files can be created per sandbox
- **Automatic Cleanup**: Sandbox directories are automatically cleaned up after execution
- **Old Sandbox Cleanup**: Sandboxes older than 1 hour are automatically removed

### 2. Resource Monitoring

- **Memory Limits**: Configurable memory limits (default: 512MB)
- **CPU Limits**: Configurable CPU usage limits (default: 80%)
- **Execution Timeout**: Configurable timeout for code execution (default: 30 seconds)
- **Process Monitoring**: Real-time monitoring of resource usage during execution

### 3. Network Isolation

- **Proxy Configuration**: Network requests are redirected to localhost:0 when disabled
- **Environment Variables**: HTTP/HTTPS proxy settings prevent external network access
- **Configurable Access**: Network access can be enabled/disabled via configuration

### 4. Environment Security

- **Minimal Environment**: Only essential environment variables are provided
- **Secure Paths**: HOME, TEMP, and TMP directories point to sandbox
- **Language-Specific Settings**: Secure defaults for Python, Node.js, etc.
- **Bytecode Prevention**: Python bytecode generation is disabled

### 5. Process Isolation

- **Subprocess Control**: Limited subprocess execution capabilities
- **Process Tree Termination**: Ability to kill entire process trees
- **Signal Handling**: Proper signal handling for process termination

## Configuration

The sandbox can be configured through the `ConfigurationManager`:

```python
config = {
    "code_execution": {
        "sandbox_enabled": True,
        "timeout_seconds": 30,
        "memory_limit_mb": 512,
        "cpu_limit_percent": 80.0,
        "temp_directory": "./temp",
        "max_file_size_mb": 10,
        "max_files_created": 100,
        "network_access": False,
        "cleanup_on_exit": True,
        "preserve_on_error": False
    }
}
```

## Supported Languages

The sandbox supports secure execution of:

- **Python**: With restricted imports and secure environment
- **JavaScript/Node.js**: With npm package management
- **Java**: With Maven build tool support
- **C#**: With .NET runtime and xUnit testing

## Security Validation

The sandbox includes comprehensive security validation:

1. **File Operations**: Validates file sizes and counts after execution
2. **Resource Usage**: Monitors memory and CPU usage during execution
3. **Network Access**: Prevents unauthorized network connections
4. **Environment Variables**: Ensures secure environment setup

## Error Handling

The sandbox provides detailed error reporting for:

- **Security Violations**: File size/count limits exceeded
- **Resource Exhaustion**: Memory/CPU limits exceeded
- **Timeout Errors**: Execution time limits exceeded
- **Compilation Errors**: Language-specific compilation failures
- **Runtime Errors**: Execution failures with detailed stack traces

## Testing

Comprehensive test suite covers:

- Basic sandbox functionality
- Security feature validation
- Resource limit enforcement
- Network isolation verification
- Environment variable security
- Error handling scenarios

## Best Practices

1. **Regular Cleanup**: Enable automatic cleanup to prevent disk space issues
2. **Resource Limits**: Set appropriate limits based on expected workload
3. **Network Security**: Disable network access unless specifically required
4. **Monitoring**: Monitor sandbox usage and performance metrics
5. **Updates**: Keep security features updated with latest best practices

## Implementation Details

### Key Classes

- `SandboxEnvironment`: Main sandbox management class
- `ResourceMonitor`: Real-time resource monitoring
- `SandboxCodeExecutor`: High-level code execution interface
- `SandboxResult`: Execution result container
- `SandboxError`: Security violation exception

### Security Mechanisms

1. **Process Isolation**: Uses subprocess with restricted environment
2. **File System Restrictions**: Temporary directories with size/count limits
3. **Network Blocking**: Proxy redirection and environment variable control
4. **Resource Monitoring**: psutil-based real-time monitoring
5. **Timeout Enforcement**: Signal-based process termination

## Future Enhancements

Planned security improvements:

- Container-based isolation (Docker/Podman)
- Advanced network filtering
- Syscall filtering
- Enhanced resource quotas
- Audit logging
- Security policy enforcement

This sandbox environment provides a robust foundation for secure code execution while maintaining flexibility for various programming languages and use cases.