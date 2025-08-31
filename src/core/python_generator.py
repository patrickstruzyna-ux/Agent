"""Python Application Generator.

This module provides functionality to generate Python applications
with different frameworks and templates.
"""

from typing import Dict, List, Optional
import os
from pathlib import Path
from .interfaces import ICodeGenerator, CodeGenerationRequest, CodeGenerationResult, ProjectType


class PythonApplicationGenerator(ICodeGenerator):
    """Generator for Python applications with various frameworks."""
    
    def __init__(self):
        """Initialize the Python application generator."""
        self.supported_frameworks = [
            'flask', 'django', 'fastapi', 'click', 'tkinter', 
            'pygame', 'kivy', 'streamlit', 'dash', 'jupyter'
        ]
        self.framework_info = {
            'flask': {
                'name': 'Flask',
                'description': 'Lightweight WSGI web application framework',
                'dependencies': ['Flask', 'Flask-SQLAlchemy', 'Werkzeug'],
                'project_type': 'web_app'
            },
            'fastapi': {
                'name': 'FastAPI',
                'description': 'Modern, fast web framework for building APIs',
                'dependencies': ['fastapi', 'uvicorn', 'pydantic'],
                'project_type': 'api'
            },
            'click': {
                'name': 'Click',
                'description': 'Command line interface creation toolkit',
                'dependencies': ['click', 'rich', 'typer'],
                'project_type': 'cli_app'
            },
            'django': {
                'name': 'Django',
                'description': 'High-level Python web framework',
                'dependencies': ['Django', 'djangorestframework', 'django-cors-headers'],
                'project_type': 'web_app'
            },
            'tkinter': {
                'name': 'Tkinter',
                'description': 'Standard GUI library for Python',
                'dependencies': [],
                'project_type': 'desktop_app'
            },
            'streamlit': {
                'name': 'Streamlit',
                'description': 'Framework for building data apps',
                'dependencies': ['streamlit', 'pandas', 'numpy'],
                'project_type': 'web_app'
            },
            'jupyter': {
                'name': 'Jupyter',
                'description': 'Interactive computing environment',
                'dependencies': ['jupyter', 'pandas', 'numpy', 'matplotlib'],
                'project_type': 'data_science'
            }
        }
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported programming languages."""
        return ['python']
    
    def get_supported_project_types(self) -> List[str]:
        """Get list of supported project types."""
        return ['web_app', 'api', 'cli_app', 'desktop_app', 'data_science', 'library']
    
    def list_supported_frameworks(self) -> List[str]:
        """Get list of supported frameworks."""
        return self.supported_frameworks
    
    def get_framework_info(self, framework: str) -> Dict:
        """Get information about a specific framework."""
        return self.framework_info.get(framework, {
            'name': framework.title(),
            'description': f'{framework} framework',
            'dependencies': [],
            'project_type': 'library'
        })
    
    def get_project_structure(self, framework: str) -> List[str]:
        """Get the project structure for a framework."""
        structures = {
            'flask': ['app.py', 'requirements.txt', 'README.md', 'templates/', 'static/', 'tests/'],
            'fastapi': ['main.py', 'requirements.txt', 'README.md', 'app/', 'tests/', 'docs/'],
            'click': ['main.py', 'setup.py', 'requirements.txt', 'README.md', 'tests/'],
            'django': ['manage.py', 'requirements.txt', 'README.md', 'project/', 'apps/', 'static/', 'templates/'],
            'tkinter': ['main.py', 'requirements.txt', 'README.md', 'gui/', 'assets/', 'tests/'],
            'streamlit': ['app.py', 'requirements.txt', 'README.md', 'pages/', 'data/', 'tests/'],
            'jupyter': ['notebook.ipynb', 'requirements.txt', 'README.md', 'data/', 'notebooks/', 'src/']
        }
        return structures.get(framework, ['main.py', 'requirements.txt', 'README.md'])
    
    def _detect_framework(self, prompt: str) -> str:
        """Detect the most appropriate framework based on the prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection patterns
        patterns = {
            'fastapi': ['fastapi', 'api', 'rest', 'endpoint'],
            'flask': ['flask', 'web app', 'website'],
            'django': ['django', 'cms', 'admin'],
            'click': ['cli', 'command line', 'terminal'],
            'tkinter': ['gui', 'desktop', 'window'],
            'streamlit': ['dashboard', 'data app', 'visualization'],
            'jupyter': ['notebook', 'data science', 'analysis', 'research']
        }
        
        for framework, keywords in patterns.items():
            if any(keyword in prompt_lower for keyword in keywords):
                return framework
        
        return 'flask'  # Default framework
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate Python application code based on the request."""
        try:
            # Detect framework from prompt
            framework = self._detect_framework(request.prompt)
            
            # Extract project name from prompt or use default
            project_name = self._extract_project_name(request.prompt) or 'MyApp'
            
            # Generate based on detected framework
            if framework == 'flask':
                files = self.generate_flask_app(project_name, 'app')
                message = f"Successfully generated Flask application: {project_name}"
            elif framework == 'fastapi':
                files = self.generate_fastapi_app(project_name, 'api')
                message = f"Successfully generated FastAPI application: {project_name}"
            elif framework == 'click':
                files = self.generate_click_cli(project_name, 'cli')
                message = f"Successfully generated Click CLI application: {project_name}"
            elif framework == 'streamlit':
                files = self.generate_streamlit_app(project_name, 'app')
                message = f"Successfully generated Streamlit application: {project_name}"
            elif framework == 'django':
                files = self.generate_django_app(project_name, 'app')
                message = f"Successfully generated Django application: {project_name}"
            elif framework == 'tkinter':
                files = self.generate_tkinter_app(project_name, 'app')
                message = f"Successfully generated Tkinter application: {project_name}"
            elif framework == 'jupyter':
                files = self.generate_jupyter_project(project_name, 'notebook')
                message = f"Successfully generated Jupyter project: {project_name}"
            else:
                # Default to Flask
                files = self.generate_flask_app(project_name, 'app')
                message = f"Successfully generated Flask application (default): {project_name}"
                framework = 'flask'
            
            # Write files to output directory if specified
            if hasattr(request, 'output_directory') and request.output_directory:
                self._write_files_to_directory(files, request.output_directory)
            
            return CodeGenerationResult(
                success=True,
                code=message,  # Use message as code description
                files=files,
                metadata={
                    'framework': framework, 
                    'project_name': project_name,
                    'generated_files': list(files.keys()),
                    'framework_used': framework,
                    'message': message
                },
                error_message=None
            )
        except Exception as e:
            return CodeGenerationResult(
                success=False,
                code='',
                files={},
                metadata={},
                error_message=f"Error generating Python application: {str(e)}"
            )
    
    def _extract_project_name(self, prompt: str) -> Optional[str]:
        """Extract project name from prompt."""
        import re
        
        # Look for patterns like "called X", "named Y", "create Z"
        patterns = [
            r'called\s+([\w_-]+)',
            r'named\s+([\w_-]+)',
            r'create\s+([\w_-]+)',
            r'build\s+([\w_-]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, prompt, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _write_files_to_directory(self, files: Dict[str, str], output_dir: str):
        """Write generated files to the specified directory."""
        os.makedirs(output_dir, exist_ok=True)
        
        for file_path, content in files.items():
            full_path = os.path.join(output_dir, file_path)
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
    
    def supports_language(self, language) -> bool:
        """Check if the generator supports the given language."""
        from .interfaces import Language
        return language == Language.PYTHON
    
    def supports_project_type(self, project_type) -> bool:
        """Check if the generator supports the given project type."""
        return project_type in [ProjectType.WEB_APP, ProjectType.PYTHON_APP, ProjectType.DESKTOP_APP]
     
    def generate_flask_app(self, project_name: str, app_name: str) -> Dict[str, str]:
        """Generate a Flask web application.
        
        Args:
            project_name: The name of the project
            app_name: The name of the application
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_flask_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{APP_NAME}}', app_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{app_name}}', app_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def generate_click_cli(self, project_name: str, cli_name: str) -> Dict[str, str]:
        """Generate a Click CLI application.
        
        Args:
            project_name: The name of the project
            cli_name: The name of the CLI
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_click_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{CLI_NAME}}', cli_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{cli_name}}', cli_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def generate_django_app(self, project_name: str, app_name: str) -> Dict[str, str]:
        """Generate a Django application.
        
        Args:
            project_name: The name of the project
            app_name: The name of the application
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_django_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{APP_NAME}}', app_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{app_name}}', app_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def generate_tkinter_app(self, project_name: str, app_name: str) -> Dict[str, str]:
        """Generate a Tkinter GUI application.
        
        Args:
            project_name: The name of the project
            app_name: The name of the application
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_tkinter_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{APP_NAME}}', app_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{app_name}}', app_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def generate_fastapi_app(self, project_name: str, app_name: str) -> Dict[str, str]:
        """Generate a FastAPI application.
        
        Args:
            project_name: The name of the project
            app_name: The name of the application
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_fastapi_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{APP_NAME}}', app_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{app_name}}', app_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def generate_streamlit_app(self, project_name: str, app_name: str) -> Dict[str, str]:
        """Generate a Streamlit application.
        
        Args:
            project_name: The name of the project
            app_name: The name of the application
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_streamlit_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{APP_NAME}}', app_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{app_name}}', app_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def generate_jupyter_project(self, project_name: str, notebook_name: str) -> Dict[str, str]:
        """Generate a Jupyter notebook project.
        
        Args:
            project_name: The name of the project
            notebook_name: The name of the main notebook
            
        Returns:
            Dictionary containing file paths and their contents
        """
        templates = self._get_jupyter_templates()
        files = {}
        
        for file_path, content in templates.items():
            # Replace placeholders
            content = content.replace('{{PROJECT_NAME}}', project_name)
            content = content.replace('{{NOTEBOOK_NAME}}', notebook_name)
            content = content.replace('{{project_name}}', project_name.lower().replace(' ', '_'))
            content = content.replace('{{notebook_name}}', notebook_name.lower().replace(' ', '_'))
            
            files[file_path] = content
        
        return files
    
    def _get_fastapi_templates(self) -> Dict[str, str]:
        """Get FastAPI application templates.
        
        Returns:
            Dictionary containing file paths and their template contents
        """
        return {
            "main.py": '''"""{{PROJECT_NAME}} - FastAPI Application."""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime

app = FastAPI(
    title="{{PROJECT_NAME}}",
    description="A FastAPI application for managing items",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with database in production)
items_db = []
next_id = 1

# Pydantic models
class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: Optional[float] = None

class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None

class Item(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: Optional[float] = None
    created_at: datetime

# Routes
@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Welcome to {{PROJECT_NAME}} API"}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

@app.get("/items", response_model=List[Item])
async def get_items():
    """Get all items."""
    return items_db

@app.post("/items", response_model=Item)
async def create_item(item: ItemCreate):
    """Create a new item."""
    global next_id
    
    new_item = Item(
        id=next_id,
        name=item.name,
        description=item.description,
        price=item.price,
        created_at=datetime.now()
    )
    
    items_db.append(new_item)
    next_id += 1
    
    return new_item

@app.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int):
    """Get a specific item."""
    item = next((item for item in items_db if item.id == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item_update: ItemUpdate):
    """Update an item."""
    item = next((item for item in items_db if item.id == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    if item_update.name is not None:
        item.name = item_update.name
    if item_update.description is not None:
        item.description = item_update.description
    if item_update.price is not None:
        item.price = item_update.price
    
    return item

@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    """Delete an item."""
    global items_db
    items_db = [item for item in items_db if item.id != item_id]
    return {"message": "Item deleted successfully"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
''',
            "requirements.txt": '''fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
''',
            "README.md": '''# {{PROJECT_NAME}}

A FastAPI application for managing items.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload
```

## API Documentation

Once the server is running, visit:
- Interactive API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## API Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check
- `GET /items` - Get all items
- `POST /items` - Create new item
- `GET /items/{id}` - Get specific item
- `PUT /items/{id}` - Update item
- `DELETE /items/{id}` - Delete item
''',
            "tests/test_main.py": '''"""Tests for the FastAPI application."""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_item():
    """Test creating an item."""
    item_data = {
        "name": "Test Item",
        "description": "Test Description",
        "price": 29.99
    }
    response = client.post("/items", json=item_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Item"
    assert data["price"] == 29.99

def test_get_items():
    """Test getting all items."""
    response = client.get("/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
'''
        }
    
    def _get_streamlit_templates(self) -> Dict[str, str]:
        """Get Streamlit application templates.
        
        Returns:
            Dictionary containing file paths and their template contents
        """
        return {
            "app.py": '''"""{{PROJECT_NAME}} - Streamlit Application."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="{{PROJECT_NAME}}",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "items" not in st.session_state:
    st.session_state.items = []
