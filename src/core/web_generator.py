"""Enhanced Web Application Generator for the Agent system."""

import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from pathlib import Path

from .interfaces import ICodeGenerator, CodeGenerationRequest, CodeGenerationResult, Language, ProjectType
from .config import ConfigurationManager


@dataclass
class WebFramework:
    """Web framework configuration."""
    name: str
    language: Language
    dependencies: List[str]
    templates: Dict[str, str]
    build_config: Dict[str, Any]


class WebApplicationGenerator(ICodeGenerator):
    """Specialized generator for web applications."""
    
    def __init__(self, config: Optional[ConfigurationManager] = None):
        self.config = config or ConfigurationManager()
        self.logger = logging.getLogger(__name__)
        self.frameworks = self._initialize_frameworks()
        self.supported_frameworks = {name: framework.name for name, framework in self.frameworks.items()}
    
    def _initialize_frameworks(self) -> Dict[str, WebFramework]:
        """Initialize supported web frameworks."""
        frameworks = {}
        
        # React Framework
        frameworks["react"] = WebFramework(
            name="React",
            language=Language.JAVASCRIPT,
            dependencies=["react", "react-dom", "react-scripts"],
            templates=self._get_react_templates(),
            build_config={
                "bundler": "webpack",
                "dev_server": "react-scripts start",
                "build_command": "react-scripts build"
            }
        )
        
        # Vue.js Framework
        frameworks["vue"] = WebFramework(
            name="Vue.js",
            language=Language.JAVASCRIPT,
            dependencies=["vue", "@vue/cli-service"],
            templates=self._get_vue_templates(),
            build_config={
                "bundler": "webpack",
                "dev_server": "vue-cli-service serve",
                "build_command": "vue-cli-service build"
            }
        )
        
        # Vanilla HTML/CSS/JS
        frameworks["vanilla"] = WebFramework(
            name="Vanilla HTML/CSS/JS",
            language=Language.JAVASCRIPT,
            dependencies=[],
            templates=self._get_vanilla_templates(),
            build_config={
                "bundler": "none",
                "dev_server": "live-server",
                "build_command": "none"
            }
        )
        
        # Express.js Backend
        frameworks["express"] = WebFramework(
            name="Express.js",
            language=Language.JAVASCRIPT,
            dependencies=["express", "cors", "helmet", "morgan"],
            templates=self._get_express_templates(),
            build_config={
                "bundler": "none",
                "dev_server": "nodemon server.js",
                "build_command": "none"
            }
        )
        
        # Flask Backend
        frameworks["flask"] = WebFramework(
            name="Flask",
            language=Language.PYTHON,
            dependencies=["Flask", "Flask-CORS", "python-dotenv"],
            templates=self._get_flask_templates(),
            build_config={
                "bundler": "none",
                "dev_server": "flask run",
                "build_command": "none"
            }
        )
        
        return frameworks
    
    def _get_react_templates(self) -> Dict[str, str]:
        """Get React application templates."""
        return {
            "package.json": '''{
  "name": "react-web-app",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "@testing-library/jest-dom": "^5.16.4",
    "@testing-library/react": "^13.3.0",
    "@testing-library/user-event": "^13.5.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.3.0",
    "react-scripts": "5.0.1",
    "axios": "^0.27.2",
    "web-vitals": "^2.1.4"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "eslintConfig": {
    "extends": [
      "react-app",
      "react-app/jest"
    ]
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  }
}''',
            "public/index.html": '''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" href="%PUBLIC_URL%/favicon.ico" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#000000" />
    <meta name="description" content="React Web Application" />
    <title>React Web App</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>''',
            "src/index.js": '''import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';
import reportWebVitals from './reportWebVitals';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

// If you want to start measuring performance in your app, pass a function
// to log results (for example: reportWebVitals(console.log))
// or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
reportWebVitals();''',
            "src/App.js": '''import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import './App.css';

// Components
function Home() {
  const [count, setCount] = useState(0);
  
  return (
    <div className="page">
      <h1>Welcome to React Web App</h1>
      <p>This is a modern React application with routing and state management.</p>
      <div className="counter">
        <p>Counter: {count}</p>
        <button onClick={() => setCount(count + 1)}>Increment</button>
        <button onClick={() => setCount(count - 1)}>Decrement</button>
        <button onClick={() => setCount(0)}>Reset</button>
      </div>
    </div>
  );
}

function About() {
  return (
    <div className="page">
      <h1>About</h1>
      <p>This React application was generated by the CodeMaster Agent.</p>
      <p>Features included:</p>
      <ul>
        <li>React Router for navigation</li>
        <li>State management with hooks</li>
        <li>Responsive design</li>
        <li>Modern CSS styling</li>
        <li>Component-based architecture</li>
      </ul>
    </div>
  );
}

function Contact() {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: ''
  });
  
  const handleSubmit = (e) => {
    e.preventDefault();
    alert(`Thank you ${formData.name}! Your message has been received.`);
    setFormData({ name: '', email: '', message: '' });
  };
  
  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };
  
  return (
    <div className="page">
      <h1>Contact</h1>
      <form onSubmit={handleSubmit} className="contact-form">
        <div className="form-group">
          <label htmlFor="name">Name:</label>
          <input
            type="text"
            id="name"
            name="name"
            value={formData.name}
            onChange={handleChange}
            required
          />
        </div>
        <div className="form-group">
          <label htmlFor="email">Email:</label>
          <input
            type="email"
            id="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            required
          />
        </div>
        <div className="form-group">
          <label htmlFor="message">Message:</label>
          <textarea
            id="message"
            name="message"
            value={formData.message}
            onChange={handleChange}
            rows="5"
            required
          ></textarea>
        </div>
        <button type="submit">Send Message</button>
      </form>
    </div>
  );
}

function App() {
  return (
    <Router>
      <div className="App">
        <nav className="navbar">
          <div className="nav-brand">
            <Link to="/">React Web App</Link>
          </div>
          <ul className="nav-links">
            <li><Link to="/">Home</Link></li>
            <li><Link to="/about">About</Link></li>
            <li><Link to="/contact">Contact</Link></li>
          </ul>
        </nav>
        
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/about" element={<About />} />
            <Route path="/contact" element={<Contact />} />
          </Routes>
        </main>
        
        <footer className="footer">
          <p>&copy; 2024 React Web App. Generated by CodeMaster Agent.</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;''',
            "src/App.css": '''* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  line-height: 1.6;
  color: #333;
}

.App {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Navigation */
.navbar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.nav-brand a {
  color: white;
  text-decoration: none;
  font-size: 1.5rem;
  font-weight: bold;
}

.nav-links {
  display: flex;
  list-style: none;
  gap: 2rem;
}

.nav-links a {
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.nav-links a:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

/* Main content */
.main-content {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.page {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.page h1 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 2.5rem;
}

.page p {
  margin-bottom: 1rem;
  font-size: 1.1rem;
  line-height: 1.6;
}

.page ul {
  margin-left: 2rem;
  margin-bottom: 1rem;
}

.page li {
  margin-bottom: 0.5rem;
}

/* Counter component */
.counter {
  background: #f8f9fa;
  padding: 2rem;
  border-radius: 8px;
  margin: 2rem 0;
  text-align: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.counter p {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  color: #495057;
}

.counter button {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  margin: 0 0.5rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: transform 0.2s, box-shadow 0.2s;
}

.counter button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

/* Contact form */
.contact-form {
  max-width: 600px;
  margin: 2rem 0;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
  color: #495057;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #667eea;
}

.contact-form button {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 1rem 2rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: transform 0.2s, box-shadow 0.2s;
}

.contact-form button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

/* Footer */
.footer {
  background: #343a40;
  color: white;
  text-align: center;
  padding: 1rem;
  margin-top: auto;
}

/* Responsive design */
@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 1rem;
  }
  
  .nav-links {
    gap: 1rem;
  }
  
  .main-content {
    padding: 1rem;
  }
  
  .page h1 {
    font-size: 2rem;
  }
  
  .counter button {
    display: block;
    width: 100%;
    margin: 0.5rem 0;
  }
}''',
            "src/index.css": '''body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

code {
  font-family: source-code-pro, Menlo, Monaco, Consolas, 'Courier New',
    monospace;
}''',
            "src/reportWebVitals.js": '''const reportWebVitals = onPerfEntry => {
  if (onPerfEntry && onPerfEntry instanceof Function) {
    import('web-vitals').then(({ getCLS, getFID, getFCP, getLCP, getTTFB }) => {
      getCLS(onPerfEntry);
      getFID(onPerfEntry);
      getFCP(onPerfEntry);
      getLCP(onPerfEntry);
      getTTFB(onPerfEntry);
    });
  }
};

export default reportWebVitals;''',
            "README.md": '''# React Web Application

This is a modern React web application generated by the CodeMaster Agent.

## Features

- React 18 with functional components and hooks
- React Router for client-side routing
- Responsive design with modern CSS
- Interactive components with state management
- Contact form with form handling
- Professional styling with gradients and animations

## Getting Started

### Prerequisites

- Node.js (version 14 or higher)
- npm or yarn

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm start
   ```

3. Open [http://localhost:3000](http://localhost:3000) to view it in the browser.

### Available Scripts

- `npm start` - Runs the app in development mode
- `npm test` - Launches the test runner
- `npm run build` - Builds the app for production
- `npm run eject` - Ejects from Create React App (one-way operation)

## Project Structure

```
src/
├── App.js          # Main application component
├── App.css         # Application styles
├── index.js        # Application entry point
├── index.css       # Global styles
└── reportWebVitals.js # Performance monitoring

public/
└── index.html      # HTML template
```

## Customization

You can customize this application by:

1. Modifying the components in `src/App.js`
2. Updating styles in `src/App.css`
3. Adding new routes and components
4. Installing additional dependencies

## Deployment

To deploy this application:

1. Build the production version:
   ```bash
   npm run build
   ```

2. Deploy the `build` folder to your hosting service.

## Learn More

- [React Documentation](https://reactjs.org/)
- [Create React App Documentation](https://facebook.github.io/create-react-app/docs/getting-started)
- [React Router Documentation](https://reactrouter.com/)'''
        }
    
    def _get_vue_templates(self) -> Dict[str, str]:
        """Get Vue.js application templates."""
        return {
            "package.json": '''{
  "name": "vue-web-app",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "serve": "vue-cli-service serve",
    "build": "vue-cli-service build",
    "lint": "vue-cli-service lint"
  },
  "dependencies": {
    "core-js": "^3.8.3",
    "vue": "^3.2.13",
    "vue-router": "^4.0.3",
    "axios": "^0.27.2"
  },
  "devDependencies": {
    "@babel/core": "^7.12.16",
    "@babel/eslint-parser": "^7.12.16",
    "@vue/cli-plugin-babel": "~5.0.0",
    "@vue/cli-plugin-eslint": "~5.0.0",
    "@vue/cli-plugin-router": "~5.0.0",
    "@vue/cli-service": "~5.0.0",
    "eslint": "^7.32.0",
    "eslint-plugin-vue": "^8.0.3"
  }
}''',
            "public/index.html": '''<!DOCTYPE html>
<html lang="">
  <head>
    <meta charset="utf-8">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    <meta name="viewport" content="width=device-width,initial-scale=1.0">
    <link rel="icon" href="<%= BASE_URL %>favicon.ico">
    <title>Vue Web App</title>
  </head>
  <body>
    <noscript>
      <strong>We're sorry but Vue Web App doesn't work properly without JavaScript enabled. Please enable it to continue.</strong>
    </noscript>
    <div id="app"></div>
    <!-- built files will be auto injected -->
  </body>
</html>''',
            "src/main.js": '''import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

createApp(App).use(router).mount('#app')''',
            "src/App.vue": '''<template>
  <div id="app">
    <nav class="navbar">
      <div class="nav-brand">
        <router-link to="/">Vue Web App</router-link>
      </div>
      <ul class="nav-links">
        <li><router-link to="/">Home</router-link></li>
        <li><router-link to="/about">About</router-link></li>
        <li><router-link to="/contact">Contact</router-link></li>
      </ul>
    </nav>
    
    <main class="main-content">
      <router-view/>
    </main>
    
    <footer class="footer">
      <p>&copy; 2024 Vue Web App. Generated by CodeMaster Agent.</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'App'
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  line-height: 1.6;
  color: #333;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Navigation */
.navbar {
  background: linear-gradient(135deg, #42b883 0%, #35495e 100%);
  color: white;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.nav-brand a {
  color: white;
  text-decoration: none;
  font-size: 1.5rem;
  font-weight: bold;
}

.nav-links {
  display: flex;
  list-style: none;
  gap: 2rem;
}

.nav-links a {
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.nav-links a:hover,
.nav-links a.router-link-active {
  background-color: rgba(255, 255, 255, 0.2);
}

/* Main content */
.main-content {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

/* Footer */
.footer {
  background: #343a40;
  color: white;
  text-align: center;
  padding: 1rem;
  margin-top: auto;
}

/* Responsive design */
@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 1rem;
  }
  
  .nav-links {
    gap: 1rem;
  }
  
  .main-content {
    padding: 1rem;
  }
}
</style>''',
            "src/router/index.js": '''import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import About from '../views/About.vue'
import Contact from '../views/Contact.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/about',
    name: 'About',
    component: About
  },
  {
    path: '/contact',
    name: 'Contact',
    component: Contact
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router''',
            "src/views/Home.vue": '''<template>
  <div class="home">
    <h1>Welcome to Vue Web App</h1>
    <p>This is a modern Vue.js application with routing and state management.</p>
    
    <div class="counter">
      <p>Counter: {{ count }}</p>
      <button @click="increment">Increment</button>
      <button @click="decrement">Decrement</button>
      <button @click="reset">Reset</button>
    </div>
    
    <div class="features">
      <h2>Features</h2>
      <div class="feature-grid">
        <div class="feature-card">
          <h3>Vue 3</h3>
          <p>Built with the latest Vue.js framework</p>
        </div>
        <div class="feature-card">
          <h3>Vue Router</h3>
          <p>Client-side routing for single-page application</p>
        </div>
        <div class="feature-card">
          <h3>Responsive</h3>
          <p>Mobile-first responsive design</p>
        </div>
        <div class="feature-card">
          <h3>Modern CSS</h3>
          <p>Beautiful styling with CSS Grid and Flexbox</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home',
  data() {
    return {
      count: 0
    }
  },
  methods: {
    increment() {
      this.count++
    },
    decrement() {
      this.count--
    },
    reset() {
      this.count = 0
    }
  }
}
</script>

<style scoped>
.home {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

h1 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 2.5rem;
}

p {
  margin-bottom: 1rem;
  font-size: 1.1rem;
  line-height: 1.6;
}

/* Counter component */
.counter {
  background: #f8f9fa;
  padding: 2rem;
  border-radius: 8px;
  margin: 2rem 0;
  text-align: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.counter p {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  color: #495057;
}

.counter button {
  background: linear-gradient(135deg, #42b883 0%, #35495e 100%);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  margin: 0 0.5rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: transform 0.2s, box-shadow 0.2s;
}

.counter button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

/* Features section */
.features {
  margin: 3rem 0;
}

.features h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #333;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
  margin-top: 2rem;
}

.feature-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  text-align: center;
  transition: transform 0.3s, box-shadow 0.3s;
}

.feature-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}

.feature-card h3 {
  color: #42b883;
  margin-bottom: 1rem;
}

.feature-card p {
  color: #666;
  margin: 0;
}

@media (max-width: 768px) {
  h1 {
    font-size: 2rem;
  }
  
  .counter button {
    display: block;
    width: 100%;
    margin: 0.5rem 0;
  }
  
  .feature-grid {
    grid-template-columns: 1fr;
  }
}
</style>''',
            "src/views/About.vue": '''<template>
  <div class="about">
    <h1>About</h1>
    <p>This Vue.js application was generated by the CodeMaster Agent.</p>
    <p>Features included:</p>
    <ul>
      <li>Vue Router for navigation</li>
      <li>Component-based architecture</li>
      <li>Reactive data binding</li>
      <li>Responsive design</li>
      <li>Modern CSS styling</li>
      <li>Single File Components</li>
    </ul>
    
    <div class="tech-stack">
      <h2>Technology Stack</h2>
      <div class="tech-grid">
        <div class="tech-item">
          <h3>Vue.js 3</h3>
          <p>Progressive JavaScript framework</p>
        </div>
        <div class="tech-item">
          <h3>Vue Router</h3>
          <p>Official router for Vue.js</p>
        </div>
        <div class="tech-item">
          <h3>CSS3</h3>
          <p>Modern styling with Grid and Flexbox</p>
        </div>
        <div class="tech-item">
          <h3>ES6+</h3>
          <p>Modern JavaScript features</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'About'
}
</script>

<style scoped>
.about {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

h1 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 2.5rem;
}

p {
  margin-bottom: 1rem;
  font-size: 1.1rem;
  line-height: 1.6;
}

ul {
  margin-left: 2rem;
  margin-bottom: 2rem;
}

li {
  margin-bottom: 0.5rem;
}

.tech-stack {
  margin-top: 3rem;
}

.tech-stack h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #333;
}

.tech-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.tech-item {
  background: linear-gradient(135deg, #42b883 0%, #35495e 100%);
  color: white;
  padding: 1.5rem;
  border-radius: 8px;
  text-align: center;
  transition: transform 0.3s;
}

.tech-item:hover {
  transform: translateY(-5px);
}

.tech-item h3 {
  margin-bottom: 1rem;
}

.tech-item p {
  margin: 0;
  opacity: 0.9;
}

@media (max-width: 768px) {
  h1 {
    font-size: 2rem;
  }
  
  .tech-grid {
    grid-template-columns: 1fr;
  }
}
</style>''',
            "src/views/Contact.vue": '''<template>
  <div class="contact">
    <h1>Contact</h1>
    <form @submit.prevent="handleSubmit" class="contact-form">
      <div class="form-group">
        <label for="name">Name:</label>
        <input
          type="text"
          id="name"
          v-model="formData.name"
          required
        />
      </div>
      <div class="form-group">
        <label for="email">Email:</label>
        <input
          type="email"
          id="email"
          v-model="formData.email"
          required
        />
      </div>
      <div class="form-group">
        <label for="message">Message:</label>
        <textarea
          id="message"
          v-model="formData.message"
          rows="5"
          required
        ></textarea>
      </div>
      <button type="submit">Send Message</button>
    </form>
    
    <div v-if="submitted" class="success-message">
      <p>Thank you {{ formData.name }}! Your message has been received.</p>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Contact',
  data() {
    return {
      formData: {
        name: '',
        email: '',
        message: ''
      },
      submitted: false
    }
  },
  methods: {
    handleSubmit() {
      this.submitted = true
      setTimeout(() => {
        this.formData = {
          name: '',
          email: '',
          message: ''
        }
        this.submitted = false
      }, 3000)
    }
  }
}
</script>

<style scoped>
.contact {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

h1 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 2.5rem;
}

/* Contact form */
.contact-form {
  max-width: 600px;
  margin: 2rem 0;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: bold;
  color: #495057;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #42b883;
}

.contact-form button {
  background: linear-gradient(135deg, #42b883 0%, #35495e 100%);
  color: white;
  border: none;
  padding: 1rem 2rem;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: transform 0.2s, box-shadow 0.2s;
}

.contact-form button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

.success-message {
  background: #d4edda;
  color: #155724;
  padding: 1rem;
  border-radius: 6px;
  margin-top: 1rem;
  border: 1px solid #c3e6cb;
}

@media (max-width: 768px) {
  h1 {
    font-size: 2rem;
  }
}
</style>''',
            "README.md": '''# Vue.js Web Application

This is a modern Vue.js web application generated by the CodeMaster Agent.

## Features

- Vue.js 3 with Composition API support
- Vue Router for client-side routing
- Single File Components (SFC)
- Responsive design with modern CSS
- Interactive components with reactive data
- Contact form with form handling
- Professional styling with gradients and animations

## Getting Started

### Prerequisites

- Node.js (version 14 or higher)
- npm or yarn

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm run serve
   ```

3. Open [http://localhost:8080](http://localhost:8080) to view it in the browser.

### Available Scripts

- `npm run serve` - Runs the app in development mode
- `npm run build` - Builds the app for production
- `npm run lint` - Lints and fixes files

## Project Structure

```
src/
├── App.vue         # Main application component
├── main.js         # Application entry point
├── router/
│   └── index.js    # Router configuration
└── views/
    ├── Home.vue    # Home page component
    ├── About.vue   # About page component
    └── Contact.vue # Contact page component

public/
└── index.html      # HTML template
```

## Customization

You can customize this application by:

1. Modifying the components in `src/views/`
2. Updating styles in component `<style>` sections
3. Adding new routes in `src/router/index.js`
4. Installing additional dependencies

## Deployment

To deploy this application:

1. Build the production version:
   ```bash
   npm run build
   ```

2. Deploy the `dist` folder to your hosting service.

## Learn More

- [Vue.js Documentation](https://vuejs.org/)
- [Vue Router Documentation](https://router.vuejs.org/)
- [Vue CLI Documentation](https://cli.vuejs.org/)'''
        }
    
    def _get_vanilla_templates(self) -> Dict[str, str]:
        """Get vanilla HTML/CSS/JS templates."""
        return {
            "index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Vanilla Web App</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <nav class="navbar">
        <div class="nav-brand">
            <a href="#home">Vanilla Web App</a>
        </div>
        <ul class="nav-links">
            <li><a href="#home" class="nav-link active">Home</a></li>
            <li><a href="#about" class="nav-link">About</a></li>
            <li><a href="#contact" class="nav-link">Contact</a></li>
        </ul>
    </nav>
    
    <main class="main-content">
        <!-- Home Section -->
        <section id="home" class="page active">
            <h1>Welcome to Vanilla Web App</h1>
            <p>This is a modern web application built with vanilla HTML, CSS, and JavaScript.</p>
            
            <div class="counter">
                <p>Counter: <span id="counter-value">0</span></p>
                <button onclick="incrementCounter()">Increment</button>
                <button onclick="decrementCounter()">Decrement</button>
                <button onclick="resetCounter()">Reset</button>
            </div>
            
            <div class="features">
                <h2>Features</h2>
                <div class="feature-grid">
                    <div class="feature-card">
                        <h3>Vanilla JavaScript</h3>
                        <p>Pure JavaScript without frameworks</p>
                    </div>
                    <div class="feature-card">
                        <h3>Responsive Design</h3>
                        <p>Mobile-first responsive layout</p>
                    </div>
                    <div class="feature-card">
                        <h3>Modern CSS</h3>
                        <p>CSS Grid, Flexbox, and animations</p>
                    </div>
                    <div class="feature-card">
                        <h3>Fast Loading</h3>
                        <p>No framework overhead</p>
                    </div>
                </div>
            </div>
        </section>
        
        <!-- About Section -->
        <section id="about" class="page">
            <h1>About</h1>
            <p>This vanilla web application was generated by the CodeMaster Agent.</p>
            <p>Features included:</p>
            <ul>
                <li>Client-side routing with vanilla JavaScript</li>
                <li>Interactive components</li>
                <li>Responsive design</li>
                <li>Modern CSS styling</li>
                <li>Form handling</li>
                <li>Local storage integration</li>
            </ul>
            
            <div class="tech-stack">
                <h2>Technology Stack</h2>
                <div class="tech-grid">
                    <div class="tech-item">
                        <h3>HTML5</h3>
                        <p>Semantic markup</p>
                    </div>
                    <div class="tech-item">
                        <h3>CSS3</h3>
                        <p>Modern styling</p>
                    </div>
                    <div class="tech-item">
                        <h3>JavaScript ES6+</h3>
                        <p>Modern JavaScript</p>
                    </div>
                    <div class="tech-item">
                        <h3>Local Storage</h3>
                        <p>Client-side persistence</p>
                    </div>
                </div>
            </div>
        </section>
        
        <!-- Contact Section -->
        <section id="contact" class="page">
            <h1>Contact</h1>
            <form id="contact-form" class="contact-form">
                <div class="form-group">
                    <label for="name">Name:</label>
                    <input type="text" id="name" name="name" required>
                </div>
                <div class="form-group">
                    <label for="email">Email:</label>
                    <input type="email" id="email" name="email" required>
                </div>
                <div class="form-group">
                    <label for="message">Message:</label>
                    <textarea id="message" name="message" rows="5" required></textarea>
                </div>
                <button type="submit">Send Message</button>
            </form>
            
            <div id="success-message" class="success-message" style="display: none;">
                <p>Thank you! Your message has been received.</p>
            </div>
        </section>
    </main>
    
    <footer class="footer">
        <p>&copy; 2024 Vanilla Web App. Generated by CodeMaster Agent.</p>
    </footer>
    
    <script src="script.js"></script>
</body>
</html>''',
            "styles.css": '''/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
        'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
        sans-serif;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    line-height: 1.6;
    color: #333;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

/* Navigation */
.navbar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 1rem 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    position: sticky;
    top: 0;
    z-index: 100;
}

