"""User preference learning system for CodeMaster."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Set, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import re
from collections import defaultdict, Counter

from .interfaces import (
    IConfigurationManager, Language, ProjectType, 
    CodeGenerationRequest, CodeGenerationResult
)


class PreferenceCategory(Enum):
    """Categories of user preferences."""
    CODING_STYLE = "coding_style"
    PROJECT_STRUCTURE = "project_structure"
    NAMING_CONVENTIONS = "naming_conventions"
    TESTING_PATTERNS = "testing_patterns"
    DOCUMENTATION_STYLE = "documentation_style"
    LANGUAGE_FEATURES = "language_features"
    FRAMEWORK_CHOICES = "framework_choices"
    ARCHITECTURE_PATTERNS = "architecture_patterns"


class PreferenceSource(Enum):
    """Sources of preference data."""
    EXPLICIT_SETTING = "explicit_setting"
    CODE_GENERATION = "code_generation"
    USER_FEEDBACK = "user_feedback"
    PROJECT_ANALYSIS = "project_analysis"
    CONVERSATION_HISTORY = "conversation_history"


@dataclass
class PreferenceItem:
    """Individual preference item."""
    category: PreferenceCategory
    key: str
    value: Any
    confidence: float  # 0.0 to 1.0
    source: PreferenceSource
    timestamp: str
    context: Dict[str, Any]
    usage_count: int = 1
    last_used: Optional[str] = None


@dataclass
class PreferencePattern:
    """Detected preference pattern."""
    pattern_type: str
    pattern_value: str
    frequency: int
    contexts: List[Dict[str, Any]]
    confidence: float
    first_seen: str
    last_seen: str


class PreferenceLearningSystem:
    """System for learning and applying user coding preferences."""
    
    def __init__(self, storage_dir: str, config_manager: Optional[IConfigurationManager] = None):
        """Initialize the preference learning system.
        
        Args:
            storage_dir: Directory for storing preference data
            config_manager: Optional configuration manager
        """
        self._logger = logging.getLogger(__name__)
        self._config_manager = config_manager
        self._storage_path = Path(storage_dir)
        self._storage_path.mkdir(parents=True, exist_ok=True)
        
        # Preference storage
        self._preferences: Dict[str, PreferenceItem] = {}
        self._patterns: Dict[str, PreferencePattern] = {}
        self._preference_conflicts: List[Dict[str, Any]] = []
        
        # Learning configuration
        self._min_confidence_threshold = 0.3
        self._pattern_frequency_threshold = 3
        self._max_preferences_per_category = 50
        
        # Load existing preferences
        self._load_preferences()
        
        # Initialize pattern extractors
        self._setup_pattern_extractors()
    
    def _setup_pattern_extractors(self) -> None:
        """Setup pattern extraction rules."""
        self._style_patterns = {
            'indentation': {
                'spaces_2': re.compile(r'^  [^ ]', re.MULTILINE),
                'spaces_4': re.compile(r'^    [^ ]', re.MULTILINE),
                'tabs': re.compile(r'^\t[^\t]', re.MULTILINE)
            },
            'quotes': {
                'single': re.compile(r"'[^']*'"),
                'double': re.compile(r'"[^"]*"')
            },
            'naming': {
                'snake_case': re.compile(r'\b[a-z]+(_[a-z]+)+\b'),
                'camel_case': re.compile(r'\b[a-z]+([A-Z][a-z]*)+\b'),
                'pascal_case': re.compile(r'\b[A-Z][a-z]*([A-Z][a-z]*)*\b')
            },
            'line_length': {
                'max_80': lambda code: max(len(line) for line in code.split('\n')) <= 80,
                'max_100': lambda code: max(len(line) for line in code.split('\n')) <= 100,
                'max_120': lambda code: max(len(line) for line in code.split('\n')) <= 120
            }
        }
    
    def extract_preferences_from_code(self, code: str, language: Language, 
                                    context: Optional[Dict[str, Any]] = None) -> List[PreferenceItem]:
        """Extract preferences from generated or existing code.
        
        Args:
            code: Source code to analyze
            language: Programming language
            context: Additional context information
            
        Returns:
            List of extracted preference items
        """
        preferences = []
        timestamp = datetime.now().isoformat()
        context = context or {}
        
        # Extract coding style preferences
        style_prefs = self._extract_style_preferences(code, language, timestamp, context)
        preferences.extend(style_prefs)
        
        # Extract structural preferences
        structure_prefs = self._extract_structure_preferences(code, language, timestamp, context)
        preferences.extend(structure_prefs)
        
        # Extract naming convention preferences
        naming_prefs = self._extract_naming_preferences(code, language, timestamp, context)
        preferences.extend(naming_prefs)
        
        # Extract documentation preferences
        doc_prefs = self._extract_documentation_preferences(code, language, timestamp, context)
        preferences.extend(doc_prefs)
        
        return preferences
    
    def _extract_style_preferences(self, code: str, language: Language, 
                                 timestamp: str, context: Dict[str, Any]) -> List[PreferenceItem]:
        """Extract coding style preferences from code."""
        preferences = []
        
        # Indentation preference
        indent_scores = {}
        for style, pattern in self._style_patterns['indentation'].items():
            if isinstance(pattern, re.Pattern):
                matches = len(pattern.findall(code))
                indent_scores[style] = matches
        
        if indent_scores:
            preferred_indent = max(indent_scores, key=indent_scores.get)
            confidence = indent_scores[preferred_indent] / sum(indent_scores.values()) if sum(indent_scores.values()) > 0 else 0.5
            
            preferences.append(PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="indentation",
                value=preferred_indent,
                confidence=confidence,
                source=PreferenceSource.CODE_GENERATION,
                timestamp=timestamp,
                context={**context, "language": language.value, "indent_scores": indent_scores}
            ))
        
        # Quote preference
        quote_scores = {}
        for style, pattern in self._style_patterns['quotes'].items():
            matches = len(pattern.findall(code))
            quote_scores[style] = matches
        
        if quote_scores and sum(quote_scores.values()) > 0:
            preferred_quotes = max(quote_scores, key=quote_scores.get)
            confidence = quote_scores[preferred_quotes] / sum(quote_scores.values())
            
            preferences.append(PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="quotes",
                value=preferred_quotes,
                confidence=confidence,
                source=PreferenceSource.CODE_GENERATION,
                timestamp=timestamp,
                context={**context, "language": language.value, "quote_scores": quote_scores}
            ))
        
        return preferences
    
    def _extract_structure_preferences(self, code: str, language: Language,
                                     timestamp: str, context: Dict[str, Any]) -> List[PreferenceItem]:
        """Extract project structure preferences from code."""
        preferences = []
        
        # Class organization preference
        if language in [Language.PYTHON, Language.JAVA, Language.CSHARP]:
            class_pattern = re.compile(r'class\s+\w+', re.IGNORECASE)
            method_pattern = re.compile(r'def\s+\w+|public\s+\w+\s+\w+\(|private\s+\w+\s+\w+\(', re.IGNORECASE)
            
            classes = len(class_pattern.findall(code))
            methods = len(method_pattern.findall(code))
            
            if classes > 0:
                methods_per_class = methods / classes
                if methods_per_class <= 5:
                    structure_style = "small_classes"
                elif methods_per_class <= 15:
                    structure_style = "medium_classes"
                else:
                    structure_style = "large_classes"
                
                preferences.append(PreferenceItem(
                    category=PreferenceCategory.PROJECT_STRUCTURE,
                    key="class_size_preference",
                    value=structure_style,
                    confidence=0.7,
                    source=PreferenceSource.CODE_GENERATION,
                    timestamp=timestamp,
                    context={**context, "language": language.value, "methods_per_class": methods_per_class}
                ))
        
        return preferences
    
    def _extract_naming_preferences(self, code: str, language: Language,
                                  timestamp: str, context: Dict[str, Any]) -> List[PreferenceItem]:
        """Extract naming convention preferences from code."""
        preferences = []
        
        naming_scores = {}
        for style, pattern in self._style_patterns['naming'].items():
            matches = len(pattern.findall(code))
            naming_scores[style] = matches
        
        if naming_scores and sum(naming_scores.values()) > 0:
            preferred_naming = max(naming_scores, key=naming_scores.get)
            confidence = naming_scores[preferred_naming] / sum(naming_scores.values())
            
            preferences.append(PreferenceItem(
                category=PreferenceCategory.NAMING_CONVENTIONS,
                key="variable_naming",
                value=preferred_naming,
                confidence=confidence,
                source=PreferenceSource.CODE_GENERATION,
                timestamp=timestamp,
                context={**context, "language": language.value, "naming_scores": naming_scores}
            ))
        
        return preferences
    
    def _extract_documentation_preferences(self, code: str, language: Language,
                                         timestamp: str, context: Dict[str, Any]) -> List[PreferenceItem]:
        """Extract documentation style preferences from code."""
        preferences = []
        
        # Docstring style detection
        if language == Language.PYTHON:
            triple_double = len(re.findall(r'"""[^"]*"""', code, re.DOTALL))
            triple_single = len(re.findall(r"'''[^']*'''", code, re.DOTALL))
            
            if triple_double > 0 or triple_single > 0:
                preferred_docstring = "triple_double" if triple_double >= triple_single else "triple_single"
                confidence = max(triple_double, triple_single) / (triple_double + triple_single)
                
                preferences.append(PreferenceItem(
                    category=PreferenceCategory.DOCUMENTATION_STYLE,
                    key="docstring_quotes",
                    value=preferred_docstring,
                    confidence=confidence,
                    source=PreferenceSource.CODE_GENERATION,
                    timestamp=timestamp,
                    context={**context, "language": language.value}
                ))
        
        return preferences
    
    def learn_from_feedback(self, feedback: str, context: Dict[str, Any]) -> None:
        """Learn preferences from user feedback.
        
        Args:
            feedback: User feedback text
            context: Context of the feedback
        """
        timestamp = datetime.now().isoformat()
        
        # Parse feedback for preference indicators
        feedback_lower = feedback.lower()
        
        # Style preferences from feedback
        if "prefer" in feedback_lower or "like" in feedback_lower:
            if "snake_case" in feedback_lower or "snake case" in feedback_lower:
                self._add_preference(PreferenceItem(
                    category=PreferenceCategory.NAMING_CONVENTIONS,
                    key="variable_naming",
                    value="snake_case",
                    confidence=0.9,
                    source=PreferenceSource.USER_FEEDBACK,
                    timestamp=timestamp,
                    context=context
                ))
            
            if "camel_case" in feedback_lower or "camel case" in feedback_lower:
                self._add_preference(PreferenceItem(
                    category=PreferenceCategory.NAMING_CONVENTIONS,
                    key="variable_naming",
                    value="camel_case",
                    confidence=0.9,
                    source=PreferenceSource.USER_FEEDBACK,
                    timestamp=timestamp,
                    context=context
                ))
            
            if "single quotes" in feedback_lower or "single quote" in feedback_lower:
                self._add_preference(PreferenceItem(
                    category=PreferenceCategory.CODING_STYLE,
                    key="quotes",
                    value="single",
                    confidence=0.9,
                    source=PreferenceSource.USER_FEEDBACK,
                    timestamp=timestamp,
                    context=context
                ))
            
            if "double quotes" in feedback_lower or "double quote" in feedback_lower:
                self._add_preference(PreferenceItem(
                    category=PreferenceCategory.CODING_STYLE,
                    key="quotes",
                    value="double",
                    confidence=0.9,
                    source=PreferenceSource.USER_FEEDBACK,
                    timestamp=timestamp,
                    context=context
                ))
            
            if "const" in feedback_lower and ("prefer" in feedback_lower or "instead" in feedback_lower):
                self._add_preference(PreferenceItem(
                    category=PreferenceCategory.LANGUAGE_FEATURES,
                    key="variable_declaration",
                    value="const_preferred",
                    confidence=0.9,
                    source=PreferenceSource.USER_FEEDBACK,
                    timestamp=timestamp,
                    context=context
                ))
    
    def _add_preference(self, preference: PreferenceItem) -> None:
        """Add or update a preference item."""
        key = f"{preference.category.value}:{preference.key}"
        
        if key in self._preferences:
            # Update existing preference
            existing = self._preferences[key]
            
            # Weighted average of confidence based on usage count
            total_weight = existing.usage_count + 1
            new_confidence = (existing.confidence * existing.usage_count + preference.confidence) / total_weight
            
            existing.confidence = new_confidence
            existing.usage_count += 1
            existing.last_used = preference.timestamp
            
            # Update value if new confidence is higher
            if preference.confidence > existing.confidence:
                existing.value = preference.value
                existing.source = preference.source
                existing.context = preference.context
        else:
            # Add new preference
            self._preferences[key] = preference
        
        self._logger.debug(f"Added/updated preference: {key} = {preference.value} (confidence: {preference.confidence:.2f})")
    
    def get_preferences(self, category: Optional[PreferenceCategory] = None,
                       min_confidence: Optional[float] = None) -> Dict[str, PreferenceItem]:
        """Get user preferences, optionally filtered by category and confidence.
        
        Args:
            category: Optional category filter
            min_confidence: Minimum confidence threshold
            
        Returns:
            Dictionary of preference items
        """
        min_conf = min_confidence or self._min_confidence_threshold
        
        filtered_prefs = {}
        for key, pref in self._preferences.items():
            if pref.confidence >= min_conf:
                if category is None or pref.category == category:
                    filtered_prefs[key] = pref
        
        return filtered_prefs
    
    def apply_preferences_to_request(self, request: CodeGenerationRequest) -> CodeGenerationRequest:
        """Apply learned preferences to a code generation request.
        
        Args:
            request: Original code generation request
            
        Returns:
            Modified request with preferences applied
        """
        # Get relevant preferences
        style_prefs = self.get_preferences(PreferenceCategory.CODING_STYLE)
        naming_prefs = self.get_preferences(PreferenceCategory.NAMING_CONVENTIONS)
        structure_prefs = self.get_preferences(PreferenceCategory.PROJECT_STRUCTURE)
        
        # Build preference context
        preference_context = {}
        
        for pref in style_prefs.values():
            preference_context[f"style_{pref.key}"] = pref.value
        
        for pref in naming_prefs.values():
            preference_context[f"naming_{pref.key}"] = pref.value
        
        for pref in structure_prefs.values():
            preference_context[f"structure_{pref.key}"] = pref.value
        
        # Merge with existing context
        if request.context:
            request.context.update(preference_context)
        else:
            request.context = preference_context
        
        # Add a 'preferences' key containing all preferences for test compatibility
        if preference_context:
            request.context['preferences'] = preference_context
        
        # Add preference instructions to prompt
        if preference_context:
            pref_instructions = self._build_preference_instructions(preference_context)
            request.prompt = f"{request.prompt}\n\nPlease follow these coding preferences:\n{pref_instructions}"
        
        # Update usage counts for applied preferences
        from datetime import datetime
        current_time = datetime.now().isoformat()
        
        for pref in style_prefs.values():
            pref.usage_count += 1
            pref.last_used = current_time
        
        for pref in naming_prefs.values():
            pref.usage_count += 1
            pref.last_used = current_time
        
        for pref in structure_prefs.values():
            pref.usage_count += 1
            pref.last_used = current_time
        
        # Save updated preferences
        self._save_preferences()
        
        return request
    
    def apply_preferences(self, request: CodeGenerationRequest) -> CodeGenerationRequest:
        """Apply learned preferences to a code generation request.
        
        Args:
            request: Original code generation request
            
        Returns:
            Modified request with preferences applied
        """
        return self.apply_preferences_to_request(request)
    
    def _build_preference_instructions(self, preferences: Dict[str, Any]) -> str:
        """Build human-readable preference instructions."""
        instructions = []
        
        for key, value in preferences.items():
            if key.startswith("style_"):
                style_key = key[6:]  # Remove "style_" prefix
                if style_key == "indentation":
                    if value == "spaces_2":
                        instructions.append("- Use 2 spaces for indentation")
                    elif value == "spaces_4":
                        instructions.append("- Use 4 spaces for indentation")
                    elif value == "tabs":
                        instructions.append("- Use tabs for indentation")
                elif style_key == "quotes":
                    if value == "single":
                        instructions.append("- Use single quotes for strings")
                    elif value == "double":
                        instructions.append("- Use double quotes for strings")
            
            elif key.startswith("naming_"):
                naming_key = key[7:]  # Remove "naming_" prefix
                if naming_key == "variable_naming":
                    if value == "snake_case":
                        instructions.append("- Use snake_case for variable and function names")
                    elif value == "camel_case":
                        instructions.append("- Use camelCase for variable and function names")
                    elif value == "pascal_case":
                        instructions.append("- Use PascalCase for class names")
            
            elif key.startswith("structure_"):
                structure_key = key[10:]  # Remove "structure_" prefix
                if structure_key == "class_size_preference":
                    if value == "small_classes":
                        instructions.append("- Prefer small classes with few methods")
                    elif value == "medium_classes":
                        instructions.append("- Use moderately-sized classes")
                    elif value == "large_classes":
                        instructions.append("- Organize code into comprehensive classes")
        
        return "\n".join(instructions)
    
    def export_preferences(self, file_path: str) -> bool:
        """Export preferences to a file.
        
        Args:
            file_path: Path to export file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure directory exists
            import os
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Convert preferences to serializable format
            serializable_prefs = {}
            for k, v in self._preferences.items():
                pref_dict = asdict(v)
                pref_dict['category'] = v.category.value
                pref_dict['source'] = v.source.value
                # Convert datetime objects to strings if they exist
                if hasattr(v, 'timestamp') and hasattr(v.timestamp, 'isoformat'):
                    pref_dict['timestamp'] = v.timestamp.isoformat()
                if hasattr(v, 'last_used') and hasattr(v.last_used, 'isoformat'):
                    pref_dict['last_used'] = v.last_used.isoformat()
                serializable_prefs[k] = pref_dict
            
            export_data = {
                "preferences": serializable_prefs,
                "patterns": {k: asdict(v) for k, v in self._patterns.items()},
                "export_timestamp": datetime.now().isoformat(),
                "version": "1.0"
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self._logger.info(f"Preferences exported to {file_path}")
            return True
        
        except Exception as e:
            self._logger.error(f"Failed to export preferences: {e}")
            return False
    
    def import_preferences(self, file_path: str, merge: bool = True) -> bool:
        """Import preferences from a file.
        
        Args:
            file_path: Path to import file
            merge: Whether to merge with existing preferences
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            if not merge:
                self._preferences.clear()
                self._patterns.clear()
            
            # Import preferences
            for key, pref_data in import_data.get("preferences", {}).items():
                # Convert back to PreferenceItem
                pref_data['category'] = PreferenceCategory(pref_data['category'])
                pref_data['source'] = PreferenceSource(pref_data['source'])
                preference = PreferenceItem(**pref_data)
                self._preferences[key] = preference
            
            # Import patterns
            for key, pattern_data in import_data.get("patterns", {}).items():
                pattern = PreferencePattern(**pattern_data)
                self._patterns[key] = pattern
            
            self._logger.info(f"Preferences imported from {file_path}")
            return True
        
        except Exception as e:
            self._logger.error(f"Failed to import preferences: {e}")
            return False
    
    def _load_preferences(self) -> None:
        """Load preferences from storage."""
        prefs_file = self._storage_path / "preferences.json"
        if prefs_file.exists():
            self.import_preferences(str(prefs_file))
    
    def _save_preferences(self) -> None:
        """Save preferences to storage."""
        prefs_file = self._storage_path / "preferences.json"
        self.export_preferences(str(prefs_file))
    
    def get_preference_summary(self) -> Dict[str, Any]:
        """Get a summary of current preferences.
        
        Returns:
            Dictionary containing preference statistics and summaries
        """
        summary = {
            "total_preferences": len(self._preferences),
            "by_category": defaultdict(int),
            "by_source": defaultdict(int),
            "high_confidence": 0,
            "recent_preferences": []
        }
        
        # Sort preferences by timestamp (most recent first)
        sorted_prefs = sorted(self._preferences.values(), 
                            key=lambda p: p.timestamp, reverse=True)
        
        for pref in sorted_prefs:
            summary["by_category"][pref.category.value] += 1
            summary["by_source"][pref.source.value] += 1
            
            if pref.confidence >= 0.8:
                summary["high_confidence"] += 1
            
            # Add to recent preferences (top 10)
            if len(summary["recent_preferences"]) < 10:
                summary["recent_preferences"].append({
                    "category": pref.category.value,
                    "key": pref.key,
                    "value": pref.value,
                    "confidence": pref.confidence,
                    "timestamp": pref.timestamp
                })
        
        return dict(summary)
    
    def cleanup_old_preferences(self, days_old: int = 90) -> int:
        """Remove old, low-confidence preferences.
        
        Args:
            days_old: Remove preferences older than this many days
            
        Returns:
            Number of preferences removed
        """
        from datetime import datetime, timedelta
        
        cutoff_date = datetime.now() - timedelta(days=days_old)
        removed_count = 0
        
        keys_to_remove = []
        for key, pref in self._preferences.items():
            pref_date = datetime.fromisoformat(pref.timestamp)
            if pref_date < cutoff_date and pref.confidence < 0.5 and pref.usage_count < 3:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self._preferences[key]
            removed_count += 1
        
        if removed_count > 0:
            self._logger.info(f"Cleaned up {removed_count} old preferences")
            self._save_preferences()
        
        return removed_count
    
    def track_preference_usage(self, preference_key: str) -> None:
        """Track usage of a preference.
        
        Args:
            preference_key: Key of the preference to track
        """
        if preference_key in self._preferences:
            self._preferences[preference_key].usage_count += 1
            self._preferences[preference_key].last_used = datetime.now().isoformat()
            self._logger.debug(f"Tracked usage for preference: {preference_key}")
    
    def update_preference_confidence(self, preference_key: str, new_confidence: float) -> None:
        """Update the confidence of a preference.
        
        Args:
            preference_key: Key of the preference to update
            new_confidence: New confidence value (0.0 to 1.0)
        """
        if preference_key in self._preferences and 0.0 <= new_confidence <= 1.0:
            self._preferences[preference_key].confidence = new_confidence
            self._logger.debug(f"Updated confidence for {preference_key}: {new_confidence}")
    
    def learn_from_generated_code(self, code: str, language: str, context: str = "") -> None:
        """Learn preferences from generated code.
        
        Args:
            code: Generated code to analyze
            language: Programming language
            context: Context information
        """
        # This is a simplified version - extract basic preferences
        timestamp = datetime.now().isoformat()
        
        # Analyze indentation
        lines = code.split('\n')
        indent_spaces = 0
        for line in lines:
            if line.strip() and line.startswith(' '):
                indent_spaces = len(line) - len(line.lstrip())
                break
        
        if indent_spaces == 2:
            self._add_preference(PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="indentation",
                value="spaces_2",
                confidence=0.7,
                source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp=timestamp,
                context=context
            ))
        elif indent_spaces == 4:
            self._add_preference(PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="indentation",
                value="spaces_4",
                confidence=0.7,
                source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp=timestamp,
                context=context
            ))
        
        # Analyze quotes
        if "'" in code and '"' not in code:
            self._add_preference(PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="quotes",
                value="single",
                confidence=0.6,
                source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp=timestamp,
                context=context
            ))
        elif '"' in code and "'" not in code:
            self._add_preference(PreferenceItem(
                category=PreferenceCategory.CODING_STYLE,
                key="quotes",
                value="double",
                confidence=0.6,
                source=PreferenceSource.PROJECT_ANALYSIS,
                timestamp=timestamp,
                context=context
            ))

    def __del__(self):
        """Save preferences when the object is destroyed."""
        try:
            self._save_preferences()
        except Exception:
            pass  # Ignore errors during cleanup