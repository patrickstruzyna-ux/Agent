"""Configuration management for CodeMaster."""

import json
import os
from typing import Any, Dict, Optional
from pathlib import Path
import logging
from .interfaces import IConfigurationManager


class ConfigurationManager(IConfigurationManager):
    """Configuration manager implementation."""
    
    def __init__(self, config_file: Optional[str] = None):
        self._config: Dict[str, Any] = {}
        self._config_file = config_file
        self._logger = logging.getLogger(__name__)
        
        # Load default configuration
        self._load_defaults()
        
        # Load from file if specified
        if config_file and os.path.exists(config_file):
            self.load_config(config_file)
    
    def _load_defaults(self) -> None:
        """Load default configuration values."""
        self._config = {
            # General settings
            "app_name": "CodeMaster",
            "version": "0.1.0",
            "debug": False,
            "log_level": "INFO",
            
            # Code generation settings
            "code_generation": {
                "default_language": "python",
                "output_directory": "./generated",
                "template_directory": "./templates",
                "max_file_size": 1048576,  # 1MB
                "timeout_seconds": 300
            },
            
            # Project analysis settings
            "project_analysis": {
                "max_depth": 10,
                "ignore_patterns": [
                    "*.pyc",
                    "__pycache__",
                    ".git",
                    "node_modules",
                    ".env",
                    "*.log"
                ],
                "supported_extensions": [
                    ".py", ".js", ".java", ".cs", ".html", ".css",
                    ".json", ".xml", ".yaml", ".yml", ".md"
                ]
            },
            
            # File system settings
            "file_system": {
                "backup_enabled": True,
                "backup_directory": "./backups",
                "max_backups": 10,
                "safe_mode": True
            },
            
            # Tool integration settings
            "tool_integration": {
                "timeout_seconds": 600,
                "retry_attempts": 3,
                "allowed_commands": [
                    "npm", "pip", "git", "python", "node",
                    "javac", "java", "dotnet", "gcc", "make"
                ]
            },
            
            # Code execution settings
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
            },
            
            # Language-specific settings
            "languages": {
                "python": {
                    "interpreter": "python",
                    "package_manager": "pip",
                    "test_framework": "pytest"
                },
                "javascript": {
                    "runtime": "node",
                    "package_manager": "npm",
                    "test_framework": "jest"
                },
                "java": {
                    "compiler": "javac",
                    "runtime": "java",
                    "build_tool": "maven"
                },
                "csharp": {
                    "compiler": "dotnet",
                    "runtime": "dotnet",
                    "test_framework": "xunit"
                }
            },
            
            # UI settings
            "ui": {
                "language": "en",
                "color_output": True,
                "progress_bars": True,
                "verbose_output": False
            }
        }
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation."""
        keys = key.split('.')
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set_config(self, key: str, value: Any) -> None:
        """Set a configuration value using dot notation."""
        keys = key.split('.')
        config = self._config
        
        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
        
        self._logger.debug(f"Configuration updated: {key} = {value}")
    
    def load_config(self, config_path: str) -> None:
        """Load configuration from a JSON file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                file_config = json.load(f)
            
            # Merge with existing configuration
            self._merge_config(self._config, file_config)
            self._config_file = config_path
            
            self._logger.info(f"Configuration loaded from {config_path}")
            
        except FileNotFoundError:
            self._logger.warning(f"Configuration file not found: {config_path}")
        except json.JSONDecodeError as e:
            self._logger.error(f"Invalid JSON in configuration file {config_path}: {e}")
        except Exception as e:
            self._logger.error(f"Error loading configuration from {config_path}: {e}")
    
    def save_config(self, config_path: str = None) -> None:
        """Save configuration to a JSON file."""
        path = config_path or self._config_file
        
        if not path:
            raise ValueError("No configuration file path specified")
        
        try:
            # Ensure directory exists
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
            
            self._logger.info(f"Configuration saved to {path}")
            
        except Exception as e:
            self._logger.error(f"Error saving configuration to {path}: {e}")
            raise
    
    def _merge_config(self, base: Dict[str, Any], override: Dict[str, Any]) -> None:
        """Recursively merge configuration dictionaries."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    def get_all_config(self) -> Dict[str, Any]:
        """Get the entire configuration dictionary."""
        return self._config.copy()
    
    def reset_to_defaults(self) -> None:
        """Reset configuration to default values."""
        self._load_defaults()
        self._logger.info("Configuration reset to defaults")
    
    def validate_config(self) -> bool:
        """Validate the current configuration."""
        try:
            # Check required keys
            required_keys = [
                "app_name",
                "version",
                "code_generation",
                "project_analysis",
                "file_system",
                "tool_integration",
                "code_execution"
            ]
            
            for key in required_keys:
                if key not in self._config:
                    self._logger.error(f"Missing required configuration key: {key}")
                    return False
            
            # Validate specific settings
            if not isinstance(self.get_config("code_generation.timeout_seconds"), (int, float)):
                self._logger.error("code_generation.timeout_seconds must be a number")
                return False
            
            if not isinstance(self.get_config("project_analysis.max_depth"), int):
                self._logger.error("project_analysis.max_depth must be an integer")
                return False
            
            return True
            
        except Exception as e:
            self._logger.error(f"Configuration validation error: {e}")
            return False