.nav-brand a {
    color: white;
    text-decoration: none;
    font-size: 1.5rem;
    font-weight: bold;
}

.nav-links {
    display: flex;
    list-style: none;
    gap: 2rem;
}

.nav-links a {
    color: white;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 4px;
    transition: background-color 0.3s;
    cursor: pointer;
}

.nav-links a:hover,
.nav-links a.active {
    background-color: rgba(255, 255, 255, 0.2);
}

/* Main content */
.main-content {
    flex: 1;
    padding: 2rem;
    max-width: 1200px;
    margin: 0 auto;
    width: 100%;
}

/* Page sections */
.page {
    display: none;
    animation: fadeIn 0.5s ease-in;
}

.page.active {
    display: block;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

.page h1 {
    color: #333;
    margin-bottom: 1rem;
    font-size: 2.5rem;
}

.page p {
    margin-bottom: 1rem;
    font-size: 1.1rem;
    line-height: 1.6;
}

.page ul {
    margin-left: 2rem;
    margin-bottom: 2rem;
}

.page li {
    margin-bottom: 0.5rem;
}

/* Counter component */
.counter {
    background: #f8f9fa;
    padding: 2rem;
    border-radius: 8px;
    margin: 2rem 0;
    text-align: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.counter p {
    font-size: 1.5rem;
    margin-bottom: 1rem;
    color: #495057;
}

.counter button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 0.75rem 1.5rem;
    margin: 0 0.5rem;
    border-radius: 6px;
    cursor: pointer;
    font-size: 1rem;
    transition: transform 0.2s, box-shadow 0.2s;
}

.counter button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

/* Features section */
.features {
    margin: 3rem 0;
}

.features h2 {
    text-align: center;
    margin-bottom: 2rem;
    color: #333;
}

.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin-top: 2rem;
}

