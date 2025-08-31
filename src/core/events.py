"""Event system for inter-component communication."""

from typing import Dict, List, Callable, Any
from dataclasses import dataclass
from datetime import datetime
import threading
import logging
from .interfaces import IEventBus


@dataclass
class Event:
    """Base event class."""
    event_type: str
    data: Any
    timestamp: datetime
    source: str = "unknown"


class EventBus(IEventBus):
    """Thread-safe event bus implementation."""
    
    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._lock = threading.RLock()
        self._logger = logging.getLogger(__name__)
    
    def subscribe(self, event_type: str, handler: Callable) -> None:
        """Subscribe to an event type."""
        with self._lock:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            
            if handler not in self._handlers[event_type]:
                self._handlers[event_type].append(handler)
                self._logger.debug(f"Subscribed handler {handler.__name__} to event {event_type}")
    
    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        """Unsubscribe from an event type."""
        with self._lock:
            if event_type in self._handlers and handler in self._handlers[event_type]:
                self._handlers[event_type].remove(handler)
                self._logger.debug(f"Unsubscribed handler {handler.__name__} from event {event_type}")
    
    def publish(self, event_type: str, data: Any, source: str = "unknown") -> None:
        """Publish an event."""
        event = Event(
            event_type=event_type,
            data=data,
            timestamp=datetime.now(),
            source=source
        )
        
        with self._lock:
            handlers = self._handlers.get(event_type, [])
        
        self._logger.debug(f"Publishing event {event_type} to {len(handlers)} handlers")
        
        for handler in handlers:
            try:
                handler(event)
            except Exception as e:
                self._logger.error(f"Error in event handler {handler.__name__}: {e}")
    
    def get_subscribers(self, event_type: str) -> List[Callable]:
        """Get all subscribers for an event type."""
        with self._lock:
            return self._handlers.get(event_type, []).copy()
    
    def clear_subscribers(self, event_type: str = None) -> None:
        """Clear subscribers for a specific event type or all events."""
        with self._lock:
            if event_type:
                self._handlers.pop(event_type, None)
            else:
                self._handlers.clear()


class EventTypes:
    """Common event types used throughout the system."""
    
    # Code generation events
    CODE_GENERATION_STARTED = "code_generation_started"
    CODE_GENERATION_COMPLETED = "code_generation_completed"
    CODE_GENERATION_FAILED = "code_generation_failed"
    
    # Project analysis events
    PROJECT_ANALYSIS_STARTED = "project_analysis_started"
    PROJECT_ANALYSIS_COMPLETED = "project_analysis_completed"
    PROJECT_ANALYSIS_FAILED = "project_analysis_failed"
    
    # File system events
    FILE_CREATED = "file_created"
    FILE_UPDATED = "file_updated"
    FILE_DELETED = "file_deleted"
    DIRECTORY_CREATED = "directory_created"
    
    # Tool integration events
    COMMAND_EXECUTED = "command_executed"
    DEPENDENCIES_INSTALLED = "dependencies_installed"
    BUILD_STARTED = "build_started"
    BUILD_COMPLETED = "build_completed"
    BUILD_FAILED = "build_failed"
    
    # Code execution events
    CODE_EXECUTION_STARTED = "code_execution_started"
    CODE_EXECUTION_COMPLETED = "code_execution_completed"
    CODE_EXECUTION_FAILED = "code_execution_failed"
    
    # System events
    SYSTEM_INITIALIZED = "system_initialized"
    SYSTEM_SHUTDOWN = "system_shutdown"
    CONFIGURATION_CHANGED = "configuration_changed"


class EventDecorator:
    """Decorator for automatic event publishing."""
    
    def __init__(self, event_bus: IEventBus):
        self.event_bus = event_bus
    
    def publishes(self, event_type: str, source: str = None):
        """Decorator that publishes an event when a method is called."""
        def decorator(func):
            def wrapper(*args, **kwargs):
                # Publish start event
                start_event_type = f"{event_type}_started"
                self.event_bus.publish(start_event_type, {
                    'method': func.__name__,
                    'args': args[1:],  # Skip self
                    'kwargs': kwargs
                }, source or func.__qualname__)
                
                try:
                    result = func(*args, **kwargs)
                    
                    # Publish success event
                    success_event_type = f"{event_type}_completed"
                    self.event_bus.publish(success_event_type, {
                        'method': func.__name__,
                        'result': result
                    }, source or func.__qualname__)
                    
                    return result
                    
                except Exception as e:
                    # Publish failure event
                    failure_event_type = f"{event_type}_failed"
                    self.event_bus.publish(failure_event_type, {
                        'method': func.__name__,
                        'error': str(e),
                        'exception_type': type(e).__name__
                    }, source or func.__qualname__)
                    
                    raise
            
            return wrapper
        return decorator