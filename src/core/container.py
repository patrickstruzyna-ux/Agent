"""Dependency injection container for CodeMaster."""

from typing import Dict, Type, TypeVar, Callable, Any, Optional
from abc import ABC, abstractmethod
import inspect

T = TypeVar('T')


class IServiceContainer(ABC):
    """Interface for dependency injection container."""
    
    @abstractmethod
    def register(self, interface: Type[T], implementation: Type[T], singleton: bool = False) -> None:
        """Register an implementation for an interface."""
        pass
    
    @abstractmethod
    def register_instance(self, interface: Type[T], instance: T) -> None:
        """Register a specific instance for an interface."""
        pass
    
    @abstractmethod
    def register_factory(self, interface: Type[T], factory: Callable[[], T]) -> None:
        """Register a factory function for an interface."""
        pass
    
    @abstractmethod
    def resolve(self, interface: Type[T]) -> T:
        """Resolve an instance of the given interface."""
        pass
    
    @abstractmethod
    def is_registered(self, interface: Type[T]) -> bool:
        """Check if an interface is registered."""
        pass


class ServiceContainer(IServiceContainer):
    """Simple dependency injection container implementation."""
    
    def __init__(self):
        self._services: Dict[Type, Any] = {}
        self._singletons: Dict[Type, Any] = {}
        self._instances: Dict[Type, Any] = {}
        self._factories: Dict[Type, Callable] = {}
    
    def register(self, interface: Type[T], implementation: Type[T], singleton: bool = False) -> None:
        """Register an implementation for an interface."""
        self._services[interface] = {
            'implementation': implementation,
            'singleton': singleton
        }
    
    def register_instance(self, interface: Type[T], instance: T) -> None:
        """Register a specific instance for an interface."""
        self._instances[interface] = instance
    
    def register_factory(self, interface: Type[T], factory: Callable[[], T]) -> None:
        """Register a factory function for an interface."""
        self._factories[interface] = factory
    
    def resolve(self, interface: Type[T]) -> T:
        """Resolve an instance of the given interface."""
        # Check for registered instance first
        if interface in self._instances:
            return self._instances[interface]
        
        # Check for factory
        if interface in self._factories:
            return self._factories[interface]()
        
        # Check for registered service
        if interface in self._services:
            service_info = self._services[interface]
            implementation = service_info['implementation']
            is_singleton = service_info['singleton']
            
            # Return singleton instance if already created
            if is_singleton and interface in self._singletons:
                return self._singletons[interface]
            
            # Create new instance
            instance = self._create_instance(implementation)
            
            # Store singleton
            if is_singleton:
                self._singletons[interface] = instance
            
            return instance
        
        raise ValueError(f"No registration found for {interface}")
    
    def is_registered(self, interface: Type[T]) -> bool:
        """Check if an interface is registered."""
        return (interface in self._services or 
                interface in self._instances or 
                interface in self._factories)
    
    def _create_instance(self, implementation: Type[T]) -> T:
        """Create an instance with dependency injection."""
        # Get constructor signature
        sig = inspect.signature(implementation.__init__)
        
        # Resolve dependencies
        kwargs = {}
        for param_name, param in sig.parameters.items():
            if param_name == 'self':
                continue
            
            if param.annotation != inspect.Parameter.empty:
                # Try to resolve the dependency
                if self.is_registered(param.annotation):
                    kwargs[param_name] = self.resolve(param.annotation)
                elif param.default != inspect.Parameter.empty:
                    # Use default value if available
                    kwargs[param_name] = param.default
                else:
                    raise ValueError(f"Cannot resolve dependency {param.annotation} for {implementation}")
        
        return implementation(**kwargs)


class ServiceLocator:
    """Global service locator for accessing the container."""
    
    _container: Optional[IServiceContainer] = None
    
    @classmethod
    def set_container(cls, container: IServiceContainer) -> None:
        """Set the global container."""
        cls._container = container
    
    @classmethod
    def get_container(cls) -> IServiceContainer:
        """Get the global container."""
        if cls._container is None:
            cls._container = ServiceContainer()
        return cls._container
    
    @classmethod
    def resolve(cls, interface: Type[T]) -> T:
        """Resolve a service from the global container."""
        return cls.get_container().resolve(interface)
    
    @classmethod
    def register(cls, interface: Type[T], implementation: Type[T], singleton: bool = False) -> None:
        """Register a service in the global container."""
        cls.get_container().register(interface, implementation, singleton)
    
    @classmethod
    def register_instance(cls, interface: Type[T], instance: T) -> None:
        """Register an instance in the global container."""
        cls.get_container().register_instance(interface, instance)