.feature-card {
    background: white;
    padding: 1.5rem;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    text-align: center;
    transition: transform 0.3s, box-shadow 0.3s;
}

.feature-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}

.feature-card h3 {
    color: #667eea;
    margin-bottom: 1rem;
}

.feature-card p {
    color: #666;
    margin: 0;
}

/* Tech stack */
.tech-stack {
    margin-top: 3rem;
}

.tech-stack h2 {
    text-align: center;
    margin-bottom: 2rem;
    color: #333;
}

.tech-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1.5rem;
}

.tech-item {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 1.5rem;
    border-radius: 8px;
    text-align: center;
    transition: transform 0.3s;
}

.tech-item:hover {
    transform: translateY(-5px);
}

.tech-item h3 {
    margin-bottom: 1rem;
}

.tech-item p {
    margin: 0;
    opacity: 0.9;
}

/* Contact form */
.contact-form {
    max-width: 600px;
    margin: 2rem 0;
}

.form-group {
    margin-bottom: 1.5rem;
}

.form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: bold;
    color: #495057;
}

.form-group input,
.form-group textarea {
    width: 100%;
    padding: 0.75rem;
    border: 2px solid #e9ecef;
    border-radius: 6px;
    font-size: 1rem;
    transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus {
    outline: none;
    border-color: #667eea;
}

.contact-form button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 1rem 2rem;
    border-radius: 6px;
    cursor: pointer;
    font-size: 1rem;
    transition: transform 0.2s, box-shadow 0.2s;
}