if "next_id" not in st.session_state:
    st.session_state.next_id = 1

def add_item(name, description, value):
    """Add a new item to the session state."""
    item = {
        "id": st.session_state.next_id,
        "name": name,
        "description": description,
        "value": value,
        "created_at": datetime.now()
    }
    st.session_state.items.append(item)
    st.session_state.next_id += 1

def main():
    """Main application function."""
    st.title("{{PROJECT_NAME}}")
    st.markdown("A Streamlit application for data visualization and management.")
    
    # Sidebar
    with st.sidebar:
        st.header("Add New Item")
        
        with st.form("add_item_form"):
            name = st.text_input("Name")
            description = st.text_area("Description")
            value = st.number_input("Value", min_value=0.0, step=0.01)
            
            if st.form_submit_button("Add Item"):
                if name:
                    add_item(name, description, value)
                    st.success(f"Added: {name}")
                else:
                    st.error("Name is required")
    
    # Main content
    if st.session_state.items:
        # Convert to DataFrame
        df = pd.DataFrame(st.session_state.items)
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Items", len(df))
        with col2:
            st.metric("Total Value", f"${df['value'].sum():.2f}")
        with col3:
            st.metric("Average Value", f"${df['value'].mean():.2f}")
        with col4:
            st.metric("Max Value", f"${df['value'].max():.2f}")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Value Distribution")
            fig = px.histogram(df, x="value", nbins=10, title="Value Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Items Over Time")
            df_time = df.copy()
            df_time["date"] = pd.to_datetime(df_time["created_at"]).dt.date
            daily_counts = df_time.groupby("date").size().reset_index(name="count")
            fig = px.line(daily_counts, x="date", y="count", title="Items Created Over Time")
            st.plotly_chart(fig, use_container_width=True)
        
        # Data table
        st.subheader("Items Data")
        st.dataframe(df, use_container_width=True)
        
        # Download button
        csv = df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="items_data.csv",
            mime="text/csv"
        )
    else:
        st.info("No items yet. Add some items using the sidebar!")
        
        # Sample data button
        if st.button("Load Sample Data"):
            sample_items = [
                {"name": "Item 1", "description": "First sample item", "value": 25.50},
                {"name": "Item 2", "description": "Second sample item", "value": 45.75},
                {"name": "Item 3", "description": "Third sample item", "value": 15.25},
            ]
            for item in sample_items:
                add_item(item["name"], item["description"], item["value"])
            st.rerun()

