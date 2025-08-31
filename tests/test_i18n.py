"""Tests for the internationalization (i18n) module."""

import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, mock_open

from src.i18n import (
    _,
    set_language,
    set_language_persistent,
    get_current_language,
    get_available_languages,
    detect_system_language
)
from src.i18n.localization import load_translations, initialize
from src.i18n.config import (
    load_language_config,
    save_language_config,
    get_default_language
)

class TestLocalization(unittest.TestCase):
    """Test localization functionality."""
    
    def setUp(self):
        """Set up test environment."""
        # Reset to English for each test
        set_language('en')
    
    def test_set_language_valid(self):
        """Test setting a valid language."""
        result = set_language('de')
        self.assertTrue(result)
        self.assertEqual(get_current_language(), 'de')
    
    def test_set_language_invalid(self):
        """Test setting an invalid language."""
        result = set_language('fr')  # French not supported
        self.assertFalse(result)
        # Should remain at previous language
        self.assertEqual(get_current_language(), 'en')
    
    def test_get_available_languages(self):
        """Test getting available languages."""
        languages = get_available_languages()
        self.assertIn('en', languages)
        self.assertIn('de', languages)
        self.assertEqual(len(languages), 2)
    
    def test_translation_english(self):
        """Test English translations."""
        set_language('en')
        result = _('cli_description')
        self.assertIn('CodeMaster CLI', result)
        self.assertIn('project management', result)
    
    def test_translation_german(self):
        """Test German translations."""
        set_language('de')
        result = _('cli_description')
        self.assertIn('CodeMaster CLI', result)
        self.assertIn('Projektmanagement', result)
    
    def test_translation_with_variables(self):
        """Test translations with variable substitution."""
        set_language('en')
        result = _('initialized_with_session', session_id='test-123')
        self.assertIn('test-123', result)
        
        set_language('de')
        result = _('initialized_with_session', session_id='test-123')
        self.assertIn('test-123', result)
    
    def test_translation_missing_key(self):
        """Test behavior with missing translation key."""
        result = _('nonexistent_key')
        self.assertEqual(result, 'nonexistent_key')
    
    def test_translation_formatting_error(self):
        """Test behavior when formatting fails."""
        # This should not raise an exception
        result = _('initialized_with_session')  # Missing required variable
        self.assertIsInstance(result, str)
    
    @patch('locale.getdefaultlocale')
    def test_detect_system_language_german(self, mock_locale):
        """Test system language detection for German."""
        mock_locale.return_value = ('de_DE', 'UTF-8')
        result = detect_system_language()
        self.assertEqual(result, 'de')
    
    @patch('locale.getdefaultlocale')
    def test_detect_system_language_english(self, mock_locale):
        """Test system language detection for English."""
        mock_locale.return_value = ('en_US', 'UTF-8')
        result = detect_system_language()
        self.assertEqual(result, 'en')
    
    @patch('locale.getdefaultlocale')
    @patch.dict('os.environ', {'LANG': 'de_DE.UTF-8'})
    def test_detect_system_language_env_fallback(self, mock_locale):
        """Test system language detection fallback to environment."""
        mock_locale.side_effect = Exception('Locale error')
        result = detect_system_language()
        self.assertEqual(result, 'de')
    
    @patch('locale.getdefaultlocale')
    @patch.dict('os.environ', {}, clear=True)
    def test_detect_system_language_default(self, mock_locale):
        """Test system language detection default to English."""
        mock_locale.return_value = ('fr_FR', 'UTF-8')  # Unsupported language
        result = detect_system_language()
        self.assertEqual(result, 'en')

class TestConfiguration(unittest.TestCase):
    """Test configuration management."""
    
    def setUp(self):
        """Set up test environment with temporary directory."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = Path(self.temp_dir) / 'i18n_config.json'
        
        # Patch the config file path
        self.config_patcher = patch('src.i18n.config._CONFIG_FILE', self.config_file)
        self.config_patcher.start()
        
        # Patch the config directory
        self.dir_patcher = patch('src.i18n.config._CONFIG_DIR', Path(self.temp_dir))
        self.dir_patcher.start()
    
    def tearDown(self):
        """Clean up test environment."""
        self.config_patcher.stop()
        self.dir_patcher.stop()
        shutil.rmtree(self.temp_dir)
    
    def test_save_and_load_language_config(self):
        """Test saving and loading language configuration."""
        # Save configuration
        result = save_language_config('de')
        self.assertTrue(result)
        
        # Load configuration
        loaded_lang = load_language_config()
        self.assertEqual(loaded_lang, 'de')
    
    def test_load_nonexistent_config(self):
        """Test loading configuration when file doesn't exist."""
        result = load_language_config()
        self.assertIsNone(result)
    
    def test_set_language_persistent(self):
        """Test persistent language setting."""
        result = set_language_persistent('de')
        self.assertTrue(result)
        
        # Verify language was set
        self.assertEqual(get_current_language(), 'de')
        
        # Verify configuration was saved
        loaded_lang = load_language_config()
        self.assertEqual(loaded_lang, 'de')
    
    def test_set_language_persistent_invalid(self):
        """Test persistent language setting with invalid language."""
        result = set_language_persistent('fr')
        self.assertFalse(result)
        
        # Configuration should not be saved
        loaded_lang = load_language_config()
        self.assertIsNone(loaded_lang)
    
    @patch('src.i18n.config.load_language_config')
    @patch('src.i18n.localization.detect_system_language')
    def test_get_default_language_saved_preference(self, mock_detect, mock_load):
        """Test getting default language with saved preference."""
        mock_load.return_value = 'de'
        mock_detect.return_value = 'en'
        
        result = get_default_language()
        self.assertEqual(result, 'de')
        # System detection should not be called
        mock_detect.assert_not_called()
    
    @patch('src.i18n.config.load_language_config')
    @patch('src.i18n.localization.detect_system_language')
    def test_get_default_language_system_fallback(self, mock_detect, mock_load):
        """Test getting default language with system fallback."""
        mock_load.return_value = None
        mock_detect.return_value = 'de'
        
        result = get_default_language()
        self.assertEqual(result, 'de')
        mock_detect.assert_called_once()

class TestTranslationFiles(unittest.TestCase):
    """Test translation file loading."""
    
    def test_load_english_translations(self):
        """Test loading English translations."""
        translations = load_translations('en')
        self.assertIsInstance(translations, dict)
        self.assertIn('cli_description', translations)
        self.assertIn('CodeMaster CLI', translations['cli_description'])
    
    def test_load_german_translations(self):
        """Test loading German translations."""
        translations = load_translations('de')
        self.assertIsInstance(translations, dict)
        self.assertIn('cli_description', translations)
        self.assertIn('CodeMaster CLI', translations['cli_description'])
        self.assertIn('Projektmanagement', translations['cli_description'])
    
    def test_load_nonexistent_translations(self):
        """Test loading translations for nonexistent language."""
        translations = load_translations('fr')
        self.assertEqual(translations, {})

if __name__ == '__main__':
    unittest.main()