.contact-form button:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

.success-message {
    background: #d4edda;
    color: #155724;
    padding: 1rem;
    border-radius: 6px;
    margin-top: 1rem;
    border: 1px solid #c3e6cb;
}

/* Footer */
.footer {
    background: #343a40;
    color: white;
    text-align: center;
    padding: 1rem;
    margin-top: auto;
}

/* Responsive design */
@media (max-width: 768px) {
    .navbar {
        flex-direction: column;
        gap: 1rem;
    }
    
    .nav-links {
        gap: 1rem;
    }
    
    .main-content {
        padding: 1rem;
    }
    
    .page h1 {
        font-size: 2rem;
    }
    
    .counter button {
        display: block;
        width: 100%;
        margin: 0.5rem 0;
    }
    
    .feature-grid,
    .tech-grid {
        grid-template-columns: 1fr;
    }
}''',
            "script.js": '''// Application state
let state = {
    currentPage: 'home',
    counter: parseInt(localStorage.getItem('counter')) || 0
};

// DOM elements
const navLinks = document.querySelectorAll('.nav-link');
const pages = document.querySelectorAll('.page');
const counterValue = document.getElementById('counter-value');
const contactForm = document.getElementById('contact-form');
const successMessage = document.getElementById('success-message');

// Initialize app
function init() {
    // Set up navigation
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const pageId = link.getAttribute('href').substring(1);
            navigateToPage(pageId);
        });
    });
    
    // Set up contact form
    contactForm.addEventListener('submit', handleContactSubmit);
    
    // Update counter display
    updateCounterDisplay();
    
    // Handle browser back/forward
    window.addEventListener('popstate', (e) => {
        if (e.state && e.state.page) {
            navigateToPage(e.state.page, false);
        }
    });
    
    // Set initial page from URL hash
    const hash = window.location.hash.substring(1);
    if (hash && ['home', 'about', 'contact'].includes(hash)) {
        navigateToPage(hash, false);
    }
}