if __name__ == "__main__":
    main()
''',
            "requirements.txt": '''streamlit==1.28.1
pandas==2.1.3
numpy==1.25.2
plotly==5.17.0
''',
            "README.md": '''# {{PROJECT_NAME}}

A Streamlit application for data visualization and management.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

## Features

- Add and manage items
- Interactive data visualization
- Real-time metrics
- Data export functionality
- Responsive design

## Usage

1. Use the sidebar to add new items
2. View metrics and charts in the main area
3. Download data as CSV when needed
'''
        }
    
    def _get_django_templates(self) -> Dict[str, str]:
        """Get Django application templates."""
        templates = {
            'manage.py': '''#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys

if __name__ == '__main__':
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{{project_name}}.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''',
            '{{project_name}}/settings.py': '''from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-change-this-in-production'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    '{{app_name}}',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = '{{project_name}}.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = '{{project_name}}.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
''',
            '{{project_name}}/urls.py': '''from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('{{app_name}}.urls')),
]
''',
            '{{project_name}}/__init__.py': '',
            '{{project_name}}/wsgi.py': '''import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{{project_name}}.settings')
application = get_wsgi_application()
''',
            '{{app_name}}/models.py': '''from django.db import models
from django.utils import timezone

class Item(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['-created_at']
''',
            '{{app_name}}/views.py': '''from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.generic import ListView
from .models import Item
import json

class ItemListView(ListView):
    model = Item
    template_name = 'items/list.html'
    context_object_name = 'items'
    paginate_by = 10

def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    return render(request, 'items/detail.html', {'item': item})

@csrf_exempt
def api_items(request):
    if request.method == 'GET':
        items = Item.objects.all()
        data = [{
            'id': item.id,
            'name': item.name,
            'description': item.description,
            'created_at': item.created_at.isoformat()
        } for item in items]
        return JsonResponse({'items': data})
    
    elif request.method == 'POST':
        data = json.loads(request.body)
        item = Item.objects.create(
            name=data.get('name', ''),
            description=data.get('description', '')
        )
        return JsonResponse({
            'id': item.id,
            'name': item.name,
            'description': item.description,
            'created_at': item.created_at.isoformat()
        })
''',
            '{{app_name}}/urls.py': '''from django.urls import path
from . import views

app_name = '{{app_name}}'

urlpatterns = [
    path('', views.ItemListView.as_view(), name='item_list'),
    path('item/<int:pk>/', views.item_detail, name='item_detail'),
    path('api/items/', views.api_items, name='api_items'),
]
''',
            '{{app_name}}/__init__.py': '',
            '{{app_name}}/admin.py': '''from django.contrib import admin
from .models import Item

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
''',
            '{{app_name}}/apps.py': '''from django.apps import AppConfig

class {{app_name|title}}Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = '{{app_name}}'
''',
            'requirements.txt': '''Django>=4.2.0
django-cors-headers>=4.0.0
''',
            'README.md': '''# {{PROJECT_NAME}}

A Django web application for managing items.

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

4. Create superuser:
```bash
python manage.py createsuperuser
```

5. Run development server:
```bash
python manage.py runserver
```

## Features

- Item management with CRUD operations
- Admin interface
- REST API endpoints
- SQLite database

## API Endpoints

- `GET /api/items/` - List all items
- `POST /api/items/` - Create new item
'''
        }
        return templates
    
    def _get_tkinter_templates(self) -> Dict[str, str]:
        """Get Tkinter GUI application templates."""
        templates = {
            'main.py': '''import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import datetime

class {{PROJECT_NAME}}App:
    def __init__(self, root):
        self.root = root
        self.root.title("{{PROJECT_NAME}}")
        self.root.geometry("800x600")
        
        # Data file
        self.data_file = "{{project_name}}_data.json"
        self.items = self.load_data()
        
        self.setup_ui()
        self.refresh_list()
    
    def setup_ui(self):
        """Setup the user interface."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="{{PROJECT_NAME}}", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Button(buttons_frame, text="Add Item", command=self.add_item).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Edit Item", command=self.edit_item).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Delete Item", command=self.delete_item).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Refresh", command=self.refresh_list).pack(side=tk.LEFT, padx=(0, 5))
        
        # Items list
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Treeview for items
        columns = ('ID', 'Name', 'Description', 'Created')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Description', text='Description')
        self.tree.heading('Created', text='Created')
        
        # Configure column widths
        self.tree.column('ID', width=50)
        self.tree.column('Name', width=200)
        self.tree.column('Description', width=300)
        self.tree.column('Created', width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
    
    def load_data(self):
        """Load data from JSON file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    return data.get('items', [])
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load data: {str(e)}")
        return []
    
    def save_data(self):
        """Save data to JSON file."""
        try:
            data = {'items': self.items}
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
            self.status_var.set("Data saved successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save data: {str(e)}")
    
    def refresh_list(self):
        """Refresh the items list."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add items to tree
        for item in self.items:
            self.tree.insert('', tk.END, values=(
                item.get('id', ''),
                item.get('name', ''),
                item.get('description', ''),
                item.get('created_at', '')
            ))
        
        self.status_var.set(f"Loaded {len(self.items)} items")
    
    def add_item(self):
        """Add a new item."""
        dialog = ItemDialog(self.root, "Add Item")
        if dialog.result:
            new_id = max([item.get('id', 0) for item in self.items], default=0) + 1
            new_item = {
                'id': new_id,
                'name': dialog.result['name'],
                'description': dialog.result['description'],
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            self.items.append(new_item)
            self.save_data()
            self.refresh_list()
    
    def edit_item(self):
        """Edit selected item."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an item to edit")
            return
        
        item_values = self.tree.item(selection[0])['values']
        item_id = item_values[0]
        
        # Find the item
        item = next((item for item in self.items if item['id'] == item_id), None)
        if not item:
            messagebox.showerror("Error", "Item not found")
            return
        
        dialog = ItemDialog(self.root, "Edit Item", item)
        if dialog.result:
            item['name'] = dialog.result['name']
            item['description'] = dialog.result['description']
            self.save_data()
            self.refresh_list()
    
    def delete_item(self):
        """Delete selected item."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an item to delete")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this item?"):
            item_values = self.tree.item(selection[0])['values']
            item_id = item_values[0]
            
            self.items = [item for item in self.items if item['id'] != item_id]
            self.save_data()
            self.refresh_list()

class ItemDialog:
    def __init__(self, parent, title, item=None):
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # Create form
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Name field
        ttk.Label(main_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.name_var = tk.StringVar(value=item.get('name', '') if item else '')
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=40)
        name_entry.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Description field
        ttk.Label(main_frame, text="Description:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        self.description_text = tk.Text(main_frame, height=8, width=40)
        self.description_text.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        if item:
            self.description_text.insert('1.0', item.get('description', ''))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, sticky=(tk.W, tk.E))
        
        ttk.Button(button_frame, text="OK", command=self.ok_clicked).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=self.cancel_clicked).pack(side=tk.RIGHT)
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Focus on name entry
        name_entry.focus()
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def ok_clicked(self):
        name = self.name_var.get().strip()
        description = self.description_text.get('1.0', tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Name is required")
            return
        
        self.result = {
            'name': name,
            'description': description
        }
        self.dialog.destroy()
    
    def cancel_clicked(self):
        self.dialog.destroy()

def main():
    root = tk.Tk()
    app = {{PROJECT_NAME}}App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
''',
            'requirements.txt': '''# No external dependencies required for basic Tkinter
# Optional: for enhanced functionality
# pillow>=9.0.0  # For image handling
# matplotlib>=3.5.0  # For plotting
''',
            'README.md': '''# {{PROJECT_NAME}}

A Tkinter GUI application for managing items.

## Features

- Add, edit, and delete items
- Persistent data storage (JSON)
- User-friendly interface
- Search and filter capabilities

## Setup

1. Ensure Python 3.6+ is installed
2. Run the application:
```bash
python main.py
```

## Usage

- **Add Item**: Click "Add Item" button to create a new item
- **Edit Item**: Select an item and click "Edit Item"
- **Delete Item**: Select an item and click "Delete Item"
- **Refresh**: Click "Refresh" to reload the data

## Data Storage

Data is stored in `{{project_name}}_data.json` in the same directory as the application.

## Requirements

- Python 3.6+
- Tkinter (included with Python)
'''
        }
        return templates
    
    def _get_jupyter_templates(self) -> Dict[str, str]:
        """Get Jupyter notebook project templates.
        
        Returns:
            Dictionary containing file paths and their template contents
        """
        return {
            "{{notebook_name}}.ipynb": '''{
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# {{PROJECT_NAME}}\\n",
    "\\n",
    "A Jupyter notebook for data analysis and exploration.\\n",
    "\\n",
    "## Overview\\n",
    "\\n",
    "This notebook provides a starting point for data science projects."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Import required libraries\\n",
    "import pandas as pd\\n",
    "import numpy as np\\n",
    "import matplotlib.pyplot as plt\\n",
    "import seaborn as sns\\n",
    "from datetime import datetime\\n",
    "\\n",
    "# Set up plotting\\n",
    "plt.style.use('seaborn-v0_8')\\n",
    "sns.set_palette('husl')\\n",
    "%matplotlib inline"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Data Loading\\n",
    "\\n",
    "Load and examine the dataset."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Create sample data\\n",
    "np.random.seed(42)\\n",
    "data = {\\n",
    "    'date': pd.date_range('2023-01-01', periods=100, freq='D'),\\n",
    "    'value': np.random.randn(100).cumsum() + 100,\\n",
    "    'category': np.random.choice(['A', 'B', 'C'], 100),\\n",
    "    'amount': np.random.uniform(10, 100, 100)\\n",
    "}\\n",
    "\\n",
    "df = pd.DataFrame(data)\\n",
    "print(f'Dataset shape: {df.shape}')\\n",
    "df.head()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Data Exploration\\n",
    "\\n",
    "Explore the dataset structure and basic statistics."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Basic information\\n",
    "print('Dataset Info:')\\n",
    "df.info()\\n",
    "print('\\nBasic Statistics:')\\n",
    "df.describe()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Data Visualization\\n",
    "\\n",
    "Create visualizations to understand the data."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Create visualizations\\n",
    "fig, axes = plt.subplots(2, 2, figsize=(15, 10))\\n",
    "\\n",
    "# Time series plot\\n",
    "axes[0, 0].plot(df['date'], df['value'])\\n",
    "axes[0, 0].set_title('Value Over Time')\\n",
    "axes[0, 0].set_xlabel('Date')\\n",
    "axes[0, 0].set_ylabel('Value')\\n",
    "\\n",
    "# Category distribution\\n",
    "df['category'].value_counts().plot(kind='bar', ax=axes[0, 1])\\n",
    "axes[0, 1].set_title('Category Distribution')\\n",
    "axes[0, 1].set_xlabel('Category')\\n",
    "axes[0, 1].set_ylabel('Count')\\n",
    "\\n",
    "# Amount histogram\\n",
    "axes[1, 0].hist(df['amount'], bins=20, alpha=0.7)\\n",
    "axes[1, 0].set_title('Amount Distribution')\\n",
    "axes[1, 0].set_xlabel('Amount')\\n",
    "axes[1, 0].set_ylabel('Frequency')\\n",
    "\\n",
    "# Scatter plot\\n",
    "for cat in df['category'].unique():\\n",
    "    mask = df['category'] == cat\\n",
    "    axes[1, 1].scatter(df[mask]['value'], df[mask]['amount'], label=cat, alpha=0.7)\\n",
    "axes[1, 1].set_title('Value vs Amount by Category')\\n",
    "axes[1, 1].set_xlabel('Value')\\n",
    "axes[1, 1].set_ylabel('Amount')\\n",
    "axes[1, 1].legend()\\n",
    "\\n",
    "plt.tight_layout()\\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Analysis\\n",
    "\\n",
    "Perform data analysis and derive insights."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Group by category and analyze\\n",
    "category_stats = df.groupby('category').agg({\\n",
    "    'value': ['mean', 'std', 'min', 'max'],\\n",
    "    'amount': ['mean', 'std', 'sum']\\n",
    "})\\n",
    "\\n",
    "print('Statistics by Category:')\\n",
    "category_stats"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## Conclusions\\n",
    "\\n",
    "Summarize findings and next steps."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Summary\\n",
    "print('Analysis Summary:')\\n",
    "print(f'- Total records: {len(df)}')\\n",
    "print(f'- Date range: {df[\"date\"].min()} to {df[\"date\"].max()}')\\n",
    "print(f'- Categories: {df[\"category\"].nunique()}')\\n",
    "print(f'- Average value: {df[\"value\"].mean():.2f}')\\n",
    "print(f'- Total amount: {df[\"amount\"].sum():.2f}')"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.9.0"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}''',
            "requirements.txt": '''jupyter==1.0.0
pandas==2.1.3
numpy==1.25.2
matplotlib==3.8.2
seaborn==0.13.0
scipy==1.11.4
scikit-learn==1.3.2
''',
            "README.md": '''# {{PROJECT_NAME}}

A Jupyter notebook project for data analysis and exploration.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start Jupyter:
```bash
jupyter notebook
```

3. Open `{{notebook_name}}.ipynb` in your browser

## Features

- Data loading and exploration
- Statistical analysis
- Data visualization
- Interactive computing environment

## Project Structure

- `{{notebook_name}}.ipynb` - Main analysis notebook
- `data/` - Data files directory
- `src/` - Source code modules
- `requirements.txt` - Python dependencies

## Usage

1. Load your data in the "Data Loading" section
2. Explore the dataset structure
3. Create visualizations
4. Perform analysis
5. Document findings and conclusions
''',
            "data/.gitkeep": '''# Keep this directory in git
''',
            "src/__init__.py": '''"""Source code modules for {{PROJECT_NAME}}."""
'''
        }
    
    def _get_flask_templates(self) -> Dict[str, str]:
        """Get Flask application templates.
        
        Returns:
            Dictionary containing file paths and their template contents
        """
        return {
            "app.py": '''"""{{PROJECT_NAME}} - Flask Web Application."""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///{{app_name}}.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class Item(db.Model):
    """Item model."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }

