"""Configuration management for internationalization settings.

Handles persistent storage of language preferences.
"""

import os
import json
from pathlib import Path
from typing import Optional

# Default configuration directory
_CONFIG_DIR = Path.home() / '.codemaster'
_CONFIG_FILE = _CONFIG_DIR / 'i18n_config.json'

def get_config_dir() -> Path:
    """Get the configuration directory path.
    
    Returns:
        Path to configuration directory.
    """
    return _CONFIG_DIR

def ensure_config_dir() -> None:
    """Ensure the configuration directory exists."""
    _CONFIG_DIR.mkdir(parents=True, exist_ok=True)

def load_language_config() -> Optional[str]:
    """Load the saved language preference.
    
    Returns:
        Saved language code or None if not found.
    """
    try:
        if _CONFIG_FILE.exists():
            with open(_CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('language')
    except Exception:
        pass
    return None

def save_language_config(language: str) -> bool:
    """Save the language preference.
    
    Args:
        language: Language code to save
        
    Returns:
        True if saved successfully, False otherwise.
    """
    try:
        ensure_config_dir()
        
        # Load existing config or create new one
        config = {}
        if _CONFIG_FILE.exists():
            with open(_CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
        
        # Update language setting
        config['language'] = language
        
        # Save config
        with open(_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception:
        return False

def get_default_language() -> str:
    """Get the default language, checking saved config first.
    
    Returns:
        Language code (saved preference, system language, or 'en' as fallback).
    """
    # Check saved preference first
    saved_lang = load_language_config()
    if saved_lang:
        return saved_lang
    
    # Fall back to system detection
    from .localization import detect_system_language
    return detect_system_language()