// Navigation
function navigateToPage(pageId, pushState = true) {
    // Update active nav link
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === `#${pageId}`) {
            link.classList.add('active');
        }
    });
    
    // Update active page
    pages.forEach(page => {
        page.classList.remove('active');
        if (page.id === pageId) {
            page.classList.add('active');
        }
    });
    
    // Update state
    state.currentPage = pageId;
    
    // Update URL
    if (pushState) {
        history.pushState({ page: pageId }, '', `#${pageId}`);
    }
}

// Counter functions
function incrementCounter() {
    state.counter++;
    updateCounterDisplay();
    saveCounter();
}

function decrementCounter() {
    state.counter--;
    updateCounterDisplay();
    saveCounter();
}

function resetCounter() {
    state.counter = 0;
    updateCounterDisplay();
    saveCounter();
}

function updateCounterDisplay() {
    counterValue.textContent = state.counter;
}

function saveCounter() {
    localStorage.setItem('counter', state.counter.toString());
}

// Contact form handling
function handleContactSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(contactForm);
    const name = formData.get('name');
    
    // Show success message
    successMessage.style.display = 'block';
    successMessage.innerHTML = `<p>Thank you ${name}! Your message has been received.</p>`;
    
    // Reset form
    contactForm.reset();
    
    // Hide success message after 3 seconds
    setTimeout(() => {
        successMessage.style.display = 'none';
    }, 3000);
}

