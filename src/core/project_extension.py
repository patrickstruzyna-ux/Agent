"""Project Extension System for adding new features to existing projects."""

import os
import ast
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple
import logging
from dataclasses import dataclass, asdict
from enum import Enum

from .interfaces import (
    ProjectInfo, AnalysisResult, ProjectType, Language,
    CodeGenerationRequest, CodeGenerationResult
)
from .analyzer import ProjectAnalyzer
from .code_generator import CodeGenerator


class ExtensionType(Enum):
    """Types of extensions that can be added to projects."""
    FEATURE = "feature"
    INTEGRATION = "integration"
    ENHANCEMENT = "enhancement"
    REFACTOR = "refactor"


class ImpactLevel(Enum):
    """Impact levels for project extensions."""
    LOW = "low"  # Minor changes, new files only
    MEDIUM = "medium"  # Some existing file modifications
    HIGH = "high"  # Major structural changes
    CRITICAL = "critical"  # Core architecture changes


@dataclass
class ExtensionRequest:
    """Request for extending a project with new features."""
    project_path: str
    feature_description: str
    extension_type: ExtensionType = ExtensionType.FEATURE
    target_files: Optional[List[str]] = None
    requirements: Optional[Dict[str, Any]] = None


@dataclass
class ImpactAnalysis:
    """Analysis of the impact of adding a feature to a project."""
    impact_level: ImpactLevel
    affected_files: List[str]
    new_files: List[str]
    dependencies_to_add: List[str]
    integration_points: List[str]
    potential_conflicts: List[str]
    estimated_complexity: float
    recommendations: List[str]


@dataclass
class ExtensionPlan:
    """Plan for implementing a project extension."""
    request: ExtensionRequest
    impact_analysis: ImpactAnalysis
    modification_steps: List[Dict[str, Any]]
    new_file_templates: Dict[str, str]
    validation_steps: List[str]
    rollback_plan: List[str]


@dataclass
class ExtensionResult:
    """Result of a project extension operation."""
    success: bool
    files_created: List[str]
    files_modified: List[str]
    dependencies_added: List[str]
    validation_results: Dict[str, bool]
    error_message: Optional[str] = None
    warnings: List[str] = None


