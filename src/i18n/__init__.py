"""Internationalization (i18n) module for CodeMaster CLI.

Provides multi-language support for German and English.
"""

from .localization import (
    get_translator,
    set_language,
    set_language_persistent,
    get_current_language,
    get_available_languages,
    detect_system_language,
    _,  # Translation function
)

__all__ = [
    'get_translator',
    'set_language',
    'set_language_persistent', 
    'get_current_language',
    'get_available_languages',
    'detect_system_language',
    '_',
]