# Routes
@app.route('/')
def index():
    """Home page."""
    items = Item.query.all()
    return render_template('index.html', items=items)

@app.route('/api/items', methods=['GET'])
def get_items():
    """Get all items API."""
    items = Item.query.all()
    return jsonify([item.to_dict() for item in items])

@app.route('/api/items', methods=['POST'])
def create_item():
    """Create new item API."""
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': 'Name is required'}), 400
    
    item = Item(
        name=data['name'],
        description=data.get('description', '')
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify(item.to_dict()), 201

@app.route('/api/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Get specific item API."""
    item = Item.query.get_or_404(item_id)
    return jsonify(item.to_dict())

@app.route('/api/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """Update item API."""
    item = Item.query.get_or_404(item_id)
    data = request.get_json()
    
    if 'name' in data:
        item.name = data['name']
    if 'description' in data:
        item.description = data['description']
    
    db.session.commit()
    return jsonify(item.to_dict())

@app.route('/api/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete item API."""
    item = Item.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return '', 204

@app.errorhandler(404)
def not_found(error):
    """404 error handler."""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler."""
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
''',
            "requirements.txt": '''Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Werkzeug==2.3.7
''',
            "requirements-dev.txt": '''pytest==7.4.2
pytest-flask==1.2.0
flake8==6.1.0
black==23.9.1
''',
            ".env": '''SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///{{app_name}}.db
FLASK_ENV=development
FLASK_DEBUG=1
''',
            "README.md": '''# {{PROJECT_NAME}}

A Flask web application for managing items.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
cp .env.example .env
# Edit .env with your values
```

3. Run the application:
```bash
python app.py
```

## API Endpoints

- `GET /api/items` - Get all items
- `POST /api/items` - Create new item
- `GET /api/items/<id>` - Get specific item
- `PUT /api/items/<id>` - Update item
- `DELETE /api/items/<id>` - Delete item

## Development

Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

Run tests:
```bash
pytest
```
''',
            "templates/base.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}{{PROJECT_NAME}}{% endblock %}</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="{{ url_for('index') }}">{{PROJECT_NAME}}</a>
        </div>
    </nav>
    
    <div class="container mt-4">
        {% block content %}{% endblock %}
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    {% block scripts %}{% endblock %}
</body>
</html>
''',
            "templates/index.html": '''{% extends "base.html" %}

{% block content %}
<div class="row">
    <div class="col-md-8">
        <h2>Items</h2>
        <div id="items-list">
            {% for item in items %}
            <div class="card mb-3">
                <div class="card-body">
                    <h5 class="card-title">{{ item.name }}</h5>
                    <p class="card-text">{{ item.description or 'No description' }}</p>
                    <small class="text-muted">Created: {{ item.created_at.strftime('%Y-%m-%d %H:%M') }}</small>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
    
    <div class="col-md-4">
        <h3>Add New Item</h3>
        <form id="item-form">
            <div class="mb-3">
                <label for="name" class="form-label">Name</label>
                <input type="text" class="form-control" id="name" required>
            </div>
            <div class="mb-3">
                <label for="description" class="form-label">Description</label>
                <textarea class="form-control" id="description" rows="3"></textarea>
            </div>
            <button type="submit" class="btn btn-primary">Add Item</button>
        </form>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
document.getElementById('item-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const name = document.getElementById('name').value;
    const description = document.getElementById('description').value;
    
    try {
        const response = await fetch('/api/items', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name, description })
        });
        
        if (response.ok) {
            location.reload();
        } else {
            alert('Error creating item');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
});
</script>
{% endblock %}
''',
            "tests/test_app.py": '''"""Tests for the Flask application."""

import pytest
from app import app, db, Item

@pytest.fixture
def client():
    """Test client fixture."""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

def test_index(client):
    """Test index page."""
    response = client.get('/')
    assert response.status_code == 200

def test_create_item(client):
    """Test creating an item."""
    response = client.post('/api/items', 
                          json={'name': 'Test Item', 'description': 'Test Description'})
    assert response.status_code == 201
    data = response.get_json()
    assert data['name'] == 'Test Item'
    assert data['description'] == 'Test Description'

def test_get_items(client):
    """Test getting all items."""
    # Create test item
    client.post('/api/items', json={'name': 'Test Item'})
    
    response = client.get('/api/items')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]['name'] == 'Test Item'
'''
        }
    
    def _get_click_templates(self) -> Dict[str, str]:
        """Get Click CLI application templates.
        
        Returns:
            Dictionary containing file paths and their template contents
        """
        return {
            "cli.py": '''"""{{PROJECT_NAME}} - Command Line Interface."""

import click
import json
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich import print as rprint

console = Console()

# Data file path
DATA_FILE = Path.home() / '.{{cli_name}}_data.json'

def load_data():
    """Load data from JSON file."""
    if DATA_FILE.exists():
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {'items': [], 'next_id': 1}

def save_data(data):
    """Save data to JSON file."""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

@click.group()
@click.version_option(version='1.0.0')
def cli():
    """{{PROJECT_NAME}} - A command line tool for managing items."""
    pass

@cli.command()
@click.option('--name', '-n', required=True, help='Name of the item')
@click.option('--description', '-d', help='Description of the item')
@click.option('--price', '-p', type=float, help='Price of the item')
def add(name, description, price):
    """Add a new item."""
    data = load_data()
    
    item = {
        'id': data['next_id'],
        'name': name,
        'description': description or '',
        'price': price
    }
    
    data['items'].append(item)
    data['next_id'] += 1
    
    save_data(data)
    rprint(f"[green]✓[/green] Added item: {name}")

@cli.command()
@click.option('--format', '-f', type=click.Choice(['table', 'json']), default='table', help='Output format')
def list(format):
    """List all items."""
    data = load_data()
    items = data['items']
    
    if not items:
        rprint("[yellow]No items found.[/yellow]")
        return
    
    if format == 'json':
        click.echo(json.dumps(items, indent=2))
    else:
        table = Table(title="Items")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Description")
        table.add_column("Price", style="yellow")
        
        for item in items:
            price_str = f"${item['price']:.2f}" if item['price'] is not None else "N/A"
            table.add_row(
                str(item['id']),
                item['name'],
                item['description'] or "N/A",
                price_str
            )
        
        console.print(table)

@cli.command()
@click.argument('item_id', type=int)
def show(item_id):
    """Show details of a specific item."""
    data = load_data()
    item = next((item for item in data['items'] if item['id'] == item_id), None)
    
    if not item:
        rprint(f"[red]✗[/red] Item with ID {item_id} not found.")
        return
    
    rprint(f"[bold]Item {item['id']}[/bold]")
    rprint(f"Name: {item['name']}")
    rprint(f"Description: {item['description'] or 'N/A'}")
    rprint(f"Price: ${item['price']:.2f}" if item['price'] is not None else "Price: N/A")

if __name__ == '__main__':
    cli()
''',
            "setup.py": '''"""Setup script for {{PROJECT_NAME}}."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="{{project_name}}",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A command line tool for managing items",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/{{project_name}}",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.9",
    install_requires=[
        "click>=8.1.7",
        "rich>=13.7.0",
        "typer>=0.9.0",
    ],
    entry_points={
        "console_scripts": [
            "{{project_name}}=cli:cli",
        ],
    },
)
''',
            "requirements.txt": '''click>=8.1.7
rich>=13.7.0
typer>=0.9.0
''',
            "requirements-dev.txt": '''pytest>=7.4.2
flake8>=6.1.0
black>=23.9.1
mypy>=1.5.1
''',
            "README.md": '''# {{PROJECT_NAME}}

A command line tool for managing items.

## Installation

```bash
pip install -e .
```

## Usage

### Add an item
```bash
{{cli_name}} add --name "My Item" --description "Item description" --price 29.99
```

### List all items
```bash
{{cli_name}} list
```

### Show item details
```bash
{{cli_name}} show 1
```

### List items in JSON format
```bash
{{cli_name}} list --format json
```

## Development

Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

Run tests:
```bash
pytest
```

Format code:
```bash
black .
```

Lint code:
```bash
flake8
```
''',
            "tests/test_cli.py": '''"""Tests for the CLI application."""

import pytest
from click.testing import CliRunner
from cli import cli, DATA_FILE
import json
from pathlib import Path

@pytest.fixture
def runner():
    """CLI test runner fixture."""
    return CliRunner()

@pytest.fixture
def temp_data_file(tmp_path, monkeypatch):
    """Temporary data file fixture."""
    temp_file = tmp_path / "test_data.json"
    monkeypatch.setattr("cli.DATA_FILE", temp_file)
    return temp_file

def test_add_item(runner, temp_data_file):
    """Test adding an item."""
    result = runner.invoke(cli, ['add', '--name', 'Test Item', '--description', 'Test Description', '--price', '19.99'])
    assert result.exit_code == 0
    assert "Added item: Test Item" in result.output
    
    # Check data file
    with open(temp_data_file, 'r') as f:
        data = json.load(f)
    assert len(data['items']) == 1
    assert data['items'][0]['name'] == 'Test Item'

def test_list_empty(runner, temp_data_file):
    """Test listing when no items exist."""
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "No items found" in result.output

def test_list_items(runner, temp_data_file):
    """Test listing items."""
    # Add an item first
    runner.invoke(cli, ['add', '--name', 'Test Item'])
    
    result = runner.invoke(cli, ['list'])
    assert result.exit_code == 0
    assert "Test Item" in result.output

def test_show_item(runner, temp_data_file):
    """Test showing item details."""
    # Add an item first
    runner.invoke(cli, ['add', '--name', 'Test Item', '--description', 'Test Description'])
    
    result = runner.invoke(cli, ['show', '1'])
    assert result.exit_code == 0
    assert "Test Item" in result.output
    assert "Test Description" in result.output

def test_show_nonexistent_item(runner, temp_data_file):
    """Test showing non-existent item."""
    result = runner.invoke(cli, ['show', '999'])
    assert result.exit_code == 0
    assert "not found" in result.output
'''
        }


if __name__ == "__main__":
    # Example usage
    generator = PythonApplicationGenerator()
    
    # Test Flask app generation
    print("Testing Flask app generation...")
    try:
        flask_files = generator.generate_flask_app("MyFlaskApp", "my_flask_app")
        print(f"Generated {len(flask_files)} Flask files")
    except Exception as e:
        print(f"Error generating Flask app: {e}")
    
    # Test Click CLI generation
    print("\nTesting Click CLI generation...")
    try:
        click_files = generator.generate_click_cli("MyCLI", "my_cli")
        print(f"Generated {len(click_files)} Click CLI files")
    except Exception as e:
        print(f"Error generating Click CLI: {e}")