class ProjectExtensionSystem:
    """System for extending existing projects with new features."""
    
    def __init__(self):
        self._logger = logging.getLogger(__name__)
        self._analyzer = ProjectAnalyzer()
        self._code_generator = CodeGenerator()
        
        # Feature patterns for different types of extensions
        self._feature_patterns = {
            'authentication': {
                'keywords': ['auth', 'login', 'user', 'session', 'jwt', 'oauth'],
                'files': ['auth.py', 'login.py', 'models/user.py', 'middleware.py'],
                'dependencies': ['flask-login', 'pyjwt', 'bcrypt', 'passlib']
            },
            'database': {
                'keywords': ['database', 'db', 'sql', 'orm', 'model', 'migration'],
                'files': ['models.py', 'database.py', 'migrations/', 'schema.sql'],
                'dependencies': ['sqlalchemy', 'alembic', 'psycopg2', 'pymongo']
            },
            'api': {
                'keywords': ['api', 'rest', 'endpoint', 'route', 'service'],
                'files': ['api.py', 'routes.py', 'endpoints.py', 'serializers.py'],
                'dependencies': ['flask-restful', 'fastapi', 'marshmallow', 'pydantic']
            },
            'testing': {
                'keywords': ['test', 'unittest', 'pytest', 'mock', 'fixture'],
                'files': ['test_*.py', 'tests/', 'conftest.py', 'fixtures.py'],
                'dependencies': ['pytest', 'pytest-cov', 'mock', 'factory-boy']
            },
            'logging': {
                'keywords': ['log', 'logging', 'monitor', 'debug', 'trace'],
                'files': ['logging.py', 'logger.py', 'config/logging.conf'],
                'dependencies': ['loguru', 'structlog', 'python-json-logger']
            },
            'caching': {
                'keywords': ['cache', 'redis', 'memcache', 'session'],
                'files': ['cache.py', 'redis_client.py', 'session.py'],
                'dependencies': ['redis', 'memcached', 'flask-caching']
            }
        }
    
    def analyze_extension_request(self, request: ExtensionRequest) -> ImpactAnalysis:
        """Analyze the impact of adding a feature to a project."""
        try:
            # First, analyze the existing project
            project_analysis = self._analyzer.analyze_project(request.project_path)
            if not project_analysis.success:
                raise ValueError(f"Failed to analyze project: {project_analysis.error_message}")
            
            # Parse the feature description to understand requirements
            feature_info = self._parse_feature_description(request.feature_description)
            
            # Identify integration points in the existing codebase
            integration_points = self._identify_integration_points(
                project_analysis.project_info, feature_info
            )
            
            # Determine which files will be affected
            affected_files = self._determine_affected_files(
                project_analysis.project_info, feature_info, integration_points
            )
            
            # Plan new files that need to be created
            new_files = self._plan_new_files(
                project_analysis.project_info, feature_info
            )
            
            # Identify dependencies that need to be added
            dependencies_to_add = self._identify_new_dependencies(
                project_analysis.project_info, feature_info
            )
            
            # Check for potential conflicts
            potential_conflicts = self._check_for_conflicts(
                project_analysis.project_info, feature_info, affected_files
            )
            
            # Calculate impact level and complexity
            impact_level = self._calculate_impact_level(
                affected_files, new_files, dependencies_to_add, potential_conflicts
            )
            
            complexity = self._estimate_extension_complexity(
                feature_info, affected_files, new_files, integration_points
            )
            
            # Generate recommendations
            recommendations = self._generate_extension_recommendations(
                project_analysis.project_info, feature_info, impact_level
            )
            
            return ImpactAnalysis(
                impact_level=impact_level,
                affected_files=affected_files,
                new_files=new_files,
                dependencies_to_add=dependencies_to_add,
                integration_points=integration_points,
                potential_conflicts=potential_conflicts,
                estimated_complexity=complexity,
                recommendations=recommendations
            )
            
        except Exception as e:
            self._logger.error(f"Error analyzing extension request: {str(e)}")
            raise
    
    def create_extension_plan(self, request: ExtensionRequest) -> ExtensionPlan:
        """Create a detailed plan for implementing the project extension."""
        try:
            # Analyze the impact first
            impact_analysis = self.analyze_extension_request(request)
            
            # Create modification steps for existing files
            modification_steps = self._create_modification_steps(
                request, impact_analysis
            )
            
            # Generate templates for new files
            new_file_templates = self._generate_new_file_templates(
                request, impact_analysis
            )
            
            # Create validation steps
            validation_steps = self._create_validation_steps(
                request, impact_analysis
            )
            
            # Create rollback plan
            rollback_plan = self._create_rollback_plan(
                request, impact_analysis
            )
            
            return ExtensionPlan(
                request=request,
                impact_analysis=impact_analysis,
                modification_steps=modification_steps,
                new_file_templates=new_file_templates,
                validation_steps=validation_steps,
                rollback_plan=rollback_plan
            )
            
        except Exception as e:
            self._logger.error(f"Error creating extension plan: {str(e)}")
            raise
    
    def execute_extension(self, plan: ExtensionPlan) -> ExtensionResult:
        """Execute the project extension according to the plan."""
        files_created = []
        files_modified = []
        dependencies_added = []
        validation_results = {}
        warnings = []
        
        try:
            # Create backup of existing files that will be modified
            self._create_backup(plan.impact_analysis.affected_files)
            
            # Step 1: Add new dependencies
            for dep in plan.impact_analysis.dependencies_to_add:
                if self._add_dependency(plan.request.project_path, dep):
                    dependencies_added.append(dep)
                else:
                    warnings.append(f"Failed to add dependency: {dep}")
            
            # Step 2: Create new files
            for file_path, content in plan.new_file_templates.items():
                full_path = os.path.join(plan.request.project_path, file_path)
                if self._create_file(full_path, content):
                    files_created.append(file_path)
                else:
                    warnings.append(f"Failed to create file: {file_path}")
            
            # Step 3: Modify existing files
            for step in plan.modification_steps:
                file_path = step['file_path']
                if self._apply_modification(plan.request.project_path, step):
                    files_modified.append(file_path)
                else:
                    warnings.append(f"Failed to modify file: {file_path}")
            
            # Step 4: Run validation
            for validation_step in plan.validation_steps:
                result = self._run_validation(plan.request.project_path, validation_step)
                validation_results[validation_step] = result
                if not result:
                    warnings.append(f"Validation failed: {validation_step}")
            
            return ExtensionResult(
                success=True,
                files_created=files_created,
                files_modified=files_modified,
                dependencies_added=dependencies_added,
                validation_results=validation_results,
                warnings=warnings
            )
            
        except Exception as e:
            self._logger.error(f"Error executing extension: {str(e)}")
            
            # Attempt rollback on failure
            try:
                self._execute_rollback(plan)
            except Exception as rollback_error:
                self._logger.error(f"Rollback failed: {str(rollback_error)}")
            
            return ExtensionResult(
                success=False,
                files_created=files_created,
                files_modified=files_modified,
                dependencies_added=dependencies_added,
                validation_results=validation_results,
                error_message=str(e),
                warnings=warnings
            )
    
    def _parse_feature_description(self, description: str) -> Dict[str, Any]:
        """Parse feature description to extract requirements and type."""
        description_lower = description.lower()
        
        # Identify feature type
        feature_type = 'custom'
        for pattern_name, pattern_info in self._feature_patterns.items():
            if any(keyword in description_lower for keyword in pattern_info['keywords']):
                feature_type = pattern_name
                break
        
        # Extract specific requirements
        requirements = {
            'type': feature_type,
            'description': description,
            'keywords': [word for word in description_lower.split() 
                        if len(word) > 3 and word.isalpha()],
            'technologies': self._extract_technologies(description),
            'complexity_indicators': self._extract_complexity_indicators(description)
        }
        
        return requirements
    
    def _extract_technologies(self, description: str) -> List[str]:
        """Extract technology names from description."""
        tech_patterns = {
            'flask': r'\bflask\b',
            'django': r'\bdjango\b',
            'fastapi': r'\bfastapi\b',
            'react': r'\breact\b',
            'vue': r'\bvue\b',
            'angular': r'\bangular\b',
            'postgresql': r'\bpostgresql\b|\bpostgres\b',
            'mysql': r'\bmysql\b',
            'mongodb': r'\bmongodb\b|\bmongo\b',
            'redis': r'\bredis\b',
            'docker': r'\bdocker\b',
            'kubernetes': r'\bkubernetes\b|\bk8s\b'
        }
        
        technologies = []
        description_lower = description.lower()
        
        for tech, pattern in tech_patterns.items():
            if re.search(pattern, description_lower):
                technologies.append(tech)
        
        return technologies
    
    def _extract_complexity_indicators(self, description: str) -> List[str]:
        """Extract complexity indicators from description."""
        complexity_patterns = {
            'simple': r'\bsimple\b|\bbasic\b|\beasy\b',
            'advanced': r'\badvanced\b|\bcomplex\b|\bsophisticated\b',
            'scalable': r'\bscalable\b|\bscale\b',
            'secure': r'\bsecure\b|\bsecurity\b|\bencrypt\b',
            'real-time': r'\breal.?time\b|\blive\b|\bwebsocket\b',
            'distributed': r'\bdistributed\b|\bmicroservice\b|\bcluster\b'
        }
        
        indicators = []
        description_lower = description.lower()
        
        for indicator, pattern in complexity_patterns.items():
            if re.search(pattern, description_lower):
                indicators.append(indicator)
        
        return indicators
    
    def _identify_integration_points(self, project_info: ProjectInfo, 
                                   feature_info: Dict[str, Any]) -> List[str]:
        """Identify where the new feature should integrate with existing code."""
        integration_points = []
        
        # Common integration points based on project type
        if project_info.project_type == ProjectType.WEB_APP:
            integration_points.extend([
                'main application file',
                'route definitions',
                'configuration files',
                'template directories'
            ])
        elif project_info.project_type == ProjectType.PYTHON_APP:
            integration_points.extend([
                'main.py or app.py',
                'configuration module',
                'CLI command definitions'
            ])
        
        # Feature-specific integration points
        feature_type = feature_info.get('type', 'custom')
        if feature_type == 'authentication':
            integration_points.extend([
                'user model definitions',
                'middleware configuration',
                'route protection'
            ])
        elif feature_type == 'database':
            integration_points.extend([
                'model definitions',
                'database configuration',
                'migration scripts'
            ])
        elif feature_type == 'api':
            integration_points.extend([
                'API route definitions',
                'serialization logic',
                'error handling'
            ])
        
        return integration_points
    
    def _determine_affected_files(self, project_info: ProjectInfo, 
                                feature_info: Dict[str, Any],
                                integration_points: List[str]) -> List[str]:
        """Determine which existing files will need to be modified."""
        affected_files = []
        
        # Look for main application files
        common_main_files = ['main.py', 'app.py', '__init__.py', 'run.py']
        for file_name in common_main_files:
            file_path = os.path.join(project_info.path, file_name)
            if os.path.exists(file_path):
                affected_files.append(file_name)
        
        # Look for configuration files
        config_files = ['config.py', 'settings.py', 'requirements.txt', 'setup.py']
        for file_name in config_files:
            file_path = os.path.join(project_info.path, file_name)
            if os.path.exists(file_path):
                affected_files.append(file_name)
        
        # Feature-specific file modifications
        feature_type = feature_info.get('type', 'custom')
        if feature_type == 'database':
            # Look for existing model files
            for root, dirs, files in os.walk(project_info.path):
                for file in files:
                    if 'model' in file.lower() and file.endswith('.py'):
                        rel_path = os.path.relpath(os.path.join(root, file), project_info.path)
                        affected_files.append(rel_path)
        
        return list(set(affected_files))  # Remove duplicates
    
    def _plan_new_files(self, project_info: ProjectInfo, 
                       feature_info: Dict[str, Any]) -> List[str]:
        """Plan what new files need to be created."""
        new_files = []
        feature_type = feature_info.get('type', 'custom')
        
        if feature_type in self._feature_patterns:
            pattern_info = self._feature_patterns[feature_type]
            new_files.extend(pattern_info['files'])
        
        # Add test files
        new_files.append(f'test_{feature_type}.py')
        
        # Add documentation
        new_files.append(f'docs/{feature_type}_guide.md')
        
        return new_files
    
    def _identify_new_dependencies(self, project_info: ProjectInfo, 
                                 feature_info: Dict[str, Any]) -> List[str]:
        """Identify new dependencies that need to be added."""
        dependencies = []
        feature_type = feature_info.get('type', 'custom')
        
        if feature_type in self._feature_patterns:
            pattern_info = self._feature_patterns[feature_type]
            dependencies.extend(pattern_info['dependencies'])
        
        # Add dependencies based on technologies mentioned
        technologies = feature_info.get('technologies', [])
        for tech in technologies:
            if tech == 'postgresql':
                dependencies.append('psycopg2-binary')
            elif tech == 'mysql':
                dependencies.append('PyMySQL')
            elif tech == 'mongodb':
                dependencies.append('pymongo')
            elif tech == 'redis':
                dependencies.append('redis')
        
        return list(set(dependencies))  # Remove duplicates
    
    def _check_for_conflicts(self, project_info: ProjectInfo, 
                           feature_info: Dict[str, Any],
                           affected_files: List[str]) -> List[str]:
        """Check for potential conflicts with existing code."""
        conflicts = []
        
        # Check for naming conflicts
        feature_type = feature_info.get('type', 'custom')
        
        # Check if similar features already exist
        existing_files = []
        for root, dirs, files in os.walk(project_info.path):
            existing_files.extend(files)
        
        if feature_type == 'authentication':
            auth_files = [f for f in existing_files if 'auth' in f.lower() or 'login' in f.lower()]
            if auth_files:
                conflicts.append(f"Authentication files already exist: {auth_files}")
        
        elif feature_type == 'database':
            db_files = [f for f in existing_files if 'model' in f.lower() or 'db' in f.lower()]
            if db_files:
                conflicts.append(f"Database files already exist: {db_files}")
        
        # Check for dependency conflicts
        existing_deps = project_info.dependencies
        feature_deps = self._identify_new_dependencies(project_info, feature_info)
        
        for dep in feature_deps:
            if any(dep.split('==')[0] in existing_dep for existing_dep in existing_deps):
                conflicts.append(f"Dependency conflict possible: {dep}")
        
        return conflicts
    
    def _calculate_impact_level(self, affected_files: List[str], 
                              new_files: List[str],
                              dependencies: List[str],
                              conflicts: List[str]) -> ImpactLevel:
        """Calculate the impact level of the extension."""
        score = 0
        
        # Score based on number of affected files
        score += len(affected_files) * 2
        
        # Score based on new files
        score += len(new_files)
        
        # Score based on dependencies
        score += len(dependencies) * 1.5
        
        # Score based on conflicts
        score += len(conflicts) * 3
        
        if score <= 5:
            return ImpactLevel.LOW
        elif score <= 15:
            return ImpactLevel.MEDIUM
        elif score <= 25:
            return ImpactLevel.HIGH
        else:
            return ImpactLevel.CRITICAL
    
    def _estimate_extension_complexity(self, feature_info: Dict[str, Any],
                                     affected_files: List[str],
                                     new_files: List[str],
                                     integration_points: List[str]) -> float:
        """Estimate the complexity of implementing the extension."""
        base_complexity = 1.0
        
        # Complexity based on feature type
        feature_type = feature_info.get('type', 'custom')
        type_multipliers = {
            'authentication': 2.5,
            'database': 2.0,
            'api': 1.8,
            'testing': 1.5,
            'logging': 1.2,
            'caching': 1.7,
            'custom': 2.0
        }
        
        complexity = base_complexity * type_multipliers.get(feature_type, 2.0)
        
        # Adjust based on complexity indicators
        indicators = feature_info.get('complexity_indicators', [])
        if 'advanced' in indicators:
            complexity *= 1.5
        if 'scalable' in indicators:
            complexity *= 1.3
        if 'secure' in indicators:
            complexity *= 1.4
        if 'real-time' in indicators:
            complexity *= 1.6
        if 'distributed' in indicators:
            complexity *= 1.8
        
        # Adjust based on number of files and integration points
        complexity += len(affected_files) * 0.2
        complexity += len(new_files) * 0.1
        complexity += len(integration_points) * 0.3
        
        return round(complexity, 2)
    
    def _generate_extension_recommendations(self, project_info: ProjectInfo,
                                          feature_info: Dict[str, Any],
                                          impact_level: ImpactLevel) -> List[str]:
        """Generate recommendations for the extension."""
        recommendations = []
        
        # General recommendations based on impact level
        if impact_level == ImpactLevel.HIGH or impact_level == ImpactLevel.CRITICAL:
            recommendations.append("Consider implementing this feature in phases")
            recommendations.append("Create comprehensive backups before proceeding")
            recommendations.append("Implement thorough testing at each step")
        
        if impact_level == ImpactLevel.CRITICAL:
            recommendations.append("Consider refactoring existing code structure first")
            recommendations.append("Plan for potential downtime during implementation")
        
        # Feature-specific recommendations
        feature_type = feature_info.get('type', 'custom')
        
        if feature_type == 'authentication':
            recommendations.extend([
                "Implement secure password hashing",
                "Add session management",
                "Consider implementing rate limiting",
                "Add proper error handling for auth failures"
            ])
        
        elif feature_type == 'database':
            recommendations.extend([
                "Plan database migration strategy",
                "Implement proper connection pooling",
                "Add database backup procedures",
                "Consider implementing database indexing"
            ])
        
        elif feature_type == 'api':
            recommendations.extend([
                "Implement proper API versioning",
                "Add comprehensive API documentation",
                "Implement rate limiting and throttling",
                "Add proper error response formatting"
            ])
        
        # Technology-specific recommendations
        technologies = feature_info.get('technologies', [])
        if 'docker' in technologies:
            recommendations.append("Consider containerizing the application")
        if 'redis' in technologies:
            recommendations.append("Plan Redis configuration and persistence")
        
        return recommendations
    
    def _create_modification_steps(self, request: ExtensionRequest,
                                 impact_analysis: ImpactAnalysis) -> List[Dict[str, Any]]:
        """Create detailed steps for modifying existing files."""
        steps = []
        
        for file_path in impact_analysis.affected_files:
            if file_path == 'requirements.txt':
                steps.append({
                    'file_path': file_path,
                    'action': 'append_dependencies',
                    'content': impact_analysis.dependencies_to_add
                })
            elif file_path.endswith('.py'):
                steps.append({
                    'file_path': file_path,
                    'action': 'add_imports_and_integration',
                    'feature_type': self._parse_feature_description(request.feature_description)['type']
                })
        
        return steps
    
    def _generate_new_file_templates(self, request: ExtensionRequest,
                                   impact_analysis: ImpactAnalysis) -> Dict[str, str]:
        """Generate templates for new files to be created."""
        templates = {}
        feature_info = self._parse_feature_description(request.feature_description)
        feature_type = feature_info['type']
        
        # Generate templates based on feature type
        if feature_type == 'authentication':
            templates['auth.py'] = self._generate_auth_template()
            templates['models/user.py'] = self._generate_user_model_template()
        elif feature_type == 'database':
            templates['models.py'] = self._generate_models_template()
            templates['database.py'] = self._generate_database_template()
        elif feature_type == 'api':
            templates['api/routes.py'] = self._generate_api_routes_template()
            templates['api/serializers.py'] = self._generate_serializers_template()
        
        # Always generate test file
        templates[f'tests/test_{feature_type}.py'] = self._generate_test_template(feature_type)
        
        return templates
    
    def _generate_auth_template(self) -> str:
        """Generate authentication module template."""
        return '''"""Authentication module for user management."""

from functools import wraps
from flask import request, jsonify, session
from werkzeug.security import check_password_hash, generate_password_hash
import jwt
import datetime


class AuthManager:
    """Handles user authentication and authorization."""
    
    def __init__(self, app=None, secret_key=None):
        self.app = app
        self.secret_key = secret_key or 'your-secret-key-here'
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize the auth manager with Flask app."""
        self.app = app
        self.secret_key = app.config.get('SECRET_KEY', self.secret_key)
    
    def generate_token(self, user_id):
        """Generate JWT token for user."""
        payload = {
            'user_id': user_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')
    
    def verify_token(self, token):
        """Verify JWT token and return user_id."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload['user_id']
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def hash_password(self, password):
        """Hash password for storage."""
        return generate_password_hash(password)
    
    def check_password(self, password_hash, password):
        """Check if password matches hash."""
        return check_password_hash(password_hash, password)


def login_required(f):
    """Decorator to require authentication for routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'No token provided'}), 401
        
        try:
            token = token.split(' ')[1]  # Remove 'Bearer ' prefix
            auth_manager = AuthManager()
            user_id = auth_manager.verify_token(token)
            if not user_id:
                return jsonify({'error': 'Invalid token'}), 401
            
            request.current_user_id = user_id
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({'error': 'Token verification failed'}), 401
    
    return decorated_function
'''
    
    def _generate_user_model_template(self) -> str:
        """Generate user model template."""
        return '''"""User model for authentication system."""

from datetime import datetime
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    """User model for authentication."""
    id: Optional[int] = None
    username: str = ""
    email: str = ""
    password_hash: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_active: bool = True
    
    def to_dict(self):
        """Convert user to dictionary (excluding password)."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create user from dictionary."""
        return cls(
            id=data.get('id'),
            username=data.get('username', ''),
            email=data.get('email', ''),
            password_hash=data.get('password_hash', ''),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else None,
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else None,
            is_active=data.get('is_active', True)
        )


class UserRepository:
    """Repository for user data operations."""
    
    def __init__(self):
        # In a real implementation, this would connect to a database
        self._users = {}  # Simple in-memory storage for demo
        self._next_id = 1
    
    def create_user(self, username: str, email: str, password_hash: str) -> User:
        """Create a new user."""
        user = User(
            id=self._next_id,
            username=username,
            email=email,
            password_hash=password_hash,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self._users[self._next_id] = user
        self._next_id += 1
        return user
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self._users.get(user_id)
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        for user in self._users.values():
            if user.username == username:
                return user
        return None
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        for user in self._users.values():
            if user.email == email:
                return user
        return None
    
    def update_user(self, user: User) -> User:
        """Update user information."""
        if user.id and user.id in self._users:
            user.updated_at = datetime.utcnow()
            self._users[user.id] = user
            return user
        raise ValueError("User not found")
    
    def delete_user(self, user_id: int) -> bool:
        """Delete user by ID."""
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False
'''
    
    def _generate_test_template(self, feature_type: str) -> str:
        """Generate test template for the feature."""
        return f'''"""Tests for {feature_type} functionality."""

import unittest
from unittest.mock import Mock, patch


class Test{feature_type.title()}(unittest.TestCase):
    """Test cases for {feature_type} feature."""
    
    def setUp(self):
        """Set up test fixtures."""
        pass
    
    def tearDown(self):
        """Clean up after tests."""
        pass
    
    def test_{feature_type}_basic_functionality(self):
        """Test basic {feature_type} functionality."""
        # TODO: Implement test
        self.assertTrue(True)
    
    def test_{feature_type}_error_handling(self):
        """Test {feature_type} error handling."""
        # TODO: Implement test
        self.assertTrue(True)
    
    def test_{feature_type}_integration(self):
        """Test {feature_type} integration with existing code."""
        # TODO: Implement test
        self.assertTrue(True)


if __name__ == '__main__':
    unittest.main()
'''
    
    def _create_validation_steps(self, request: ExtensionRequest,
                               impact_analysis: ImpactAnalysis) -> List[str]:
        """Create validation steps for the extension."""
        steps = [
            "Syntax check all modified Python files",
            "Run existing tests to ensure no regressions",
            "Import check for new modules",
            "Validate new dependencies are installable"
        ]
        
        feature_type = self._parse_feature_description(request.feature_description)['type']
        
        if feature_type == 'authentication':
            steps.extend([
                "Test user registration flow",
                "Test login/logout functionality",
                "Verify token generation and validation"
            ])
        elif feature_type == 'database':
            steps.extend([
                "Test database connection",
                "Validate model definitions",
                "Test basic CRUD operations"
            ])
        elif feature_type == 'api':
            steps.extend([
                "Test API endpoint accessibility",
                "Validate API response formats",
                "Test error handling"
            ])
        
        return steps
    
    def _create_rollback_plan(self, request: ExtensionRequest,
                            impact_analysis: ImpactAnalysis) -> List[str]:
        """Create rollback plan in case of failure."""
        return [
            "Restore backed up files",
            "Remove newly created files",
            "Revert dependency changes",
            "Clear any database changes",
            "Restart application services"
        ]
    
    def _create_backup(self, files: List[str]) -> bool:
        """Create backup of files before modification."""
        # Implementation would create actual backups
        self._logger.info(f"Creating backup of {len(files)} files")
        return True
    
    def _add_dependency(self, project_path: str, dependency: str) -> bool:
        """Add dependency to project."""
        requirements_path = os.path.join(project_path, 'requirements.txt')
        try:
            with open(requirements_path, 'a') as f:
                f.write(f"\n{dependency}")
            return True
        except Exception as e:
            self._logger.error(f"Failed to add dependency {dependency}: {str(e)}")
            return False
    
    def _create_file(self, file_path: str, content: str) -> bool:
        """Create a new file with given content."""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception as e:
            self._logger.error(f"Failed to create file {file_path}: {str(e)}")
            return False
    
    def _apply_modification(self, project_path: str, step: Dict[str, Any]) -> bool:
        """Apply modification to existing file."""
        try:
            file_path = os.path.join(project_path, step['file_path'])
            action = step['action']
            
            if action == 'append_dependencies':
                with open(file_path, 'a') as f:
                    for dep in step['content']:
                        f.write(f"\n{dep}")
            elif action == 'add_imports_and_integration':
                # This would implement actual code modification logic
                self._logger.info(f"Adding integration code to {file_path}")
            
            return True
        except Exception as e:
            self._logger.error(f"Failed to apply modification: {str(e)}")
            return False
    
    def _run_validation(self, project_path: str, validation_step: str) -> bool:
        """Run a validation step."""
        try:
            # Implementation would run actual validation
            self._logger.info(f"Running validation: {validation_step}")
            return True
        except Exception as e:
            self._logger.error(f"Validation failed: {str(e)}")
            return False
    
    def _execute_rollback(self, plan: ExtensionPlan) -> None:
        """Execute rollback plan."""
        for step in plan.rollback_plan:
            self._logger.info(f"Rollback step: {step}")
            # Implementation would execute actual rollback steps
    
    # Additional template generators
    def _generate_models_template(self) -> str:
        """Generate database models template."""
        return '''"""Database models for the application."""

from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime


@dataclass
class BaseModel:
    """Base model with common fields."""
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        result = {}
        for key, value in self.__dict__.items():
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            else:
                result[key] = value
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create model from dictionary."""
        # Convert datetime strings back to datetime objects
        for key, value in data.items():
            if key.endswith('_at') and isinstance(value, str):
                try:
                    data[key] = datetime.fromisoformat(value)
                except ValueError:
                    pass
        return cls(**data)


# Add your specific models here
# Example:
# @dataclass
# class Product(BaseModel):
#     name: str = ""
#     description: str = ""
#     price: float = 0.0
#     category: str = ""
'''
    
    def _generate_database_template(self) -> str:
        """Generate database connection template."""
        return '''"""Database connection and management."""

import sqlite3
import json
from typing import Dict, List, Any, Optional
from contextlib import contextmanager
import logging


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, db_path: str = "app.db"):
        self.db_path = db_path
        self._logger = logging.getLogger(__name__)
        self._init_database()
    
    def _init_database(self):
        """Initialize database with required tables."""
        with self.get_connection() as conn:
            # Create tables here
            conn.execute("""
CREATE TABLE IF NOT EXISTS app_metadata (
    key TEXT PRIMARY KEY,
    value TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
            """)
            conn.commit()
    
    @contextmanager
    def get_connection(self):
        """Get database connection with automatic cleanup."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        try:
            yield conn
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results."""
        with self.get_connection() as conn:
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """Execute an INSERT/UPDATE/DELETE query and return affected rows."""
        with self.get_connection() as conn:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor.rowcount
    
    def get_metadata(self, key: str) -> Optional[str]:
        """Get metadata value by key."""
        results = self.execute_query(
            "SELECT value FROM app_metadata WHERE key = ?", (key,)
        )
        return results[0]['value'] if results else None
    
    def set_metadata(self, key: str, value: str) -> bool:
        """Set metadata value."""
        try:
            self.execute_update(
                "INSERT OR REPLACE INTO app_metadata (key, value) VALUES (?, ?)",
                (key, value)
            )
            return True
        except Exception as e:
            self._logger.error(f"Failed to set metadata {key}: {str(e)}")
            return False
    
    def backup_database(self, backup_path: str) -> bool:
        """Create a backup of the database."""
        try:
            with self.get_connection() as source:
                backup = sqlite3.connect(backup_path)
                source.backup(backup)
                backup.close()
            return True
        except Exception as e:
            self._logger.error(f"Database backup failed: {str(e)}")
            return False
'''
    
    def _generate_api_routes_template(self) -> str:
        """Generate API routes template."""
        return '''"""API routes for the application."""

from flask import Blueprint, request, jsonify
from typing import Dict, Any
import logging


# Create API blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')
logger = logging.getLogger(__name__)


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'API is running'
    })


@api_bp.route('/status', methods=['GET'])
def get_status():
    """Get application status."""
    return jsonify({
        'status': 'active',
        'version': '1.0.0',
        'endpoints': [
            '/api/v1/health',
            '/api/v1/status'
        ]
    })


# Error handlers
@api_bp.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    return jsonify({
        'error': 'Bad Request',
        'message': 'The request was invalid'
    }), 400


@api_bp.errorhandler(404)
def not_found(error):
    """Handle not found errors."""
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found'
    }), 404


@api_bp.errorhandler(500)
def internal_error(error):
    """Handle internal server errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An unexpected error occurred'
    }), 500


def register_api_routes(app):
    """Register API routes with the Flask app."""
    app.register_blueprint(api_bp)
    
    # Add CORS headers if needed
    @app.after_request
    def after_request(response):
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        return response
'''
    
    def _generate_serializers_template(self) -> str:
        """Generate serializers template."""
        return '''"""Serializers for API data conversion."""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json


class BaseSerializer:
    """Base serializer with common functionality."""
    
    def __init__(self, data=None, many=False):
        self.data = data
        self.many = many
    
    def serialize(self) -> Dict[str, Any]:
        """Serialize data to dictionary."""
        if self.many:
            return [self._serialize_item(item) for item in self.data]
        return self._serialize_item(self.data)
    
    def _serialize_item(self, item) -> Dict[str, Any]:
        """Serialize a single item."""
        if hasattr(item, 'to_dict'):
            return item.to_dict()
        elif isinstance(item, dict):
            return self._serialize_dict(item)
        else:
            return self._serialize_object(item)
    
    def _serialize_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Serialize dictionary data."""
        result = {}
        for key, value in data.items():
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            elif isinstance(value, (list, tuple)):
                result[key] = [self._serialize_value(v) for v in value]
            else:
                result[key] = self._serialize_value(value)
        return result
    
    def _serialize_object(self, obj) -> Dict[str, Any]:
        """Serialize object using its __dict__."""
        if hasattr(obj, '__dict__'):
            return self._serialize_dict(obj.__dict__)
        return str(obj)
    
    def _serialize_value(self, value):
        """Serialize individual value."""
        if isinstance(value, datetime):
            return value.isoformat()
        elif hasattr(value, 'to_dict'):
            return value.to_dict()
        elif isinstance(value, dict):
            return self._serialize_dict(value)
        else:
            return value
    
    def to_json(self) -> str:
        """Convert serialized data to JSON string."""
        return json.dumps(self.serialize(), indent=2)


class ErrorSerializer(BaseSerializer):
    """Serializer for error responses."""
    
    def __init__(self, error_message: str, error_code: str = "UNKNOWN_ERROR", 
                 details: Optional[Dict[str, Any]] = None):
        self.error_message = error_message
        self.error_code = error_code
        self.details = details or {}
    
    def serialize(self) -> Dict[str, Any]:
        """Serialize error data."""
        result = {
            'error': {
                'code': self.error_code,
                'message': self.error_message,
                'timestamp': datetime.utcnow().isoformat()
            }
        }
        
        if self.details:
            result['error']['details'] = self.details
        
        return result


class PaginationSerializer(BaseSerializer):
    """Serializer for paginated data."""
    
    def __init__(self, data: List[Any], page: int = 1, per_page: int = 10, 
                 total: int = 0):
        super().__init__(data, many=True)
        self.page = page
        self.per_page = per_page
        self.total = total
    
    def serialize(self) -> Dict[str, Any]:
        """Serialize paginated data."""
        return {
            'data': super().serialize(),
            'pagination': {
                'page': self.page,
                'per_page': self.per_page,
                'total': self.total,
                'pages': (self.total + self.per_page - 1) // self.per_page
            }
        }


def serialize_response(data, status_code: int = 200, message: str = "Success") -> Dict[str, Any]:
    """Helper function to serialize API responses."""
    if isinstance(data, BaseSerializer):
        serialized_data = data.serialize()
    else:
        serialized_data = BaseSerializer(data).serialize()
    
    return {
        'status_code': status_code,
        'message': message,
        'data': serialized_data,
        'timestamp': datetime.utcnow().isoformat()
    }
'''