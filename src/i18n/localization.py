"""Core localization functionality for CodeMaster CLI.

Handles language detection, translation loading, and provides translation functions.
"""

import os
import locale
import json
from typing import Dict, Optional, List
from pathlib import Path

# Global state
_current_language: str = 'en'
_translations: Dict[str, Dict[str, str]] = {}
_available_languages: List[str] = ['en', 'de']

# Get the directory where this module is located
_MODULE_DIR = Path(__file__).parent
_TRANSLATIONS_DIR = _MODULE_DIR / 'translations'

def detect_system_language() -> str:
    """Detect the system's default language.
    
    Returns:
        Language code ('en' or 'de'), defaults to 'en' if unsupported.
    """
    try:
        # Try to get system locale
        system_locale = locale.getdefaultlocale()[0]
        if system_locale:
            # Extract language code (first 2 characters)
            lang_code = system_locale[:2].lower()
            if lang_code in _available_languages:
                return lang_code
    except Exception:
        pass
    
    # Fallback to environment variables
    for env_var in ['LANG', 'LANGUAGE', 'LC_ALL', 'LC_MESSAGES']:
        lang_env = os.environ.get(env_var, '')
        if lang_env:
            lang_code = lang_env[:2].lower()
            if lang_code in _available_languages:
                return lang_code
    
    # Default to English
    return 'en'

def load_translations(language: str) -> Dict[str, str]:
    """Load translations for the specified language.
    
    Args:
        language: Language code ('en' or 'de')
        
    Returns:
        Dictionary of translations, empty if file not found.
    """
    translation_file = _TRANSLATIONS_DIR / f'{language}.json'
    
    try:
        if translation_file.exists():
            with open(translation_file, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Warning: Could not load translations for {language}: {e}")
    
    return {}

def set_language(language: str) -> bool:
    """Set the current language and load its translations.
    
    Args:
        language: Language code ('en' or 'de')
        
    Returns:
        True if language was set successfully, False otherwise.
    """
    global _current_language, _translations
    
    if language not in _available_languages:
        return False
    
    _current_language = language
    _translations[language] = load_translations(language)
    return True

def get_current_language() -> str:
    """Get the currently active language code.
    
    Returns:
        Current language code.
    """
    return _current_language

def get_available_languages() -> List[str]:
    """Get list of available language codes.
    
    Returns:
        List of supported language codes.
    """
    return _available_languages.copy()

def _(key: str, **kwargs) -> str:
    """Translate a key to the current language.
    
    Args:
        key: Translation key
        **kwargs: Variables for string formatting
        
    Returns:
        Translated string, or the key itself if translation not found.
    """
    global _current_language, _translations
    
    # Ensure translations are loaded for current language
    if _current_language not in _translations:
        _translations[_current_language] = load_translations(_current_language)
    
    # Get translation
    translation = _translations[_current_language].get(key, key)
    
    # Apply formatting if variables provided
    if kwargs:
        try:
            translation = translation.format(**kwargs)
        except (KeyError, ValueError):
            # If formatting fails, return unformatted translation
            pass
    
    return translation

def get_translator():
    """Get the translation function.
    
    Returns:
        The translation function (_).
    """
    return _

# Initialize with system language
def initialize():
    """Initialize the localization system with saved or system language."""
    from .config import get_default_language
    default_lang = get_default_language()
    set_language(default_lang)

def set_language_persistent(language: str) -> bool:
    """Set language and save the preference persistently.
    
    Args:
        language: Language code to set and save
        
    Returns:
        True if language was set and saved successfully, False otherwise.
    """
    if set_language(language):
        from .config import save_language_config
        return save_language_config(language)
    return False

# Auto-initialize when module is imported
initialize()