// Initialize app when DOM is loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}''',
            "README.md": '''# Vanilla Web Application

This is a modern vanilla web application built with HTML, CSS, and JavaScript, generated by the CodeMaster Agent.

## Features

- Pure vanilla JavaScript (no frameworks)
- Client-side routing with history API
- Responsive design with modern CSS
- Interactive components with state management
- Contact form with form handling
- Local storage for data persistence
- Professional styling with gradients and animations

## Getting Started

### Prerequisites

- A modern web browser
- A local web server (optional but recommended)

### Running the Application

1. **Option 1: Simple file opening**
   - Open `index.html` directly in your web browser
   - Note: Some features may not work due to CORS restrictions

2. **Option 2: Local web server (recommended)**
   
   Using Python:
   ```bash
   # Python 3
   python -m http.server 8000
   
   # Python 2
   python -m SimpleHTTPServer 8000
   ```
   
   Using Node.js (if you have live-server installed):
   ```bash
   npx live-server
   ```
   
   Using PHP:
   ```bash
   php -S localhost:8000
   ```

3. Open [http://localhost:8000](http://localhost:8000) in your browser

## Project Structure

```
├── index.html      # Main HTML file
├── styles.css      # CSS styles
├── script.js       # JavaScript functionality
└── README.md       # This file
```

## Features Included

### Navigation
- Client-side routing using the History API
- Smooth page transitions
- Active link highlighting

### Interactive Components
- Counter with increment/decrement/reset functionality
- Local storage persistence
- Contact form with validation

### Responsive Design
- Mobile-first approach
- CSS Grid and Flexbox layouts
- Smooth animations and transitions

### Modern CSS Features
- CSS Grid for layouts
- Flexbox for component alignment
- CSS custom properties (variables)
- Gradient backgrounds
- Box shadows and transitions

## Customization

You can customize this application by:

1. **Modifying styles in `styles.css`**
   - Change colors, fonts, and layouts
   - Add new animations and effects

2. **Adding functionality in `script.js`**
   - Add new interactive features
   - Integrate with APIs
   - Add more complex state management

3. **Updating content in `index.html`**
   - Add new sections and pages
   - Modify existing content
   - Add new form elements

## Browser Support

This application uses modern web standards and supports:

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Performance

- No framework overhead
- Fast loading times
- Minimal JavaScript bundle
- Optimized CSS

## Learn More

- [MDN Web Docs](https://developer.mozilla.org/)
- [HTML5 Specification](https://html.spec.whatwg.org/)
- [CSS3 Specification](https://www.w3.org/Style/CSS/)
- [JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)'''
        }
    
    def _get_express_templates(self) -> Dict[str, str]:
        """Get Express.js backend templates."""
        return {
            "package.json": '''{
  "name": "express-web-api",
  "version": "1.0.0",
  "description": "Express.js web API generated by CodeMaster Agent",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js",
    "test": "jest"
  },
  "dependencies": {
    "express": "^4.18.2",
    "cors": "^2.8.5",
    "helmet": "^6.1.5",
    "morgan": "^1.10.0",
    "dotenv": "^16.0.3",
    "express-rate-limit": "^6.7.0",
    "compression": "^1.7.4"
  },
  "devDependencies": {
    "nodemon": "^2.0.22",
    "jest": "^29.5.0",
    "supertest": "^6.3.3"
  },
  "keywords": ["express", "api", "web", "backend"],
  "author": "CodeMaster Agent",
  "license": "MIT"
}''',
            "server.js": '''const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const compression = require('compression');
const rateLimit = require('express-rate-limit');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Security middleware
app.use(helmet());
app.use(cors());
app.use(compression());

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // limit each IP to 100 requests per windowMs
  message: 'Too many requests from this IP, please try again later.'
});
app.use(limiter);

// Logging
app.use(morgan('combined'));

// Body parsing middleware
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

// Static files
app.use(express.static('public'));

// In-memory data store (replace with database in production)
let users = [
  { id: 1, name: 'John Doe', email: 'john@example.com', role: 'admin' },
  { id: 2, name: 'Jane Smith', email: 'jane@example.com', role: 'user' }
];

let posts = [
  { id: 1, title: 'First Post', content: 'This is the first post', authorId: 1, createdAt: new Date() },
  { id: 2, title: 'Second Post', content: 'This is the second post', authorId: 2, createdAt: new Date() }
];

// Helper functions
function findUserById(id) {
  return users.find(user => user.id === parseInt(id));
}

function findPostById(id) {
  return posts.find(post => post.id === parseInt(id));
}

function generateId(array) {
  return array.length > 0 ? Math.max(...array.map(item => item.id)) + 1 : 1;
}

// Routes

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'OK', timestamp: new Date().toISOString() });
});

// API info
app.get('/api', (req, res) => {
  res.json({
    name: 'Express Web API',
    version: '1.0.0',
    description: 'RESTful API built with Express.js',
    endpoints: {
      users: '/api/users',
      posts: '/api/posts',
      health: '/health'
    }
  });
});

// Users routes
app.get('/api/users', (req, res) => {
  const { role, limit } = req.query;
  let filteredUsers = users;
  
  if (role) {
    filteredUsers = users.filter(user => user.role === role);
  }
  
  if (limit) {
    filteredUsers = filteredUsers.slice(0, parseInt(limit));
  }
  
  res.json({
    success: true,
    data: filteredUsers,
    count: filteredUsers.length
  });
});

app.get('/api/users/:id', (req, res) => {
  const user = findUserById(req.params.id);
  
  if (!user) {
    return res.status(404).json({
      success: false,
      error: 'User not found'
    });
  }
  
  res.json({
    success: true,
    data: user
  });
});

app.post('/api/users', (req, res) => {
  const { name, email, role = 'user' } = req.body;
  
  if (!name || !email) {
    return res.status(400).json({
      success: false,
      error: 'Name and email are required'
    });
  }
  
  // Check if email already exists
  if (users.find(user => user.email === email)) {
    return res.status(409).json({
      success: false,
      error: 'Email already exists'
    });
  }
  
  const newUser = {
    id: generateId(users),
    name,
    email,
    role,
    createdAt: new Date()
  };
  
  users.push(newUser);
  
  res.status(201).json({
    success: true,
    data: newUser
  });
});

app.put('/api/users/:id', (req, res) => {
  const user = findUserById(req.params.id);
  
  if (!user) {
    return res.status(404).json({
      success: false,
      error: 'User not found'
    });
  }
  
  const { name, email, role } = req.body;
  
  if (name) user.name = name;
  if (email) user.email = email;
  if (role) user.role = role;
  user.updatedAt = new Date();
  
  res.json({
    success: true,
    data: user
  });
});

app.delete('/api/users/:id', (req, res) => {
  const userIndex = users.findIndex(user => user.id === parseInt(req.params.id));
  
  if (userIndex === -1) {
    return res.status(404).json({
      success: false,
      error: 'User not found'
    });
  }
  
  const deletedUser = users.splice(userIndex, 1)[0];
  
  res.json({
    success: true,
    data: deletedUser
  });
});

// Posts routes
app.get('/api/posts', (req, res) => {
  const { authorId, limit } = req.query;
  let filteredPosts = posts;
  
  if (authorId) {
    filteredPosts = posts.filter(post => post.authorId === parseInt(authorId));
  }
  
  if (limit) {
    filteredPosts = filteredPosts.slice(0, parseInt(limit));
  }
  
  // Include author information
  const postsWithAuthors = filteredPosts.map(post => ({
    ...post,
    author: findUserById(post.authorId)
  }));
  
  res.json({
    success: true,
    data: postsWithAuthors,
    count: postsWithAuthors.length
  });
});

app.get('/api/posts/:id', (req, res) => {
  const post = findPostById(req.params.id);
  
  if (!post) {
    return res.status(404).json({
      success: false,
      error: 'Post not found'
    });
  }
  
  const postWithAuthor = {
    ...post,
    author: findUserById(post.authorId)
  };
  
  res.json({
    success: true,
    data: postWithAuthor
  });
});

app.post('/api/posts', (req, res) => {
  const { title, content, authorId } = req.body;
  
  if (!title || !content || !authorId) {
    return res.status(400).json({
      success: false,
      error: 'Title, content, and authorId are required'
    });
  }
  
  // Check if author exists
  if (!findUserById(authorId)) {
    return res.status(400).json({
      success: false,
      error: 'Author not found'
    });
  }
  
  const newPost = {
    id: generateId(posts),
    title,
    content,
    authorId: parseInt(authorId),
    createdAt: new Date()
  };
  
  posts.push(newPost);
  
  const postWithAuthor = {
    ...newPost,
    author: findUserById(newPost.authorId)
  };
  
  res.status(201).json({
    success: true,
    data: postWithAuthor
  });
});

app.put('/api/posts/:id', (req, res) => {
  const post = findPostById(req.params.id);
  
  if (!post) {
    return res.status(404).json({
      success: false,
      error: 'Post not found'
    });
  }
  
  const { title, content } = req.body;
  
  if (title) post.title = title;
  if (content) post.content = content;
  post.updatedAt = new Date();
  
  const postWithAuthor = {
    ...post,
    author: findUserById(post.authorId)
  };
  
  res.json({
    success: true,
    data: postWithAuthor
  });
});

app.delete('/api/posts/:id', (req, res) => {
  const postIndex = posts.findIndex(post => post.id === parseInt(req.params.id));
  
  if (postIndex === -1) {
    return res.status(404).json({
      success: false,
      error: 'Post not found'
    });
  }
  
  const deletedPost = posts.splice(postIndex, 1)[0];
  
  res.json({
    success: true,
    data: deletedPost
  });
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({
    success: false,
    error: 'Something went wrong!'
  });
});

// 404 handler
app.use((req, res) => {
  res.status(404).json({
    success: false,
    error: 'Route not found'
  });
});

// Start server
app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
  console.log(`API documentation available at http://localhost:${PORT}/api`);
});''',
            ".env": '''# Environment variables
PORT=3000
NODE_ENV=development

# Database (if using)
# DATABASE_URL=mongodb://localhost:27017/express-app

# JWT Secret (if using authentication)
# JWT_SECRET=your-secret-key

# API Keys (if needed)
# API_KEY=your-api-key''',
            "README.md": '''# Express.js Web API

This is a RESTful API built with Express.js, generated by the CodeMaster Agent.

## Features

- Express.js framework
- RESTful API design
- CORS support
- Security middleware (Helmet)
- Rate limiting
- Request logging
- Error handling
- In-memory data store (easily replaceable with database)

## Getting Started

### Prerequisites

- Node.js (version 14 or higher)
- npm or yarn

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start the development server:
   ```bash
   npm run dev
   ```

3. Or start the production server:
   ```bash
   npm start
   ```

4. The API will be available at [http://localhost:3000](http://localhost:3000)

## API Endpoints

### Health Check
- `GET /health` - Check API health status

### API Information
- `GET /api` - Get API information and available endpoints

### Users
- `GET /api/users` - Get all users (supports ?role=admin&limit=10)
- `GET /api/users/:id` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/:id` - Update user
- `DELETE /api/users/:id` - Delete user

### Posts
- `GET /api/posts` - Get all posts (supports ?authorId=1&limit=10)
- `GET /api/posts/:id` - Get post by ID
- `POST /api/posts` - Create new post
- `PUT /api/posts/:id` - Update post
- `DELETE /api/posts/:id` - Delete post

## Request/Response Examples

### Create User
```bash
curl -X POST http://localhost:3000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "email": "john@example.com", "role": "user"}'
```

### Create Post
```bash
curl -X POST http://localhost:3000/api/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "My Post", "content": "Post content", "authorId": 1}'
```

## Environment Variables

Create a `.env` file in the root directory:

```
PORT=3000
NODE_ENV=development
```

## Security Features

- **Helmet**: Sets various HTTP headers for security
- **CORS**: Configurable cross-origin resource sharing
- **Rate Limiting**: Prevents abuse with request rate limiting
- **Input Validation**: Basic validation for required fields

## Database Integration

This API uses an in-memory data store for simplicity. To integrate with a database:

1. Install database driver (e.g., `mongoose` for MongoDB, `pg` for PostgreSQL)
2. Replace the in-memory arrays with database models
3. Update the helper functions to use database queries

## Testing

Run tests with:
```bash
npm test
```

## Deployment

1. Set environment variables for production
2. Use a process manager like PM2:
   ```bash
   npm install -g pm2
   pm2 start server.js --name "express-api"
   ```

## Learn More

- [Express.js Documentation](https://expressjs.com/)
- [Node.js Documentation](https://nodejs.org/)
- [RESTful API Design](https://restfulapi.net/)'''
        }
    
    def _get_flask_templates(self) -> Dict[str, str]:
        """Get Flask backend templates."""
        return {
            "requirements.txt": '''Flask==2.3.2
Flask-CORS==4.0.0
python-dotenv==1.0.0
Flask-SQLAlchemy==3.0.5
Flask-Migrate==4.0.4
Flask-JWT-Extended==4.5.2
Werkzeug==2.3.6
gunicorn==20.1.0''',
            "app.py": '''from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')

# Enable CORS
CORS(app)

# In-memory data store (replace with database in production)
users = [
    {'id': 1, 'name': 'John Doe', 'email': 'john@example.com', 'role': 'admin', 'created_at': datetime.now()},
    {'id': 2, 'name': 'Jane Smith', 'email': 'jane@example.com', 'role': 'user', 'created_at': datetime.now()}
]

posts = [
    {'id': 1, 'title': 'First Post', 'content': 'This is the first post', 'author_id': 1, 'created_at': datetime.now()},
    {'id': 2, 'title': 'Second Post', 'content': 'This is the second post', 'author_id': 2, 'created_at': datetime.now()}
]

# Helper functions
def find_user_by_id(user_id):
    return next((user for user in users if user['id'] == user_id), None)

def find_post_by_id(post_id):
    return next((post for post in posts if post['id'] == post_id), None)

def generate_id(data_list):
    return max([item['id'] for item in data_list], default=0) + 1

def serialize_datetime(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Resource not found'}), 404

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'success': False, 'error': 'Bad request'}), 400

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

# Routes

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'OK',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api', methods=['GET'])
def api_info():
    return jsonify({
        'name': 'Flask Web API',
        'version': '1.0.0',
        'description': 'RESTful API built with Flask',
        'endpoints': {
            'users': '/api/users',
            'posts': '/api/posts',
            'health': '/health'
        }
    })

# Users routes
@app.route('/api/users', methods=['GET'])
def get_users():
    role = request.args.get('role')
    limit = request.args.get('limit', type=int)
    
    filtered_users = users
    
    if role:
        filtered_users = [user for user in users if user['role'] == role]
    
    if limit:
        filtered_users = filtered_users[:limit]
    
    # Serialize datetime objects
    serialized_users = []
    for user in filtered_users:
        serialized_user = {k: serialize_datetime(v) for k, v in user.items()}
        serialized_users.append(serialized_user)
    
    return jsonify({
        'success': True,
        'data': serialized_users,
        'count': len(serialized_users)
    })

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = find_user_by_id(user_id)
    
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    
    serialized_user = {k: serialize_datetime(v) for k, v in user.items()}
    
    return jsonify({
        'success': True,
        'data': serialized_user
    })

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('email'):
        return jsonify({
            'success': False,
            'error': 'Name and email are required'
        }), 400
    
    # Check if email already exists
    if any(user['email'] == data['email'] for user in users):
        return jsonify({
            'success': False,
            'error': 'Email already exists'
        }), 409
    
    new_user = {
        'id': generate_id(users),
        'name': data['name'],
        'email': data['email'],
        'role': data.get('role', 'user'),
        'created_at': datetime.now()
    }
    
    users.append(new_user)
    
    serialized_user = {k: serialize_datetime(v) for k, v in new_user.items()}
    
    return jsonify({
        'success': True,
        'data': serialized_user
    }), 201

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = find_user_by_id(user_id)
    
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        user['name'] = data['name']
    if data.get('email'):
        user['email'] = data['email']
    if data.get('role'):
        user['role'] = data['role']
    
    user['updated_at'] = datetime.now()
    
    serialized_user = {k: serialize_datetime(v) for k, v in user.items()}
    
    return jsonify({
        'success': True,
        'data': serialized_user
    })

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    global users
    user = find_user_by_id(user_id)
    
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    
    users = [u for u in users if u['id'] != user_id]
    
    serialized_user = {k: serialize_datetime(v) for k, v in user.items()}
    
    return jsonify({
        'success': True,
        'data': serialized_user
    })

# Posts routes
@app.route('/api/posts', methods=['GET'])
def get_posts():
    author_id = request.args.get('author_id', type=int)
    limit = request.args.get('limit', type=int)
    
    filtered_posts = posts
    
    if author_id:
        filtered_posts = [post for post in posts if post['author_id'] == author_id]
    
    if limit:
        filtered_posts = filtered_posts[:limit]
    
    # Include author information
    posts_with_authors = []
    for post in filtered_posts:
        post_copy = post.copy()
        post_copy['author'] = find_user_by_id(post['author_id'])
        # Serialize datetime objects
        serialized_post = {k: serialize_datetime(v) for k, v in post_copy.items()}
        if serialized_post['author']:
            serialized_post['author'] = {k: serialize_datetime(v) for k, v in serialized_post['author'].items()}
        posts_with_authors.append(serialized_post)
    
    return jsonify({
        'success': True,
        'data': posts_with_authors,
        'count': len(posts_with_authors)
    })

@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    post = find_post_by_id(post_id)
    
    if not post:
        return jsonify({'success': False, 'error': 'Post not found'}), 404
    
    post_copy = post.copy()
    post_copy['author'] = find_user_by_id(post['author_id'])
    
    # Serialize datetime objects
    serialized_post = {k: serialize_datetime(v) for k, v in post_copy.items()}
    if serialized_post['author']:
        serialized_post['author'] = {k: serialize_datetime(v) for k, v in serialized_post['author'].items()}
    
    return jsonify({
        'success': True,
        'data': serialized_post
    })

@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('content') or not data.get('author_id'):
        return jsonify({
            'success': False,
            'error': 'Title, content, and author_id are required'
        }), 400
    
    # Check if author exists
    if not find_user_by_id(data['author_id']):
        return jsonify({
            'success': False,
            'error': 'Author not found'
        }), 400
    
    new_post = {
        'id': generate_id(posts),
        'title': data['title'],
        'content': data['content'],
        'author_id': data['author_id'],
        'created_at': datetime.now()
    }
    
    posts.append(new_post)
    
    # Include author information
    new_post['author'] = find_user_by_id(new_post['author_id'])
    
    # Serialize datetime objects
    serialized_post = {k: serialize_datetime(v) for k, v in new_post.items()}
    if serialized_post['author']:
        serialized_post['author'] = {k: serialize_datetime(v) for k, v in serialized_post['author'].items()}
    
    return jsonify({
        'success': True,
        'data': serialized_post
    }), 201

@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    post = find_post_by_id(post_id)
    
    if not post:
        return jsonify({'success': False, 'error': 'Post not found'}), 404
    
    data = request.get_json()
    
    if data.get('title'):
        post['title'] = data['title']
    if data.get('content'):
        post['content'] = data['content']
    
    post['updated_at'] = datetime.now()
    
    # Include author information
    post_copy = post.copy()
    post_copy['author'] = find_user_by_id(post['author_id'])
    
    # Serialize datetime objects
    serialized_post = {k: serialize_datetime(v) for k, v in post_copy.items()}
    if serialized_post['author']:
        serialized_post['author'] = {k: serialize_datetime(v) for k, v in serialized_post['author'].items()}
    
    return jsonify({
        'success': True,
        'data': serialized_post
    })

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    global posts
    post = find_post_by_id(post_id)
    
    if not post:
        return jsonify({'success': False, 'error': 'Post not found'}), 404
    
    posts = [p for p in posts if p['id'] != post_id]
    
    serialized_post = {k: serialize_datetime(v) for k, v in post.items()}
    
    return jsonify({
        'success': True,
        'data': serialized_post
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)''',
            ".env": '''# Environment variables
FLASK_ENV=development
PORT=5000
SECRET_KEY=your-secret-key-here

# Database (if using)
# DATABASE_URL=sqlite:///app.db

# JWT Secret (if using authentication)
# JWT_SECRET_KEY=your-jwt-secret-key

# API Keys (if needed)
# API_KEY=your-api-key''',
            "README.md": '''# Flask Web API

This is a RESTful API built with Flask, generated by the CodeMaster Agent.

## Features

- Flask framework
- RESTful API design
- CORS support
- Error handling
- In-memory data store (easily replaceable with database)
- JSON serialization for datetime objects
- Query parameter filtering

## Getting Started

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   - Windows: `venv\\Scripts\\activate`
   - macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set environment variables (optional):
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. Run the application:
   ```bash
   python app.py
   ```

6. The API will be available at [http://localhost:5000](http://localhost:5000)

## API Endpoints

### Health Check
- `GET /health` - Check API health status

### API Information
- `GET /api` - Get API information and available endpoints

### Users
- `GET /api/users` - Get all users (supports ?role=admin&limit=10)
- `GET /api/users/<id>` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user

### Posts
- `GET /api/posts` - Get all posts (supports ?author_id=1&limit=10)
- `GET /api/posts/<id>` - Get post by ID
- `POST /api/posts` - Create new post
- `PUT /api/posts/<id>` - Update post
- `DELETE /api/posts/<id>` - Delete post

## Request/Response Examples

### Create User
```bash
curl -X POST http://localhost:5000/api/users \\
  -H "Content-Type: application/json" \\
  -d '{"name": "John Doe", "email": "john@example.com", "role": "user"}'
```

### Create Post
```bash
curl -X POST http://localhost:5000/api/posts \\
  -H "Content-Type: application/json" \\
  -d '{"title": "My Post", "content": "Post content", "author_id": 1}'
```

## Environment Variables

Create a `.env` file in the root directory:

```
FLASK_ENV=development
PORT=5000
SECRET_KEY=your-secret-key-here
```

## Database Integration

This API uses an in-memory data store for simplicity. To integrate with a database:

1. Install database driver (e.g., `Flask-SQLAlchemy` for SQL databases)
2. Configure database connection in app.py
3. Create database models
4. Replace the in-memory arrays with database queries

## Testing

Run tests with:
```bash
python -m pytest tests/
```

## Deployment

### Using Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## Learn More

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask-CORS Documentation](https://flask-cors.readthedocs.io/)
- [RESTful API Design](https://restfulapi.net/)'''
        }
    
    def generate_web_app(self, framework: str, project_name: str, output_dir: str) -> Dict[str, str]:
        """Generate a complete web application."""
        framework = framework.lower()
        
        if framework not in self.supported_frameworks:
            raise ValueError(f"Unsupported framework: {framework}. Supported: {list(self.supported_frameworks.keys())}")
        
        # Get templates for the specified framework
        if framework == 'react':
            templates = self._get_react_templates()
        elif framework == 'vue':
            templates = self._get_vue_templates()
        elif framework == 'vanilla':
            templates = self._get_vanilla_templates()
        elif framework == 'express':
            templates = self._get_express_templates()
        elif framework == 'flask':
            templates = self._get_flask_templates()
        else:
            raise ValueError(f"Framework {framework} not implemented")
        
        # Create output directory structure
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Write all template files
        generated_files = {}
        for filename, content in templates.items():
            file_path = os.path.join(output_dir, filename)
            
            # Create subdirectories if needed
            file_dir = os.path.dirname(file_path)
            if file_dir and file_dir != output_dir:
                os.makedirs(file_dir, exist_ok=True)
            
            # Replace project name placeholder
            content = content.replace('{{PROJECT_NAME}}', project_name)
            
            # Write file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            generated_files[filename] = file_path
        
        return generated_files
    
    def get_framework_info(self, framework: str) -> Dict[str, any]:
        """Get information about a specific framework."""
        framework = framework.lower()
        return self.supported_frameworks.get(framework, {})
    
    def list_supported_frameworks(self) -> List[str]:
        """List all supported frameworks."""
        return list(self.supported_frameworks.keys())
    
    def get_project_structure(self, framework: str) -> List[str]:
        """Get the file structure that will be generated for a framework."""
        framework = framework.lower()
        
        if framework == 'react':
            templates = self._get_react_templates()
        elif framework == 'vue':
            templates = self._get_vue_templates()
        elif framework == 'vanilla':
            templates = self._get_vanilla_templates()
        elif framework == 'express':
            templates = self._get_express_templates()
        elif framework == 'flask':
            templates = self._get_flask_templates()
        else:
            return []
        
        return list(templates.keys())
    
    # Required abstract methods from ICodeGenerator
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate code based on the request."""
        try:
            # Detect framework from prompt
            framework = self._detect_web_framework(request.prompt)
            
            # Generate project name from prompt or use default
            project_name = self._extract_project_name(request.prompt) or "web-app"
            
            # Create temporary output directory
            import tempfile
            import os
            
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate web application
                generated_files = self.generate_web_app(
                    framework=framework,
                    project_name=project_name,
                    output_dir=temp_dir
                )
                
                # Read generated files
                files = {}
                main_code = ""
                
                for filename, filepath in generated_files.items():
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        files[filename] = content
                        
                        # Set main code to the primary file
                        if filename in ["index.html", "App.js", "App.vue", "server.js", "app.py"]:
                            main_code = content
                
                # If no main code found, use first file
                if not main_code and files:
                    main_code = list(files.values())[0]
                
                metadata = {
                    "generation_method": "web_generator",
                    "framework": framework,
                    "project_name": project_name,
                    "supported_frameworks": self.list_supported_frameworks(),
                    "files_generated": len(files)
                }
                
                return CodeGenerationResult(
                    code=main_code,
                    files=files,
                    metadata=metadata,
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"Error generating web application: {e}")
            return CodeGenerationResult(
                code="",
                files={},
                metadata={"error": str(e)},
                success=False,
                error_message=str(e)
            )
    
    def supports_project_type(self, project_type: ProjectType) -> bool:
        """Check if this generator supports the given project type."""
        return project_type == ProjectType.WEB_APP
    
    def supports_language(self, language: Language) -> bool:
        """Check if this generator supports the given language."""
        return language in [Language.JAVASCRIPT, Language.PYTHON, Language.HTML, Language.CSS]
    
    def _detect_web_framework(self, prompt: str) -> str:
        """Detect web framework from prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection with priority order
        if "react" in prompt_lower:
            return "react"
        elif "vue" in prompt_lower:
            return "vue"
        elif "express" in prompt_lower or "node" in prompt_lower:
            return "express"
        elif "flask" in prompt_lower:
            return "flask"
        elif "angular" in prompt_lower:
            return "react"  # Default to React for Angular requests
        elif "vanilla" in prompt_lower or "html" in prompt_lower:
            return "vanilla"
        else:
            # Default framework based on language hints
            if "python" in prompt_lower:
                return "flask"
            elif "javascript" in prompt_lower or "js" in prompt_lower:
                return "react"
            else:
                return "vanilla"  # Safe default
    
    def _extract_project_name(self, prompt: str) -> Optional[str]:
        """Extract project name from prompt."""
        import re
        
        # Look for patterns like "create a project called X" or "build an app named Y"
        patterns = [
            r"(?:project|app|application)\s+(?:called|named)\s+['\"]?([\w-]+)['\"]?",
            r"['\"]([\w-]+)['\"]\s+(?:project|app|application)",
            r"create\s+['\"]?([\w-]+)['\"]?",
            r"build\s+['\"]?([\w-]+)['\"]?"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, prompt.lower())
            if match:
                return match.group(1)
        
        return None


# Example usage
if __name__ == "__main__":
    generator = WebApplicationGenerator()
    
    # List supported frameworks
    print("Supported frameworks:", generator.list_supported_frameworks())
    
    # Generate a React app
    try:
        files = generator.generate_web_app('react', 'my-react-app', './output/react-app')
        print(f"Generated React app with {len(files)} files")
        for filename, filepath in files.items():
            print(f"  {filename} -> {filepath}")
    except Exception as e:
        print(f"Error generating React app: {e}")
    
    # Get framework info
    react_info = generator.get_framework_info('react')
    print(f"React info: {react_info}")
    
    # Get project structure
    structure = generator.get_project_structure('flask')
    print(f"Flask project structure: {structure}")