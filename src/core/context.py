"""Context understanding and management system for CodeMaster."""

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from difflib import SequenceMatcher
import re

from .interfaces import (
    IContextManager, SessionContext, ProjectContext, ConversationEntry,
    ProjectInfo, IConfigurationManager
)


class ContextManager(IContextManager):
    """Implementation of context understanding and management."""
    
    def __init__(self, context_dir: str, config_manager: Optional[IConfigurationManager] = None):
        """Initialize the context manager.
        
        Args:
            context_dir: Directory path for storing context data
            config_manager: Optional configuration manager instance
        """
        self._config_manager = config_manager
        self._context_storage_path = Path(context_dir)
        self._context_storage_path.mkdir(parents=True, exist_ok=True)
        
        self._session_context: Optional[SessionContext] = None
        self._conversation_history: List[ConversationEntry] = []
        self._project_context: Optional[ProjectContext] = None
        
        # Reference patterns for contextual understanding
        self._reference_patterns = {
            'file_references': [
                r'\b(?:that|this|the)\s+file\b',
                r'\b(?:that|this|the)\s+(?:previous|last)\s+file\b',
                r'\bthe\s+(?:current|active)\s+file\b'
            ],
            'function_references': [
                r'\b(?:that|this|the)\s+function\b',
                r'\b(?:that|this|the)\s+(?:previous|last)\s+function\b',
                r'\bthe\s+(?:current|active)\s+function\b'
            ],
            'project_references': [
                r'\b(?:this|the)\s+project\b',
                r'\b(?:current|active)\s+project\b'
            ],
            'task_references': [
                r'\b(?:that|this|the)\s+task\b',
                r'\b(?:previous|last)\s+task\b',
                r'\b(?:current|active)\s+task\b'
            ]
        }
    
    def initialize_session(self, session_id: str) -> SessionContext:
        """Initialize a new session context."""
        self._logger.info(f"Initializing session: {session_id}")
        
        # Try to load existing session first
        existing_context = self.load_context(session_id)
        if existing_context:
            self._current_session = existing_context
            self._logger.info(f"Loaded existing session context for {session_id}")
            return existing_context
        
        # Create new session
        self._current_session = SessionContext(
            session_id=session_id,
            start_time=datetime.now().isoformat(),
            conversation_history=[],
            current_project=None,
            global_preferences=self._load_global_preferences(),
            active_references={}
        )
        
        self._logger.info(f"Created new session context for {session_id}")
        return self._current_session
    
    def update_project_context(self, project_path: str, project_info: Optional[ProjectInfo] = None) -> None:
        """Update the current project context."""
        if not self._current_session:
            raise RuntimeError("No active session")
        
        self._logger.info(f"Updating project context: {project_path}")
        
        # Create or update project context
        if not self._current_session.current_project or self._current_session.current_project.project_path != project_path:
            self._current_session.current_project = ProjectContext(
                project_path=project_path,
                project_info=project_info,
                recent_files=[],
                current_task=None,
                preferences={},
                metadata={'last_updated': datetime.now().isoformat()}
            )
        else:
            # Update existing project context
            if project_info:
                self._current_session.current_project.project_info = project_info
            self._current_session.current_project.metadata['last_updated'] = datetime.now().isoformat()
        
        # Update active references
        self._current_session.active_references['current_project'] = {
            'path': project_path,
            'name': project_info.name if project_info else Path(project_path).name,
            'type': project_info.project_type.value if project_info else 'unknown'
        }
    
    def add_conversation_entry(self, user_input: str, agent_response: str, context_used: Dict[str, Any]) -> None:
        """Add a new conversation entry to history."""
        if not self._current_session:
            raise RuntimeError("No active session")
        
        entry = ConversationEntry(
            timestamp=datetime.now().isoformat(),
            user_input=user_input,
            agent_response=agent_response,
            context_used=context_used,
            metadata={
                'input_length': len(user_input),
                'response_length': len(agent_response)
            }
        )
        
        self._current_session.conversation_history.append(entry)
        
        # Update active references based on conversation
        self._update_active_references(user_input, agent_response)
        
        # Update recent files if mentioned
        self._update_recent_files(user_input + " " + agent_response)
        
        self._logger.debug(f"Added conversation entry at {entry.timestamp}")
    
    def get_relevant_context(self, query: str, max_entries: int = 5) -> Dict[str, Any]:
        """Get relevant context for a given query."""
        if not self._current_session:
            return {}
        
        relevant_context = {
            'session_info': {
                'session_id': self._current_session.session_id,
                'start_time': self._current_session.start_time
            },
            'project_context': None,
            'recent_conversations': [],
            'active_references': self._current_session.active_references,
            'preferences': self._current_session.global_preferences
        }
        
        # Add current project context
        if self._current_session.current_project:
            relevant_context['project_context'] = {
                'path': self._current_session.current_project.project_path,
                'info': self._current_session.current_project.project_info,
                'recent_files': self._current_session.current_project.recent_files[-10:],
                'current_task': self._current_session.current_project.current_task,
                'preferences': self._current_session.current_project.preferences
            }
        
        # Find relevant conversation entries
        relevant_entries = self._find_relevant_conversations(query, max_entries)
        relevant_context['recent_conversations'] = [
            {
                'timestamp': entry.timestamp,
                'user_input': entry.user_input,
                'agent_response': entry.agent_response,
                'relevance_score': self._calculate_relevance(query, entry.user_input + " " + entry.agent_response)
            }
            for entry in relevant_entries
        ]
        
        return relevant_context
    
    def resolve_references(self, text: str) -> str:
        """Resolve contextual references in text."""
        if not self._current_session:
            return text
        
        resolved_text = text
        
        # Resolve file references
        for pattern in self._reference_patterns['file_references']:
            if re.search(pattern, resolved_text, re.IGNORECASE):
                recent_file = self._get_most_recent_file()
                if recent_file:
                    resolved_text = re.sub(
                        pattern, 
                        f"the file '{recent_file}'", 
                        resolved_text, 
                        flags=re.IGNORECASE
                    )
        
        # Resolve function references
        for pattern in self._reference_patterns['function_references']:
            if re.search(pattern, resolved_text, re.IGNORECASE):
                recent_function = self._get_most_recent_function()
                if recent_function:
                    resolved_text = re.sub(
                        pattern, 
                        f"the function '{recent_function}'", 
                        resolved_text, 
                        flags=re.IGNORECASE
                    )
        
        # Resolve project references
        for pattern in self._reference_patterns['project_references']:
            if re.search(pattern, resolved_text, re.IGNORECASE):
                if self._current_session.current_project:
                    project_name = self._current_session.active_references.get('current_project', {}).get('name', 'current project')
                    resolved_text = re.sub(
                        pattern, 
                        f"the project '{project_name}'", 
                        resolved_text, 
                        flags=re.IGNORECASE
                    )
        
        # Resolve task references
        for pattern in self._reference_patterns['task_references']:
            if re.search(pattern, resolved_text, re.IGNORECASE):
                current_task = self._get_current_task()
                if current_task:
                    resolved_text = re.sub(
                        pattern, 
                        f"the task '{current_task}'", 
                        resolved_text, 
                        flags=re.IGNORECASE
                    )
        
        return resolved_text
    
    def update_preferences(self, preferences: Dict[str, Any], scope: str = "session") -> None:
        """Update user preferences."""
        if not self._current_session:
            raise RuntimeError("No active session")
        
        if scope == "global":
            self._current_session.global_preferences.update(preferences)
            self._save_global_preferences(self._current_session.global_preferences)
        elif scope == "project" and self._current_session.current_project:
            self._current_session.current_project.preferences.update(preferences)
        else:
            # Session scope (default)
            self._current_session.global_preferences.update(preferences)
        
        self._logger.info(f"Updated {scope} preferences: {list(preferences.keys())}")
    
    def get_session_context(self) -> SessionContext:
        """Get the current session context."""
        if not self._current_session:
            raise RuntimeError("No active session")
        return self._current_session
    
    def persist_context(self) -> bool:
        """Persist context to storage."""
        if not self._current_session:
            return False
        
        try:
            session_file = self._context_storage_path / f"{self._current_session.session_id}.json"
            
            # Convert to serializable format
            context_data = {
                'session_id': self._current_session.session_id,
                'start_time': self._current_session.start_time,
                'conversation_history': [
                    {
                        'timestamp': entry.timestamp,
                        'user_input': entry.user_input,
                        'agent_response': entry.agent_response,
                        'context_used': entry.context_used,
                        'metadata': entry.metadata
                    }
                    for entry in self._current_session.conversation_history
                ],
                'current_project': None,
                'global_preferences': self._current_session.global_preferences,
                'active_references': self._current_session.active_references
            }
            
            if self._current_session.current_project:
                context_data['current_project'] = {
                    'project_path': self._current_session.current_project.project_path,
                    'project_info': self._current_session.current_project.project_info.__dict__ if self._current_session.current_project.project_info else None,
                    'recent_files': self._current_session.current_project.recent_files,
                    'current_task': self._current_session.current_project.current_task,
                    'preferences': self._current_session.current_project.preferences,
                    'metadata': self._current_session.current_project.metadata
                }
            
            with open(session_file, 'w', encoding='utf-8') as f:
                json.dump(context_data, f, indent=2, ensure_ascii=False)
            
            self._logger.info(f"Persisted context for session {self._current_session.session_id}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to persist context: {e}")
            return False
    
    def load_context(self, session_id: str) -> Optional[SessionContext]:
        """Load context from storage."""
        try:
            session_file = self._context_storage_path / f"{session_id}.json"
            
            if not session_file.exists():
                return None
            
            with open(session_file, 'r', encoding='utf-8') as f:
                context_data = json.load(f)
            
            # Reconstruct conversation history
            conversation_history = [
                ConversationEntry(
                    timestamp=entry['timestamp'],
                    user_input=entry['user_input'],
                    agent_response=entry['agent_response'],
                    context_used=entry['context_used'],
                    metadata=entry['metadata']
                )
                for entry in context_data['conversation_history']
            ]
            
            # Reconstruct project context
            current_project = None
            if context_data['current_project']:
                project_data = context_data['current_project']
                project_info = None
                if project_data['project_info']:
                    # Note: This would need proper reconstruction of ProjectInfo
                    # For now, we'll leave it as None and let it be updated later
                    pass
                
                current_project = ProjectContext(
                    project_path=project_data['project_path'],
                    project_info=project_info,
                    recent_files=project_data['recent_files'],
                    current_task=project_data['current_task'],
                    preferences=project_data['preferences'],
                    metadata=project_data['metadata']
                )
            
            session_context = SessionContext(
                session_id=context_data['session_id'],
                start_time=context_data['start_time'],
                conversation_history=conversation_history,
                current_project=current_project,
                global_preferences=context_data['global_preferences'],
                active_references=context_data['active_references']
            )
            
            self._logger.info(f"Loaded context for session {session_id}")
            return session_context
            
        except Exception as e:
            self._logger.error(f"Failed to load context for session {session_id}: {e}")
            return None
    
    def prune_context(self, max_entries: int = 100) -> None:
        """Prune old context entries to maintain performance."""
        if not self._current_session:
            return
        
        if len(self._current_session.conversation_history) > max_entries:
            # Keep the most recent entries
            self._current_session.conversation_history = self._current_session.conversation_history[-max_entries:]
            self._logger.info(f"Pruned conversation history to {max_entries} entries")
        
        # Prune recent files in project context
        if self._current_session.current_project and len(self._current_session.current_project.recent_files) > 20:
            self._current_session.current_project.recent_files = self._current_session.current_project.recent_files[-20:]
    
    def _find_relevant_conversations(self, query: str, max_entries: int) -> List[ConversationEntry]:
        """Find conversation entries relevant to the query."""
        if not self._current_session.conversation_history:
            return []
        
        # Calculate relevance scores for all entries
        scored_entries = []
        for entry in self._current_session.conversation_history:
            relevance = self._calculate_relevance(query, entry.user_input + " " + entry.agent_response)
            if relevance > 0.1:  # Minimum relevance threshold
                scored_entries.append((relevance, entry))
        
        # Sort by relevance and return top entries
        scored_entries.sort(key=lambda x: x[0], reverse=True)
        return [entry for _, entry in scored_entries[:max_entries]]
    
    def _calculate_relevance(self, query: str, text: str) -> float:
        """Calculate relevance score between query and text."""
        # Simple similarity based on common words
        query_words = set(query.lower().split())
        text_words = set(text.lower().split())
        
        if not query_words:
            return 0.0
        
        common_words = query_words.intersection(text_words)
        return len(common_words) / len(query_words)
    
    def _update_active_references(self, user_input: str, agent_response: str) -> None:
        """Update active references based on conversation."""
        combined_text = user_input + " " + agent_response
        
        # Extract file mentions
        file_patterns = [r'\b([\w-]+\.[a-zA-Z]{1,4})\b', r'\b([\w-]+/[\w-./]+)\b']
        for pattern in file_patterns:
            matches = re.findall(pattern, combined_text)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                self._current_session.active_references[f'file_{match}'] = {
                    'type': 'file',
                    'name': match,
                    'mentioned_at': datetime.now().isoformat()
                }
        
        # Extract function mentions
        function_patterns = [r'\bfunction\s+([\w_]+)', r'\bdef\s+([\w_]+)', r'\b([\w_]+)\s*\(']
        for pattern in function_patterns:
            matches = re.findall(pattern, combined_text)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if match and not match.isdigit():
                    self._current_session.active_references[f'function_{match}'] = {
                        'type': 'function',
                        'name': match,
                        'mentioned_at': datetime.now().isoformat()
                    }
    
    def _update_recent_files(self, text: str) -> None:
        """Update recent files based on text mentions."""
        if not self._current_session.current_project:
            return
        
        file_patterns = [r'\b([\w-]+\.[a-zA-Z]{1,4})\b', r'\b([\w-]+/[\w-./]+\.[a-zA-Z]{1,4})\b']
        for pattern in file_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if match not in self._current_session.current_project.recent_files:
                    self._current_session.current_project.recent_files.append(match)
    
    def _get_most_recent_file(self) -> Optional[str]:
        """Get the most recently mentioned file."""
        if not self._current_session.current_project or not self._current_session.current_project.recent_files:
            return None
        return self._current_session.current_project.recent_files[-1]
    
    def _get_most_recent_function(self) -> Optional[str]:
        """Get the most recently mentioned function."""
        function_refs = {
            k: v for k, v in self._current_session.active_references.items() 
            if v.get('type') == 'function'
        }
        if not function_refs:
            return None
        
        # Get the most recently mentioned function
        most_recent = max(function_refs.items(), key=lambda x: x[1]['mentioned_at'])
        return most_recent[1]['name']
    
    def _get_current_task(self) -> Optional[str]:
        """Get the current task."""
        if self._current_session.current_project:
            return self._current_session.current_project.current_task
        return None
    
    def _load_global_preferences(self) -> Dict[str, Any]:
        """Load global user preferences."""
        try:
            prefs_file = self._context_storage_path / "global_preferences.json"
            if prefs_file.exists():
                with open(prefs_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self._logger.warning(f"Failed to load global preferences: {e}")
        
        return {
            'code_style': 'pep8',
            'language_preference': 'python',
            'verbosity': 'medium',
            'auto_save': True
        }
    
    def _save_global_preferences(self, preferences: Dict[str, Any]) -> None:
        """Save global user preferences."""
        try:
            prefs_file = self._context_storage_path / "global_preferences.json"
            with open(prefs_file, 'w', encoding='utf-8') as f:
                json.dump(preferences, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self._logger.error(f"Failed to save global preferences: {e}")