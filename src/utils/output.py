"""Output formatting utilities for CodeMaster."""

import json
import sys
from enum import Enum
from typing import Any, Dict, List, Optional, Union
from dataclasses import asdict, is_dataclass


class OutputFormat(Enum):
    """Available output formats."""
    TEXT = "text"
    JSON = "json"
    TABLE = "table"
    MARKDOWN = "markdown"


class OutputFormatter:
    """Handles formatting and output of data in various formats."""
    
    def __init__(self, format_type: OutputFormat = OutputFormat.TEXT, 
                 color: bool = True, file=None):
        """Initialize the output formatter.
        
        Args:
            format_type: The output format to use
            color: Whether to use colored output (for text format)
            file: File object to write to (defaults to stdout)
        """
        self.format_type = format_type
        self.color = color and sys.stdout.isatty()
        self.file = file or sys.stdout
    
    def format_data(self, data: Any, title: Optional[str] = None) -> str:
        """Format data according to the specified format.
        
        Args:
            data: Data to format
            title: Optional title for the output
            
        Returns:
            Formatted string
        """
        if self.format_type == OutputFormat.JSON:
            return self._format_json(data)
        elif self.format_type == OutputFormat.TABLE:
            return self._format_table(data, title)
        elif self.format_type == OutputFormat.MARKDOWN:
            return self._format_markdown(data, title)
        else:
            return self._format_text(data, title)
    
    def print(self, data: Any, title: Optional[str] = None):
        """Print formatted data.
        
        Args:
            data: Data to print
            title: Optional title for the output
        """
        formatted = self.format_data(data, title)
        print(formatted, file=self.file)
    
    def _format_json(self, data: Any) -> str:
        """Format data as JSON."""
        # Convert dataclasses to dicts
        if is_dataclass(data):
            data = asdict(data)
        elif isinstance(data, list) and data and is_dataclass(data[0]):
            data = [asdict(item) for item in data]
        
        return json.dumps(data, indent=2, default=str)
    
    def _format_text(self, data: Any, title: Optional[str] = None) -> str:
        """Format data as plain text."""
        lines = []
        
        if title:
            lines.append(self._colorize(title, 'bold'))
            lines.append('=' * len(title))
            lines.append('')
        
        if isinstance(data, dict):
            for key, value in data.items():
                lines.append(f"{self._colorize(key, 'cyan')}: {value}")
        elif isinstance(data, list):
            for i, item in enumerate(data, 1):
                if isinstance(item, dict):
                    lines.append(f"{self._colorize(f'Item {i}:', 'yellow')}")
                    for key, value in item.items():
                        lines.append(f"  {key}: {value}")
                    lines.append('')
                else:
                    lines.append(f"{i}. {item}")
        else:
            lines.append(str(data))
        
        return '\n'.join(lines)
    
    def _format_table(self, data: Any, title: Optional[str] = None) -> str:
        """Format data as a simple table."""
        lines = []
        
        if title:
            lines.append(title)
            lines.append('=' * len(title))
            lines.append('')
        
        if isinstance(data, list) and data and isinstance(data[0], dict):
            # Table format for list of dicts
            headers = list(data[0].keys())
            
            # Calculate column widths
            widths = {}
            for header in headers:
                widths[header] = max(len(str(header)), 
                                   max(len(str(row.get(header, ''))) for row in data))
            
            # Header row
            header_row = ' | '.join(str(header).ljust(widths[header]) for header in headers)
            lines.append(header_row)
            lines.append('-' * len(header_row))
            
            # Data rows
            for row in data:
                data_row = ' | '.join(str(row.get(header, '')).ljust(widths[header]) 
                                    for header in headers)
                lines.append(data_row)
        else:
            # Fall back to text format
            return self._format_text(data, title)
        
        return '\n'.join(lines)
    
    def _format_markdown(self, data: Any, title: Optional[str] = None) -> str:
        """Format data as Markdown."""
        lines = []
        
        if title:
            lines.append(f"# {title}")
            lines.append('')
        
        if isinstance(data, dict):
            for key, value in data.items():
                lines.append(f"**{key}**: {value}")
        elif isinstance(data, list) and data and isinstance(data[0], dict):
            # Markdown table
            headers = list(data[0].keys())
            
            # Header row
            lines.append('| ' + ' | '.join(headers) + ' |')
            lines.append('| ' + ' | '.join(['---'] * len(headers)) + ' |')
            
            # Data rows
            for row in data:
                values = [str(row.get(header, '')) for header in headers]
                lines.append('| ' + ' | '.join(values) + ' |')
        elif isinstance(data, list):
            for item in data:
                lines.append(f"- {item}")
        else:
            lines.append(str(data))
        
        return '\n'.join(lines)
    
    def _colorize(self, text: str, color: str) -> str:
        """Add color to text if color output is enabled."""
        if not self.color:
            return text
        
        colors = {
            'red': '\033[31m',
            'green': '\033[32m',
            'yellow': '\033[33m',
            'blue': '\033[34m',
            'magenta': '\033[35m',
            'cyan': '\033[36m',
            'white': '\033[37m',
            'bold': '\033[1m',
            'reset': '\033[0m'
        }
        
        color_code = colors.get(color, '')
        reset_code = colors['reset']
        
        return f"{color_code}{text}{reset_code}"