"""Test data generators for comprehensive testing.

This module provides utilities to generate realistic test data for various
testing scenarios including code samples, project structures, and test cases.
"""

import json
import random
import string
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class CodeComplexity(Enum):
    """Code complexity levels."""
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"
    VERY_COMPLEX = "very_complex"


class Language(Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CSHARP = "csharp"


@dataclass
class CodeSample:
    """Represents a code sample with metadata."""
    content: str
    language: Language
    complexity: CodeComplexity
    has_code_smells: bool
    file_name: str
    description: str
    expected_smells: List[str]


@dataclass
class ProjectStructure:
    """Represents a project structure."""
    name: str
    language: Language
    files: Dict[str, str]  # file_path -> content
    directories: List[str]
    config_files: Dict[str, str]
    dependencies: List[str]


class CodeSampleGenerator:
    """Generates code samples with various characteristics."""
    
    def __init__(self):
        self.python_templates = {
            CodeComplexity.SIMPLE: self._get_simple_python_templates(),
            CodeComplexity.MEDIUM: self._get_medium_python_templates(),
            CodeComplexity.COMPLEX: self._get_complex_python_templates(),
            CodeComplexity.VERY_COMPLEX: self._get_very_complex_python_templates()
        }
        
        self.javascript_templates = {
            CodeComplexity.SIMPLE: self._get_simple_javascript_templates(),
            CodeComplexity.MEDIUM: self._get_medium_javascript_templates(),
            CodeComplexity.COMPLEX: self._get_complex_javascript_templates(),
            CodeComplexity.VERY_COMPLEX: self._get_very_complex_javascript_templates()
        }
    
    def generate_code_sample(
        self, 
        language: Language, 
        complexity: CodeComplexity,
        with_smells: bool = True,
        custom_name: Optional[str] = None
    ) -> CodeSample:
        """Generate a code sample with specified characteristics."""
        
        if language == Language.PYTHON:
            templates = self.python_templates[complexity]
            extension = ".py"
        elif language == Language.JAVASCRIPT:
            templates = self.javascript_templates[complexity]
            extension = ".js"
        else:
            raise ValueError(f"Unsupported language: {language}")
        
        # Select appropriate template based on smell requirement
        if with_smells:
            template = random.choice([t for t in templates if t["has_smells"]])
        else:
            template = random.choice([t for t in templates if not t["has_smells"]])
        
        file_name = custom_name or f"{template['name']}{extension}"
        
        return CodeSample(
            content=template["content"],
            language=language,
            complexity=complexity,
            has_code_smells=template["has_smells"],
            file_name=file_name,
            description=template["description"],
            expected_smells=template["expected_smells"]
        )
    
    def generate_multiple_samples(
        self,
        count: int,
        language: Language,
        complexity_distribution: Optional[Dict[CodeComplexity, float]] = None
    ) -> List[CodeSample]:
        """Generate multiple code samples with complexity distribution."""
        
        if complexity_distribution is None:
            complexity_distribution = {
                CodeComplexity.SIMPLE: 0.3,
                CodeComplexity.MEDIUM: 0.4,
                CodeComplexity.COMPLEX: 0.2,
                CodeComplexity.VERY_COMPLEX: 0.1
            }
        
        samples = []
        for i in range(count):
            # Choose complexity based on distribution
            rand_val = random.random()
            cumulative = 0
            chosen_complexity = CodeComplexity.SIMPLE
            
            for complexity, probability in complexity_distribution.items():
                cumulative += probability
                if rand_val <= cumulative:
                    chosen_complexity = complexity
                    break
            
            # Randomly decide if sample should have smells
            with_smells = random.choice([True, False])
            
            sample = self.generate_code_sample(
                language=language,
                complexity=chosen_complexity,
                with_smells=with_smells,
                custom_name=f"sample_{i+1}"
            )
            samples.append(sample)
        
        return samples
    
    def _get_simple_python_templates(self) -> List[Dict[str, Any]]:
        """Get simple Python code templates."""
        return [
            {
                "name": "simple_calculator",
                "description": "Simple calculator with basic operations",
                "has_smells": False,
                "expected_smells": [],
                "content": '''
"""Simple calculator module."""

def add(a, b):
    """Add two numbers."""
    return a + b

def subtract(a, b):
    """Subtract two numbers."""
    return a - b

def multiply(a, b):
    """Multiply two numbers."""
    return a * b

def divide(a, b):
    """Divide two numbers."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
'''
            },
            {
                "name": "simple_with_smell",
                "description": "Simple code with long parameter list",
                "has_smells": True,
                "expected_smells": ["long_parameter_list"],
                "content": '''
"""Simple module with code smell."""

def process_user_data(first_name, last_name, email, phone, address, city, state, zip_code, country, age, gender):
    """Process user data with too many parameters."""
    return {
        "name": f"{first_name} {last_name}",
        "contact": {"email": email, "phone": phone},
        "address": {"street": address, "city": city, "state": state, "zip": zip_code, "country": country},
        "demographics": {"age": age, "gender": gender}
    }
'''
            }
        ]
    
    def _get_medium_python_templates(self) -> List[Dict[str, Any]]:
        """Get medium complexity Python code templates."""
        return [
            {
                "name": "data_processor",
                "description": "Data processing class with multiple methods",
                "has_smells": True,
                "expected_smells": ["large_class", "long_method"],
                "content": '''
"""Data processor with code smells."""

class DataProcessor:
    """Process various types of data."""
    
    def __init__(self):
        self.data = []
        self.processed_count = 0
        self.error_count = 0
        self.warnings = []
        self.config = {}
        self.cache = {}
        self.temp_storage = []
        self.metadata = {}
    
    def process_csv_data(self, file_path):
        """Process CSV data with many operations."""
        import csv
        results = []
        
        # Read file
        with open(file_path, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Validate data
                if not row.get('id'):
                    self.error_count += 1
                    continue
                
                # Clean data
                cleaned_row = {}
                for key, value in row.items():
                    if value:
                        cleaned_row[key.strip().lower()] = value.strip()
                
                # Transform data
                if 'date' in cleaned_row:
                    try:
                        from datetime import datetime
                        cleaned_row['date'] = datetime.strptime(cleaned_row['date'], '%Y-%m-%d')
                    except ValueError:
                        self.warnings.append(f"Invalid date format in row {cleaned_row.get('id')}")
                
                # Validate business rules
                if 'amount' in cleaned_row:
                    try:
                        amount = float(cleaned_row['amount'])
                        if amount < 0:
                            self.warnings.append(f"Negative amount in row {cleaned_row.get('id')}")
                        cleaned_row['amount'] = amount
                    except ValueError:
                        self.error_count += 1
                        continue
                
                # Apply filters
                if self._should_include_row(cleaned_row):
                    results.append(cleaned_row)
                    self.processed_count += 1
        
        return results
    
    def _should_include_row(self, row):
        """Check if row should be included."""
        return True
'''
            },
            {
                "name": "clean_medium",
                "description": "Medium complexity clean code",
                "has_smells": False,
                "expected_smells": [],
                "content": '''
"""Clean medium complexity code."""

class UserManager:
    """Manage user operations."""
    
    def __init__(self, database):
        self.database = database
    
    def create_user(self, user_data):
        """Create a new user."""
        if self._validate_user_data(user_data):
            return self.database.insert_user(user_data)
        return None
    
    def get_user(self, user_id):
        """Get user by ID."""
        return self.database.get_user(user_id)
    
    def update_user(self, user_id, updates):
        """Update user information."""
        if self._validate_updates(updates):
            return self.database.update_user(user_id, updates)
        return False
    
    def _validate_user_data(self, data):
        """Validate user data."""
        required_fields = ['email', 'name']
        return all(field in data for field in required_fields)
    
    def _validate_updates(self, updates):
        """Validate update data."""
        return isinstance(updates, dict) and updates
'''
            }
        ]
    
    def _get_complex_python_templates(self) -> List[Dict[str, Any]]:
        """Get complex Python code templates."""
        return [
            {
                "name": "complex_analyzer",
                "description": "Complex analyzer with multiple code smells",
                "has_smells": True,
                "expected_smells": ["god_class", "long_method", "duplicate_code", "complex_conditional"],
                "content": '''
"""Complex analyzer with multiple code smells."""

class ComplexAnalyzer:
    """Analyze complex data structures and patterns."""
    
    def __init__(self):
        self.data_cache = {}
        self.analysis_results = {}
        self.configuration = {}
        self.temp_storage = []
        self.error_log = []
        self.warning_log = []
        self.performance_metrics = {}
        self.user_preferences = {}
        self.system_state = {}
        self.external_connections = {}
    
    def analyze_complex_data(self, data, options=None):
        """Analyze complex data with many nested conditions."""
        if not data:
            return None
        
        if options is None:
            options = {}
        
        results = []
        
        for item in data:
            if isinstance(item, dict):
                if 'type' in item:
                    if item['type'] == 'A':
                        if 'subtype' in item:
                            if item['subtype'] == 'A1':
                                if 'value' in item and item['value'] > 100:
                                    if 'priority' in item and item['priority'] == 'high':
                                        results.append(self._process_high_priority_a1(item))
                                    else:
                                        results.append(self._process_normal_a1(item))
                                else:
                                    results.append(self._process_low_value_a1(item))
                            elif item['subtype'] == 'A2':
                                if 'value' in item and item['value'] > 50:
                                    results.append(self._process_a2(item))
                        else:
                            results.append(self._process_generic_a(item))
                    elif item['type'] == 'B':
                        if 'category' in item:
                            if item['category'] == 'B1':
                                results.append(self._process_b1(item))
                            elif item['category'] == 'B2':
                                results.append(self._process_b2(item))
                        else:
                            results.append(self._process_generic_b(item))
                else:
                    results.append(self._process_unknown_type(item))
            elif isinstance(item, list):
                results.extend(self.analyze_complex_data(item, options))
        
        return results
    
    def _process_high_priority_a1(self, item):
        """Process high priority A1 items."""
        # Duplicate logic pattern 1
        result = {'processed': True, 'type': 'A1_high'}
        if 'metadata' in item:
            result['metadata'] = item['metadata']
        if 'timestamp' in item:
            result['timestamp'] = item['timestamp']
        return result
    
    def _process_normal_a1(self, item):
        """Process normal A1 items."""
        # Duplicate logic pattern 2
        result = {'processed': True, 'type': 'A1_normal'}
        if 'metadata' in item:
            result['metadata'] = item['metadata']
        if 'timestamp' in item:
            result['timestamp'] = item['timestamp']
        return result
    
    def _process_low_value_a1(self, item):
        """Process low value A1 items."""
        # Duplicate logic pattern 3
        result = {'processed': True, 'type': 'A1_low'}
        if 'metadata' in item:
            result['metadata'] = item['metadata']
        if 'timestamp' in item:
            result['timestamp'] = item['timestamp']
        return result
    
    def _process_a2(self, item):
        return {'processed': True, 'type': 'A2'}
    
    def _process_generic_a(self, item):
        return {'processed': True, 'type': 'A_generic'}
    
    def _process_b1(self, item):
        return {'processed': True, 'type': 'B1'}
    
    def _process_b2(self, item):
        return {'processed': True, 'type': 'B2'}
    
    def _process_generic_b(self, item):
        return {'processed': True, 'type': 'B_generic'}
    
    def _process_unknown_type(self, item):
        return {'processed': True, 'type': 'unknown'}
'''
            }
        ]
    
    def _get_very_complex_python_templates(self) -> List[Dict[str, Any]]:
        """Get very complex Python code templates."""
        return [
            {
                "name": "legacy_system",
                "description": "Legacy system with severe code smells",
                "has_smells": True,
                "expected_smells": ["god_class", "long_method", "duplicate_code", "dead_code", "magic_numbers"],
                "content": '''
"""Legacy system with severe code smells."""

class LegacySystemManager:
    """Manages legacy system operations with many responsibilities."""
    
    def __init__(self):
        self.database_connections = {}
        self.file_handlers = {}
        self.network_connections = {}
        self.cache_managers = {}
        self.log_handlers = {}
        self.config_managers = {}
        self.security_handlers = {}
        self.performance_monitors = {}
        self.error_handlers = {}
        self.backup_managers = {}
        self.user_sessions = {}
        self.system_metrics = {}
        self.external_apis = {}
        self.temp_storage = {}
        self.cleanup_tasks = []
    
    def process_legacy_request(self, request_data, user_context, system_state):
        """Process legacy request with extremely complex logic."""
        if not request_data:
            return {'error': 'No request data', 'code': 400}
        
        # Magic numbers everywhere
        if len(request_data) > 1000:
            return {'error': 'Request too large', 'code': 413}
        
        if user_context.get('level', 0) < 5:
            if request_data.get('type') == 'admin':
                return {'error': 'Insufficient privileges', 'code': 403}
        
        # Deeply nested conditions
        if request_data.get('category') == 'financial':
            if request_data.get('amount', 0) > 10000:
                if user_context.get('verified', False):
                    if system_state.get('maintenance_mode', False):
                        if request_data.get('priority') == 'urgent':
                            if user_context.get('emergency_access', False):
                                return self._process_emergency_financial(request_data, user_context)
                            else:
                                return {'error': 'Emergency access required', 'code': 403}
                        else:
                            return {'error': 'System in maintenance', 'code': 503}
                    else:
                        return self._process_high_value_financial(request_data, user_context)
                else:
                    return {'error': 'User not verified', 'code': 403}
            else:
                return self._process_regular_financial(request_data, user_context)
        
        # Duplicate code blocks
        result = {'status': 'processing', 'timestamp': 1234567890}
        if 'metadata' in request_data:
            result['metadata'] = request_data['metadata']
        if 'tracking_id' in request_data:
            result['tracking_id'] = request_data['tracking_id']
        if 'user_id' in user_context:
            result['user_id'] = user_context['user_id']
        
        # More processing...
        if request_data.get('type') == 'data_export':
            # Another duplicate pattern
            export_result = {'status': 'exporting', 'timestamp': 1234567890}
            if 'metadata' in request_data:
                export_result['metadata'] = request_data['metadata']
            if 'tracking_id' in request_data:
                export_result['tracking_id'] = request_data['tracking_id']
            if 'user_id' in user_context:
                export_result['user_id'] = user_context['user_id']
            
            # Complex export logic
            if request_data.get('format') == 'csv':
                if request_data.get('size') == 'large':
                    if system_state.get('cpu_usage', 0) < 80:
                        return self._export_large_csv(request_data, user_context)
                    else:
                        return {'error': 'System overloaded', 'code': 503}
                else:
                    return self._export_small_csv(request_data, user_context)
            elif request_data.get('format') == 'json':
                return self._export_json(request_data, user_context)
        
        return result
    
    def _process_emergency_financial(self, data, context):
        # Dead code - this method is never actually called correctly
        unused_variable = "This is never used"
        another_unused = 42
        return {'status': 'emergency_processed'}
    
    def _process_high_value_financial(self, data, context):
        return {'status': 'high_value_processed'}
    
    def _process_regular_financial(self, data, context):
        return {'status': 'regular_processed'}
    
    def _export_large_csv(self, data, context):
        return {'status': 'csv_large_exported'}
    
    def _export_small_csv(self, data, context):
        return {'status': 'csv_small_exported'}
    
    def _export_json(self, data, context):
        return {'status': 'json_exported'}
    
    def unused_method(self):
        """This method is never called - dead code."""
        print("This will never be executed")
        return None
'''
            }
        ]
    
    def _get_simple_javascript_templates(self) -> List[Dict[str, Any]]:
        """Get simple JavaScript code templates."""
        return [
            {
                "name": "simple_utils",
                "description": "Simple utility functions",
                "has_smells": False,
                "expected_smells": [],
                "content": '''
/**
 * Simple utility functions
 */

function formatCurrency(amount) {
    return `$${amount.toFixed(2)}`;
}

function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function capitalizeFirst(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

module.exports = {
    formatCurrency,
    validateEmail,
    capitalizeFirst
};
'''
            },
            {
                "name": "simple_with_smell",
                "description": "Simple JavaScript with long function",
                "has_smells": True,
                "expected_smells": ["long_function"],
                "content": '''
/**
 * Simple JavaScript with code smell
 */

function processUserRegistration(userData) {
    // Validate input
    if (!userData.email) {
        throw new Error('Email is required');
    }
    if (!userData.password) {
        throw new Error('Password is required');
    }
    if (!userData.firstName) {
        throw new Error('First name is required');
    }
    if (!userData.lastName) {
        throw new Error('Last name is required');
    }
    
    // Clean data
    userData.email = userData.email.toLowerCase().trim();
    userData.firstName = userData.firstName.trim();
    userData.lastName = userData.lastName.trim();
    
    // Validate email format
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(userData.email)) {
        throw new Error('Invalid email format');
    }
    
    // Validate password strength
    if (userData.password.length < 8) {
        throw new Error('Password must be at least 8 characters');
    }
    
    // Hash password
    const hashedPassword = hashPassword(userData.password);
    
    // Create user object
    const user = {
        id: generateUserId(),
        email: userData.email,
        firstName: userData.firstName,
        lastName: userData.lastName,
        password: hashedPassword,
        createdAt: new Date(),
        isActive: true
    };
    
    // Save to database
    const savedUser = saveUserToDatabase(user);
    
    // Send welcome email
    sendWelcomeEmail(savedUser.email, savedUser.firstName);
    
    // Log registration
    logUserRegistration(savedUser.id);
    
    return savedUser;
}
'''
            }
        ]
    
    def _get_medium_javascript_templates(self) -> List[Dict[str, Any]]:
        """Get medium complexity JavaScript code templates."""
        return [
            {
                "name": "api_client",
                "description": "API client with code smells",
                "has_smells": True,
                "expected_smells": ["large_class", "long_method"],
                "content": '''
/**
 * API client with code smells
 */

class ApiClient {
    constructor(baseUrl, apiKey) {
        this.baseUrl = baseUrl;
        this.apiKey = apiKey;
        this.timeout = 30000;
        this.retryCount = 3;
        this.cache = new Map();
        this.requestQueue = [];
        this.rateLimitRemaining = 1000;
        this.rateLimitReset = Date.now() + 3600000;
        this.activeRequests = new Set();
        this.errorLog = [];
        this.performanceMetrics = {};
    }
    
    async makeComplexRequest(endpoint, options = {}) {
        // Validate inputs
        if (!endpoint) {
            throw new Error('Endpoint is required');
        }
        
        // Check rate limits
        if (this.rateLimitRemaining <= 0) {
            if (Date.now() < this.rateLimitReset) {
                throw new Error('Rate limit exceeded');
            } else {
                this.rateLimitRemaining = 1000;
                this.rateLimitReset = Date.now() + 3600000;
            }
        }
        
        // Check cache
        const cacheKey = `${endpoint}_${JSON.stringify(options)}`;
        if (this.cache.has(cacheKey)) {
            const cached = this.cache.get(cacheKey);
            if (Date.now() - cached.timestamp < 300000) { // 5 minutes
                return cached.data;
            }
        }
        
        // Prepare request
        const requestId = Math.random().toString(36).substr(2, 9);
        this.activeRequests.add(requestId);
        
        const requestOptions = {
            method: options.method || 'GET',
            headers: {
                'Authorization': `Bearer ${this.apiKey}`,
                'Content-Type': 'application/json',
                ...options.headers
            },
            timeout: options.timeout || this.timeout
        };
        
        if (options.body) {
            requestOptions.body = JSON.stringify(options.body);
        }
        
        let lastError;
        for (let attempt = 0; attempt < this.retryCount; attempt++) {
            try {
                const startTime = Date.now();
                const response = await fetch(`${this.baseUrl}${endpoint}`, requestOptions);
                const endTime = Date.now();
                
                // Update performance metrics
                if (!this.performanceMetrics[endpoint]) {
                    this.performanceMetrics[endpoint] = [];
                }
                this.performanceMetrics[endpoint].push(endTime - startTime);
                
                // Update rate limit info
                this.rateLimitRemaining = parseInt(response.headers.get('X-RateLimit-Remaining') || this.rateLimitRemaining);
                this.rateLimitReset = parseInt(response.headers.get('X-RateLimit-Reset') || this.rateLimitReset);
                
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                }
                
                const data = await response.json();
                
                // Cache successful response
                this.cache.set(cacheKey, {
                    data: data,
                    timestamp: Date.now()
                });
                
                this.activeRequests.delete(requestId);
                return data;
                
            } catch (error) {
                lastError = error;
                this.errorLog.push({
                    endpoint,
                    error: error.message,
                    attempt: attempt + 1,
                    timestamp: Date.now()
                });
                
                if (attempt < this.retryCount - 1) {
                    await new Promise(resolve => setTimeout(resolve, Math.pow(2, attempt) * 1000));
                }
            }
        }
        
        this.activeRequests.delete(requestId);
        throw lastError;
    }
}
'''
            }
        ]
    
    def _get_complex_javascript_templates(self) -> List[Dict[str, Any]]:
        """Get complex JavaScript code templates."""
        return [
            {
                "name": "complex_processor",
                "description": "Complex data processor with multiple smells",
                "has_smells": True,
                "expected_smells": ["god_class", "long_method", "duplicate_code"],
                "content": '''
/**
 * Complex data processor with multiple code smells
 */

class ComplexDataProcessor {
    constructor() {
        this.dataStore = new Map();
        this.processingQueue = [];
        this.errorHandlers = new Map();
        this.transformers = new Map();
        this.validators = new Map();
        this.cache = new Map();
        this.metrics = {};
        this.config = {};
        this.plugins = [];
        this.middleware = [];
        this.eventListeners = new Map();
        this.timers = new Map();
    }
    
    processComplexData(data, options = {}) {
        if (!data) return null;
        
        const results = [];
        
        for (const item of data) {
            if (item.type === 'A') {
                if (item.subtype === 'A1') {
                    if (item.priority === 'high') {
                        if (item.value > 1000) {
                            if (item.category === 'financial') {
                                // Duplicate pattern 1
                                const processed = {
                                    id: item.id,
                                    processed: true,
                                    timestamp: Date.now(),
                                    type: 'A1_high_financial'
                                };
                                if (item.metadata) processed.metadata = item.metadata;
                                if (item.tags) processed.tags = item.tags;
                                results.push(processed);
                            } else {
                                // Duplicate pattern 2
                                const processed = {
                                    id: item.id,
                                    processed: true,
                                    timestamp: Date.now(),
                                    type: 'A1_high_other'
                                };
                                if (item.metadata) processed.metadata = item.metadata;
                                if (item.tags) processed.tags = item.tags;
                                results.push(processed);
                            }
                        } else {
                            // Duplicate pattern 3
                            const processed = {
                                id: item.id,
                                processed: true,
                                timestamp: Date.now(),
                                type: 'A1_high_low_value'
                            };
                            if (item.metadata) processed.metadata = item.metadata;
                            if (item.tags) processed.tags = item.tags;
                            results.push(processed);
                        }
                    } else {
                        results.push(this.processA1Normal(item));
                    }
                } else if (item.subtype === 'A2') {
                    results.push(this.processA2(item));
                }
            } else if (item.type === 'B') {
                results.push(this.processTypeB(item));
            }
        }
        
        return results;
    }
    
    processA1Normal(item) {
        return { id: item.id, type: 'A1_normal', processed: true };
    }
    
    processA2(item) {
        return { id: item.id, type: 'A2', processed: true };
    }
    
    processTypeB(item) {
        return { id: item.id, type: 'B', processed: true };
    }
}
'''
            }
        ]
    
    def _get_very_complex_javascript_templates(self) -> List[Dict[str, Any]]:
        """Get very complex JavaScript code templates."""
        return [
            {
                "name": "legacy_manager",
                "description": "Legacy manager with severe code smells",
                "has_smells": True,
                "expected_smells": ["god_class", "long_method", "magic_numbers", "dead_code"],
                "content": '''
/**
 * Legacy manager with severe code smells
 */

class LegacySystemManager {
    constructor() {
        this.connections = new Map();
        this.handlers = new Map();
        this.cache = new Map();
        this.queues = new Map();
        this.timers = new Map();
        this.counters = new Map();
        this.flags = new Map();
        this.temp = new Map();
        this.logs = [];
        this.errors = [];
        this.warnings = [];
        this.metrics = {};
        this.config = {};
        this.state = {};
    }
    
    processLegacyRequest(request, context, options) {
        // Magic numbers everywhere
        if (request.size > 5000) {
            return { error: 'Too large', code: 413 };
        }
        
        if (context.level < 3) {
            if (request.type === 'admin') {
                return { error: 'Access denied', code: 403 };
            }
        }
        
        // Extremely nested conditions
        if (request.category === 'financial') {
            if (request.amount > 50000) {
                if (context.verified) {
                    if (this.state.maintenance) {
                        if (request.urgent) {
                            if (context.emergency) {
                                if (request.approval) {
                                    if (this.validateEmergencyFinancial(request, context)) {
                                        return this.processEmergencyFinancial(request, context);
                                    } else {
                                        return { error: 'Validation failed', code: 400 };
                                    }
                                } else {
                                    return { error: 'Approval required', code: 403 };
                                }
                            } else {
                                return { error: 'Emergency access required', code: 403 };
                            }
                        } else {
                            return { error: 'System maintenance', code: 503 };
                        }
                    } else {
                        return this.processHighValueFinancial(request, context);
                    }
                } else {
                    return { error: 'Not verified', code: 403 };
                }
            } else {
                return this.processRegularFinancial(request, context);
            }
        }
        
        return { status: 'processed' };
    }
    
    validateEmergencyFinancial(request, context) {
        return true; // Simplified
    }
    
    processEmergencyFinancial(request, context) {
        return { status: 'emergency_processed' };
    }
    
    processHighValueFinancial(request, context) {
        return { status: 'high_value_processed' };
    }
    
    processRegularFinancial(request, context) {
        return { status: 'regular_processed' };
    }
    
    // Dead code - never called
    unusedMethod() {
        console.log('This is never executed');
        const deadVariable = 42;
        return null;
    }
}
'''
            }
        ]


class ProjectStructureGenerator:
    """Generates realistic project structures for testing."""
    
    def __init__(self):
        self.code_generator = CodeSampleGenerator()
    
    def generate_python_project(
        self,
        name: str,
        size: str = "medium",
        with_smells: bool = True
    ) -> ProjectStructure:
        """Generate a Python project structure."""
        
        files = {}
        directories = ["src", "tests", "docs", "scripts"]
        
        # Main module files
        if size == "small":
            file_count = 3
        elif size == "medium":
            file_count = 8
        elif size == "large":
            file_count = 15
        else:  # xlarge
            file_count = 25
        
        # Generate main source files
        for i in range(file_count):
            complexity = self._choose_complexity(i, file_count)
            sample = self.code_generator.generate_code_sample(
                Language.PYTHON,
                complexity,
                with_smells and (i % 3 == 0)  # Some files have smells
            )
            files[f"src/{sample.file_name}"] = sample.content
        
        # Generate test files
        test_count = max(2, file_count // 3)
        for i in range(test_count):
            files[f"tests/test_{i+1}.py"] = self._generate_test_file(f"module_{i+1}")
        
        # Configuration files
        config_files = {
            "requirements.txt": self._generate_requirements(),
            "setup.py": self._generate_setup_py(name),
            "README.md": self._generate_readme(name),
            "pyproject.toml": self._generate_pyproject_toml(name)
        }
        
        dependencies = [
            "requests>=2.25.0",
            "pytest>=6.0.0",
            "black>=21.0.0",
            "flake8>=3.8.0"
        ]
        
        return ProjectStructure(
            name=name,
            language=Language.PYTHON,
            files=files,
            directories=directories,
            config_files=config_files,
            dependencies=dependencies
        )
    
    def generate_javascript_project(
        self,
        name: str,
        size: str = "medium",
        with_smells: bool = True
    ) -> ProjectStructure:
        """Generate a JavaScript project structure."""
        
        files = {}
        directories = ["src", "test", "docs", "scripts"]
        
        # Determine file count based on size
        if size == "small":
            file_count = 4
        elif size == "medium":
            file_count = 10
        elif size == "large":
            file_count = 18
        else:  # xlarge
            file_count = 30
        
        # Generate main source files
        for i in range(file_count):
            complexity = self._choose_complexity(i, file_count)
            sample = self.code_generator.generate_code_sample(
                Language.JAVASCRIPT,
                complexity,
                with_smells and (i % 4 == 0)  # Some files have smells
            )
            files[f"src/{sample.file_name}"] = sample.content
        
        # Generate test files
        test_count = max(2, file_count // 4)
        for i in range(test_count):
            files[f"test/{i+1}.test.js"] = self._generate_js_test_file(f"module{i+1}")
        
        # Configuration files
        config_files = {
            "package.json": self._generate_package_json(name),
            "README.md": self._generate_readme(name),
            ".eslintrc.json": self._generate_eslint_config(),
            "jest.config.js": self._generate_jest_config()
        }
        
        dependencies = [
            "lodash@^4.17.21",
            "axios@^0.24.0",
            "jest@^27.0.0",
            "eslint@^8.0.0"
        ]
        
        return ProjectStructure(
            name=name,
            language=Language.JAVASCRIPT,
            files=files,
            directories=directories,
            config_files=config_files,
            dependencies=dependencies
        )
    
    def generate_mixed_project(
        self,
        name: str,
        size: str = "medium"
    ) -> ProjectStructure:
        """Generate a mixed-language project structure."""
        
        python_project = self.generate_python_project(f"{name}_py", size)
        js_project = self.generate_javascript_project(f"{name}_js", size)
        
        # Combine files
        files = {}
        files.update(python_project.files)
        files.update(js_project.files)
        
        # Combine directories
        directories = list(set(python_project.directories + js_project.directories))
        directories.extend(["frontend", "backend", "shared"])
        
        # Combine config files
        config_files = {}
        config_files.update(python_project.config_files)
        config_files.update(js_project.config_files)
        config_files["docker-compose.yml"] = self._generate_docker_compose()
        
        # Combine dependencies
        dependencies = python_project.dependencies + js_project.dependencies
        
        return ProjectStructure(
            name=name,
            language=Language.PYTHON,  # Primary language
            files=files,
            directories=directories,
            config_files=config_files,
            dependencies=dependencies
        )
    
    def _choose_complexity(self, index: int, total: int) -> CodeComplexity:
        """Choose complexity based on file position."""
        ratio = index / total
        if ratio < 0.4:
            return CodeComplexity.SIMPLE
        elif ratio < 0.7:
            return CodeComplexity.MEDIUM
        elif ratio < 0.9:
            return CodeComplexity.COMPLEX
        else:
            return CodeComplexity.VERY_COMPLEX
    
    def _generate_test_file(self, module_name: str) -> str:
        """Generate a Python test file."""
        return f'''
"""Tests for {module_name}."""

import pytest
from src.{module_name} import *


class Test{module_name.title()}:
    """Test class for {module_name}."""
    
    def test_basic_functionality(self):
        """Test basic functionality."""
        # TODO: Implement test
        assert True
    
    def test_edge_cases(self):
        """Test edge cases."""
        # TODO: Implement test
        assert True
    
    def test_error_handling(self):
        """Test error handling."""
        # TODO: Implement test
        assert True
'''
    
    def _generate_js_test_file(self, module_name: str) -> str:
        """Generate a JavaScript test file."""
        return f'''
/**
 * Tests for {module_name}
 */

const {module_name} = require('../src/{module_name}');

describe('{module_name}', () => {{
    test('should work correctly', () => {{
        // TODO: Implement test
        expect(true).toBe(true);
    }});
    
    test('should handle edge cases', () => {{
        // TODO: Implement test
        expect(true).toBe(true);
    }});
    
    test('should handle errors', () => {{
        // TODO: Implement test
        expect(true).toBe(true);
    }});
}});
'''
    
    def _generate_requirements(self) -> str:
        """Generate requirements.txt content."""
        return '''
requests>=2.25.0
pytest>=6.0.0
black>=21.0.0
flake8>=3.8.0
mypy>=0.812
coverage>=5.5
psutil>=5.8.0
'''
    
    def _generate_setup_py(self, name: str) -> str:
        """Generate setup.py content."""
        return f'''
from setuptools import setup, find_packages

setup(
    name="{name}",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests>=2.25.0",
        "psutil>=5.8.0",
    ],
    author="Test Author",
    author_email="test@example.com",
    description="A test project for {name}",
    python_requires=">=3.7",
)
'''
    
    def _generate_readme(self, name: str) -> str:
        """Generate README.md content."""
        return f'''
# {name}

A test project for comprehensive testing.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from src import main
main.run()
```

## Testing

```bash
pytest
```
'''
    
    def _generate_pyproject_toml(self, name: str) -> str:
        """Generate pyproject.toml content."""
        return f'''
[build-system]
requires = ["setuptools>=45", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "{name}"
version = "0.1.0"
description = "A test project"
requires-python = ">=3.7"

[tool.black]
line-length = 88
target-version = ['py37']

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = "test_*.py"
'''
    
    def _generate_package_json(self, name: str) -> str:
        """Generate package.json content."""
        return f'''
{{
  "name": "{name}",
  "version": "1.0.0",
  "description": "A test JavaScript project",
  "main": "src/index.js",
  "scripts": {{
    "test": "jest",
    "lint": "eslint src/",
    "start": "node src/index.js"
  }},
  "dependencies": {{
    "lodash": "^4.17.21",
    "axios": "^0.24.0"
  }},
  "devDependencies": {{
    "jest": "^27.0.0",
    "eslint": "^8.0.0"
  }}
}}
'''
    
    def _generate_eslint_config(self) -> str:
        """Generate .eslintrc.json content."""
        return '''
{
  "env": {
    "browser": true,
    "es2021": true,
    "node": true,
    "jest": true
  },
  "extends": "eslint:recommended",
  "parserOptions": {
    "ecmaVersion": 12,
    "sourceType": "module"
  },
  "rules": {
    "indent": ["error", 2],
    "linebreak-style": ["error", "unix"],
    "quotes": ["error", "single"],
    "semi": ["error", "always"]
  }
}
'''
    
    def _generate_jest_config(self) -> str:
        """Generate jest.config.js content."""
        return '''
module.exports = {
  testEnvironment: 'node',
  collectCoverage: true,
  coverageDirectory: 'coverage',
  coverageReporters: ['text', 'lcov', 'html'],
  testMatch: ['**/test/**/*.test.js'],
  verbose: true
};
'''
    
    def _generate_docker_compose(self) -> str:
        """Generate docker-compose.yml content."""
        return '''
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - NODE_ENV=development
    volumes:
      - .:/app
      - /app/node_modules
  
  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "3000:3000"
    volumes:
      - ./frontend:/app
      - /app/node_modules
'''


class TestDataManager:
    """Manages test data generation and persistence."""
    
    def __init__(self, base_path: Path):
        self.base_path = Path(base_path)
        self.code_generator = CodeSampleGenerator()
        self.project_generator = ProjectStructureGenerator()
    
    def create_test_project(
        self,
        name: str,
        language: Language,
        size: str = "medium",
        with_smells: bool = True
    ) -> Path:
        """Create a complete test project on disk."""
        
        project_path = self.base_path / name
        project_path.mkdir(parents=True, exist_ok=True)
        
        if language == Language.PYTHON:
            project = self.project_generator.generate_python_project(name, size, with_smells)
        elif language == Language.JAVASCRIPT:
            project = self.project_generator.generate_javascript_project(name, size, with_smells)
        else:
            project = self.project_generator.generate_mixed_project(name, size)
        
        # Create directories
        for directory in project.directories:
            (project_path / directory).mkdir(parents=True, exist_ok=True)
        
        # Create files
        for file_path, content in project.files.items():
            full_path = project_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content)
        
        # Create config files
        for file_path, content in project.config_files.items():
            full_path = project_path / file_path
            full_path.write_text(content)
        
        return project_path
    
    def generate_test_dataset(
        self,
        output_path: Path,
        samples_per_language: int = 50
    ) -> Dict[str, Any]:
        """Generate a comprehensive test dataset."""
        
        dataset = {
            "metadata": {
                "generated_at": str(Path.cwd()),
                "samples_per_language": samples_per_language,
                "languages": [lang.value for lang in [Language.PYTHON, Language.JAVASCRIPT]]
            },
            "samples": {
                "python": [],
                "javascript": []
            },
            "projects": {
                "python": [],
                "javascript": [],
                "mixed": []
            }
        }
        
        # Generate code samples
        for language in [Language.PYTHON, Language.JAVASCRIPT]:
            samples = self.code_generator.generate_multiple_samples(
                samples_per_language, language
            )
            
            for sample in samples:
                dataset["samples"][language.value].append({
                    "file_name": sample.file_name,
                    "complexity": sample.complexity.value,
                    "has_code_smells": sample.has_code_smells,
                    "expected_smells": sample.expected_smells,
                    "description": sample.description,
                    "content": sample.content
                })
        
        # Generate project structures
        for size in ["small", "medium", "large"]:
            for language in [Language.PYTHON, Language.JAVASCRIPT]:
                project = self.project_generator.generate_python_project(
                    f"test_{language.value}_{size}", size
                ) if language == Language.PYTHON else self.project_generator.generate_javascript_project(
                    f"test_{language.value}_{size}", size
                )
                
                dataset["projects"][language.value].append({
                    "name": project.name,
                    "size": size,
                    "file_count": len(project.files),
                    "directories": project.directories,
                    "dependencies": project.dependencies
                })
            
            # Mixed project
            mixed_project = self.project_generator.generate_mixed_project(
                f"test_mixed_{size}", size
            )
            dataset["projects"]["mixed"].append({
                "name": mixed_project.name,
                "size": size,
                "file_count": len(mixed_project.files),
                "directories": mixed_project.directories,
                "dependencies": mixed_project.dependencies
            })
        
        # Save dataset
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(dataset, f, indent=2)
        
        return dataset
    
    def cleanup_test_data(self):
        """Clean up generated test data."""
        import shutil
        if self.base_path.exists():
            shutil.rmtree(self.base_path)


if __name__ == "__main__":
    # Example usage
    generator = CodeSampleGenerator()
    
    # Generate a Python sample with code smells
    python_sample = generator.generate_code_sample(
        Language.PYTHON,
        CodeComplexity.COMPLEX,
        with_smells=True
    )
    
    print(f"Generated {python_sample.file_name}:")
    print(f"Complexity: {python_sample.complexity.value}")
    print(f"Has smells: {python_sample.has_code_smells}")
    print(f"Expected smells: {python_sample.expected_smells}")
    print("\nContent:")
    print(python_sample.content[:500] + "...")