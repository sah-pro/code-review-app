"""
AI-Powered Intelligent Code Review and Optimization Assistant
Phase 3: Advanced Code Transformation & Humanization
COMPLETE WORKING VERSION - NO SYNTAX ERRORS
"""

import os
import sys
import ast
import re
import hashlib
import sqlite3
import json
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple, Any, Optional
import requests

from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash, send_from_directory
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# ============= CONFIGURATION =============
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'render-secret-key-xyz-2024'
    SESSION_TYPE = 'filesystem'
    SESSION_FILE_DIR = os.environ.get('SESSION_FILE_DIR') or '/tmp/flask_sessions'
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or '/tmp/uploads'
    DATABASE = os.environ.get('DATABASE') or '/tmp/code_analyzer.db'
    ALLOWED_EXTENSIONS = {'py', 'js', 'java', 'cpp', 'c', 'php', 'rb', 'go', 'ts', 'cs', 'rs', 'swift', 'kt'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    DEBUG = False
    
    AI_SERVICE = 'fallback'  # Options: 'openai', 'ollama', 'fallback'
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    OPENAI_MODEL = 'gpt-3.5-turbo'
    
    OLLAMA_URL = 'http://localhost:11434/api/generate'
    OLLAMA_MODEL = 'codellama:7b'
    
    SUPPORTED_LANGUAGES = {
        'python': 'Python',
        'javascript': 'JavaScript',
        'typescript': 'TypeScript',
        'java': 'Java',
        'cpp': 'C++',
        'c': 'C',
        'csharp': 'C#',
        'php': 'PHP',
        'ruby': 'Ruby',
        'go': 'Go',
        'rust': 'Rust',
        'swift': 'Swift',
        'kotlin': 'Kotlin'
    }

# Initialize Flask App
app = Flask(__name__)
app.config.from_object(Config)
Session(app)

# ============= HTML TEMPLATES =============
HTML_TEMPLATES = {
    'base.html': '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Code Security Analyzer{% endblock %}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f5f7fa; color: #333; }
        .navbar { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1rem 2rem; color: white; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .nav-container { display: flex; justify-content: space-between; align-items: center; max-width: 1200px; margin: 0 auto; }
        .logo { font-size: 1.5rem; font-weight: bold; }
        .nav-links a { color: white; text-decoration: none; margin-left: 2rem; padding: 0.5rem 1rem; border-radius: 4px; transition: background 0.3s; }
        .nav-links a:hover { background: rgba(255,255,255,0.2); }
        .container { max-width: 1200px; margin: 2rem auto; padding: 0 1rem; }
        .card { background: white; border-radius: 10px; padding: 2rem; box-shadow: 0 5px 15px rgba(0,0,0,0.08); margin-bottom: 2rem; }
        .btn { display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 0.8rem 1.5rem; border: none; border-radius: 5px; cursor: pointer; text-decoration: none; font-weight: 500; transition: transform 0.2s; }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
        .btn-secondary { background: #6c757d; }
        .btn-danger { background: #dc3545; }
        .btn-success { background: #28a745; }
        .alert { padding: 1rem; border-radius: 5px; margin-bottom: 1rem; }
        .alert-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .alert-danger { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .alert-info { background: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }
        .form-group { margin-bottom: 1.5rem; }
        .form-control { width: 100%; padding: 0.8rem; border: 1px solid #ddd; border-radius: 5px; font-size: 1rem; }
        .form-control:focus { outline: none; border-color: #667eea; box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2); }
        .severity-critical { color: #dc3545; font-weight: bold; }
        .severity-high { color: #fd7e14; font-weight: bold; }
        .severity-medium { color: #ffc107; font-weight: bold; }
        .severity-low { color: #28a745; font-weight: bold; }
        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1.5rem; margin-bottom: 2rem; }
        .stat-card { background: white; padding: 1.5rem; border-radius: 10px; text-align: center; box-shadow: 0 3px 10px rgba(0,0,0,0.08); }
        .stat-value { font-size: 2.5rem; font-weight: bold; color: #667eea; }
        .stat-label { color: #666; margin-top: 0.5rem; }
        .code-editor { width: 100%; height: 300px; font-family: 'Courier New', monospace; padding: 1rem; border: 1px solid #ddd; border-radius: 5px; font-size: 14px; resize: vertical; }
        table { width: 100%; border-collapse: collapse; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 3px 10px rgba(0,0,0,0.08); }
        th, td { padding: 1rem; text-align: left; border-bottom: 1px solid #eee; }
        th { background: #f8f9fa; font-weight: 600; }
        tr:hover { background: #f8f9fa; }
        .issue-card { border-left: 4px solid; padding: 1rem; margin-bottom: 1rem; background: #f8f9fa; border-radius: 0 5px 5px 0; }
        .issue-critical { border-left-color: #dc3545; }
        .issue-high { border-left-color: #fd7e14; }
        .issue-medium { border-left-color: #ffc107; }
        .issue-low { border-left-color: #28a745; }
        footer { text-align: center; padding: 2rem; color: #666; margin-top: 3rem; border-top: 1px solid #eee; }
        .dashboard-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; }
        .badge { background: #e9ecef; padding: 0.25rem 0.5rem; border-radius: 3px; font-size: 0.8rem; }
        .language-badge { display: inline-block; background: #667eea; color: white; padding: 0.3rem 0.8rem; border-radius: 15px; font-size: 0.9rem; margin-right: 0.5rem; }
    </style>
</head>
<body>
    <nav class="navbar">
        <div class="nav-container">
            <div class="logo">🧠 AI Code Assistant</div>
            <div class="nav-links">
                {% if session.username %}
                    <a href="{{ url_for('ai_dashboard') }}">AI Dashboard</a>
                    <a href="{{ url_for('dashboard') }}">Security</a>
                    <a href="{{ url_for('transform_code') }}">Transform</a>
                    <a href="{{ url_for('analyze_code') }}">Analyze</a>
                    {% if session.is_admin %}
                        <a href="{{ url_for('admin_dashboard') }}">Admin</a>
                    {% endif %}
                    <a href="{{ url_for('logout') }}">Logout ({{ session.username }})</a>
                {% else %}
                    <a href="{{ url_for('index') }}">Home</a>
                    <a href="{{ url_for('login') }}">Login</a>
                    <a href="{{ url_for('register') }}">Register</a>
                {% endif %}
            </div>
        </div>
    </nav>

    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        {% block content %}{% endblock %}
    </div>

    <footer>
        <p>AI-Powered Code Review Assistant &copy; 2024 - Phase 3</p>
        <p>Advanced Code Transformation & Humanization System</p>
    </footer>
</body>
</html>''',
    
    'index.html': '''{% extends "base.html" %}
{% block title %}Home - AI Code Assistant{% endblock %}
{% block content %}
<div class="card">
    <h1 style="font-size: 2.5rem; margin-bottom: 1rem; color: #333;">🧠 AI-Powered Code Review & Transformation</h1>
    <p style="font-size: 1.2rem; color: #666; margin-bottom: 2rem;">
        Advanced static code analysis with AI-powered transformation, humanization, and multi-language conversion.
    </p>
    
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-value">15+</div>
            <div class="stat-label">Languages</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">AI</div>
            <div class="stat-label">Powered</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">🔒</div>
            <div class="stat-label">Security</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">🔄</div>
            <div class="stat-label">Transformation</div>
        </div>
    </div>
    
    <div style="text-align: center; margin-top: 3rem;">
        <h2 style="margin-bottom: 1.5rem;">Get Started</h2>
        {% if not session.username %}
            <a href="{{ url_for('register') }}" class="btn" style="margin-right: 1rem;">Create Account</a>
            <a href="{{ url_for('login') }}" class="btn btn-secondary">Login</a>
        {% else %}
            <a href="{{ url_for('ai_dashboard') }}" class="btn">AI Dashboard</a>
            <a href="{{ url_for('transform_code') }}" class="btn btn-secondary">Transform Code</a>
        {% endif %}
    </div>
</div>

<div class="card">
    <h2 style="margin-bottom: 1.5rem;">✨ Key Features</h2>
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1.5rem;">
        <div style="padding: 1.5rem; background: #f8f9fa; border-radius: 8px;">
            <h3 style="color: #667eea; margin-bottom: 1rem;">🔄 Code Transformation</h3>
            <p>Convert code between 15+ programming languages with AI while preserving functionality.</p>
        </div>
        <div style="padding: 1.5rem; background: #f8f9fa; border-radius: 8px;">
            <h3 style="color: #667eea; margin-bottom: 1rem;">👤 Code Humanization</h3>
            <p>Make code more readable with better naming, structure, and documentation.</p>
        </div>
        <div style="padding: 1.5rem; background: #f8f9fa; border-radius: 8px;">
            <h3 style="color: #667eea; margin-bottom: 1rem;">🔍 Security Analysis</h3>
            <p>Detect vulnerabilities, hardcoded secrets, and security issues in your code.</p>
        </div>
        <div style="padding: 1.5rem; background: #f8f9fa; border-radius: 8px;">
            <h3 style="color: #667eea; margin-bottom: 1rem;">⚡ Performance Optimization</h3>
            <p>Get AI-powered suggestions for improving code performance and efficiency.</p>
        </div>
    </div>
</div>{% endblock %}''',
    
    'login.html': '''{% extends "base.html" %}
{% block title %}Login - AI Code Assistant{% endblock %}
{% block content %}
<div class="card" style="max-width: 500px; margin: 0 auto;">
    <h1 style="text-align: center; margin-bottom: 2rem; color: #333;">🔐 Login</h1>
    
    <form method="POST" action="{{ url_for('login') }}">
        <div class="form-group">
            <label for="username" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Username</label>
            <input type="text" id="username" name="username" class="form-control" required>
        </div>
        
        <div class="form-group">
            <label for="password" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Password</label>
            <input type="password" id="password" name="password" class="form-control" required>
        </div>
        
        <button type="submit" class="btn" style="width: 100%; margin-top: 1rem;">Login</button>
    </form>
    
    <div style="text-align: center; margin-top: 1.5rem;">
        <p>Don't have an account? <a href="{{ url_for('register') }}">Register here</a></p>
    </div>
</div>{% endblock %}''',
    
    'register.html': '''{% extends "base.html" %}
{% block title %}Register - AI Code Assistant{% endblock %}
{% block content %}
<div class="card" style="max-width: 500px; margin: 0 auto;">
    <h1 style="text-align: center; margin-bottom: 2rem; color: #333;">📝 Create Account</h1>
    
    <form method="POST" action="{{ url_for('register') }}">
        <div class="form-group">
            <label for="username" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Username</label>
            <input type="text" id="username" name="username" class="form-control" required>
        </div>
        
        <div class="form-group">
            <label for="email" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Email</label>
            <input type="email" id="email" name="email" class="form-control" required>
        </div>
        
        <div class="form-group">
            <label for="password" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Password</label>
            <input type="password" id="password" name="password" class="form-control" required>
            <small style="color: #666;">Password must be at least 8 characters long</small>
        </div>
        
        <button type="submit" class="btn" style="width: 100%; margin-top: 1rem;">Register</button>
    </form>
    
    <div style="text-align: center; margin-top: 1.5rem;">
        <p>Already have an account? <a href="{{ url_for('login') }}">Login here</a></p>
    </div>
</div>{% endblock %}''',
    
    'ai_dashboard.html': '''{% extends "base.html" %}
{% block title %}AI Assistant Dashboard{% endblock %}
{% block content %}
<div class="dashboard-header">
    <h1 style="color: #333;">🧠 Welcome to AI Assistant, {{ username }}!</h1>
    <a href="{{ url_for('transform_code') }}" class="btn">+ New Transformation</a>
</div>

<div class="stats-grid">
    <div class="stat-card">
        <div class="stat-value">{{ stats.total_transformations or 0 }}</div>
        <div class="stat-label">Transformations</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{{ stats.supported_languages }}</div>
        <div class="stat-label">Languages</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{{ "%.0f"|format(stats.success_rate or 0) }}%</div>
        <div class="stat-label">Success Rate</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">{{ "%.1f"|format(stats.avg_transformation_time or 0) }}s</div>
        <div class="stat-label">Avg. Time</div>
    </div>
</div>

<div class="card">
    <h2 style="margin-bottom: 1.5rem; color: #333;">🛠️ AI Tools</h2>
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem;">
        <a href="{{ url_for('transform_code') }}" class="btn" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">🔄</div>
            <strong>Code Transformer</strong>
            <p style="font-size: 0.9rem; margin-top: 0.5rem;">Convert between languages</p>
        </a>
        <a href="{{ url_for('humanize_code') }}" class="btn" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">👤</div>
            <strong>Code Humanizer</strong>
            <p style="font-size: 0.9rem; margin-top: 0.5rem;">Make code readable</p>
        </a>
        <a href="{{ url_for('explain_code') }}" class="btn" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">📖</div>
            <strong>Code Explainer</strong>
            <p style="font-size: 0.9rem; margin-top: 0.5rem;">Understand complex code</p>
        </a>
        <a href="{{ url_for('optimize_code') }}" class="btn" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">⚡</div>
            <strong>Optimizer</strong>
            <p style="font-size: 0.9rem; margin-top: 0.5rem;">Improve performance</p>
        </a>
    </div>
</div>

<div class="card">
    <h2 style="margin-bottom: 1.5rem; color: #333;">📋 Recent Activity</h2>
    
    {% if transformations %}
    <table>
        <thead>
            <tr>
                <th>From</th>
                <th>To</th>
                <th>Time</th>
                <th>Status</th>
                <th>Date</th>
            </tr>
        </thead>
        <tbody>
            {% for trans in transformations %}
            <tr>
                <td><span class="language-badge">{{ trans.source_lang|upper }}</span></td>
                <td><span class="language-badge">{{ trans.target_lang|upper }}</span></td>
                <td>{{ "%.2f"|format(trans.processing_time) }}s</td>
                <td>
                    {% if trans.success %}
                        <span class="severity-low">✓ Success</span>
                    {% else %}
                        <span class="severity-critical">✗ Failed</span>
                    {% endif %}
                </td>
                <td>{{ trans.created_at[:10] }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <div style="text-align: center; padding: 3rem;">
        <p style="color: #666; margin-bottom: 1.5rem;">No transformations yet.</p>
        <a href="{{ url_for('transform_code') }}" class="btn">Transform Your First Code</a>
    </div>
    {% endif %}
</div>

<div class="card">
    <h2 style="margin-bottom: 1rem; color: #333;">🌐 Quick Language Pairs</h2>
    <div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">
        <a href="{{ url_for('transform_code') }}?from=python&to=javascript" class="language-badge">Python → JavaScript</a>
        <a href="{{ url_for('transform_code') }}?from=java&to=python" class="language-badge">Java → Python</a>
        <a href="{{ url_for('transform_code') }}?from=cpp&to=python" class="language-badge">C++ → Python</a>
        <a href="{{ url_for('transform_code') }}?from=javascript&to=typescript" class="language-badge">JS → TypeScript</a>
        <a href="{{ url_for('transform_code') }}?from=python&to=java" class="language-badge">Python → Java</a>
    </div>
</div>{% endblock %}''',
    
    'transform.html': '''{% extends "base.html" %}
{% block title %}Code Transformation - AI Assistant{% endblock %}
{% block content %}
<div class="card">
    <h1 style="margin-bottom: 1.5rem; color: #333;">🔄 AI-Powered Code Transformation</h1>
    
    <form method="POST" action="{{ url_for('transform_code') }}">
        <div class="form-group">
            <label style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Source Code</label>
            <textarea id="source_code" name="source_code" class="code-editor" placeholder="Paste your source code here..." required>{{ source_code or '' }}</textarea>
        </div>
        
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem;">
            <div class="form-group">
                <label for="source_language" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Source Language</label>
                <select id="source_language" name="source_language" class="form-control">
                    {% for lang_code, lang_name in languages %}
                    <option value="{{ lang_code }}" {% if source_lang == lang_code %}selected{% endif %}>{{ lang_name }}</option>
                    {% endfor %}
                </select>
            </div>
            
            <div class="form-group">
                <label for="target_language" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Target Language</label>
                <select id="target_language" name="target_language" class="form-control">
                    {% for lang_code, lang_name in languages %}
                    <option value="{{ lang_code }}" {% if target_lang == lang_code %}selected{% endif %}>{{ lang_name }}</option>
                    {% endfor %}
                </select>
            </div>
        </div>
        
        <div class="form-group">
            <label style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Options:</label>
            <div style="display: flex; flex-wrap: wrap; gap: 1rem;">
                <label style="display: flex; align-items: center; gap: 0.5rem;">
                    <input type="checkbox" name="humanize_code" value="true" checked> Humanize Code
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem;">
                    <input type="checkbox" name="add_comments" value="true" checked> Add Comments
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem;">
                    <input type="checkbox" name="optimize_performance" value="true"> Optimize
                </label>
            </div>
        </div>
        
        <div class="form-group">
            <label for="custom_prompt" style="display: block; margin-bottom: 0.5rem; font-weight: 500;">Custom Instructions (Optional)</label>
            <textarea id="custom_prompt" name="custom_prompt" class="form-control" rows="2" placeholder="E.g., 'Use functional style', 'Make it object-oriented', etc.">{{ custom_prompt or '' }}</textarea>
        </div>
        
        <div style="display: flex; gap: 1rem; margin-top: 2rem;">
            <button type="submit" name="action" value="transform" class="btn" style="flex: 2;">
                🔄 Transform Code
            </button>
            <button type="submit" name="action" value="explain" class="btn btn-secondary" style="flex: 1;">
                📖 Explain
            </button>
        </div>
    </form>
</div>

{% if transformed_code %}
<div class="card">
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
        <h2 style="color: #333;">✅ Transformed Code ({{ target_lang|upper }})</h2>
        <div>
            <button onclick="copyToClipboard('transformed-code')" class="btn" style="margin-right: 0.5rem;">
                📋 Copy
            </button>
            <a href="{{ url_for('download_code', code=transformed_code, lang=target_lang, filename='transformed') }}" class="btn btn-success">
                💾 Download
            </a>
        </div>
    </div>
    
    <div style="position: relative;">
        <pre id="transformed-code" style="background: #f8f9fa; padding: 1.5rem; border-radius: 8px; font-family: 'Courier New', monospace; font-size: 14px; overflow-x: auto; white-space: pre-wrap;">{{ transformed_code }}</pre>
    </div>
    
    {% if transformation_metrics %}
    <div style="margin-top: 1.5rem; padding: 1rem; background: #e7f4e4; border-radius: 5px;">
        <h4 style="color: #2d5016;">📊 Metrics:</h4>
        <ul style="list-style-type: none; padding-left: 0;">
            <li>⏱️ Time: {{ transformation_metrics.time_taken }}s</li>
            <li>📏 Original: {{ transformation_metrics.source_length }} chars</li>
            <li>📏 Transformed: {{ transformation_metrics.target_length }} chars</li>
        </ul>
    </div>
    {% endif %}
</div>
{% endif %}

{% if code_explanation %}
<div class="card">
    <h2 style="margin-bottom: 1rem; color: #333;">📚 Code Explanation</h2>
    <div style="background: #fff3cd; padding: 1.5rem; border-radius: 8px;">
        <pre style="white-space: pre-wrap; font-family: inherit; font-size: 1rem;">{{ code_explanation }}</pre>
    </div>
</div>
{% endif %}

<script>
function copyToClipboard(elementId) {
    const text = document.getElementById(elementId).textContent;
    navigator.clipboard.writeText(text).then(() => {
        alert('Code copied to clipboard!');
    });
}
</script>{% endblock %}''',
    
    'dashboard.html': '''{% extends "base.html" %}
{% block title %}Dashboard - Security Analyzer{% endblock %}
{% block content %}
<div class="dashboard-header">
    <h1 style="color: #333;">Security Dashboard</h1>
    <a href="{{ url_for('analyze_code') }}" class="btn">+ New Analysis</a>
</div>

<div class="card">
    <h2 style="margin-bottom: 1.5rem; color: #333;">📊 Recent Security Analyses</h2>
    {% if analyses %}
    <table>
        <thead>
            <tr>
                <th>Filename</th>
                <th>Issues</th>
                <th>Severity</th>
                <th>Date</th>
                <th>Actions</th>
            </tr>
        </thead>
        <tbody>
            {% for analysis in analyses %}
            <tr>
                <td>{{ analysis.filename }}</td>
                <td>{{ analysis.issues_found }}</td>
                <td>
                    {% if analysis.severity_score >= 75 %}
                        <span class="severity-critical">Critical</span>
                    {% elif analysis.severity_score >= 50 %}
                        <span class="severity-high">High</span>
                    {% else %}
                        <span class="severity-low">Low</span>
                    {% endif %}
                </td>
                <td>{{ analysis.created_at[:10] }}</td>
                <td>
                    <a href="{{ url_for('view_analysis', analysis_id=analysis.id) }}" class="btn">View</a>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    {% else %}
    <p>No security analyses yet.</p>
    {% endif %}
</div>{% endblock %}''',
    
    'results.html': '''{% extends "base.html" %}
{% block title %}Analysis Results{% endblock %}
{% block content %}
<div class="card">
    <h1 style="margin-bottom: 1.5rem; color: #333;">📊 Security Analysis Results</h1>
    <p><strong>File:</strong> {{ filename }}</p>
    <p><strong>Issues Found:</strong> {{ report.total_issues }}</p>
    <p><strong>Severity Score:</strong> {{ report.severity_score }}/100</p>
    
    {% for issue in report.issues %}
    <div class="issue-card issue-{{ issue.severity|lower }}">
        <h3>{{ issue.type }}</h3>
        <p>{{ issue.description }}</p>
        <p><strong>Line {{ issue.line }}:</strong> {{ issue.code_snippet[:100] }}...</p>
        <p><strong>Fix:</strong> {{ issue.mitigation }}</p>
    </div>
    {% endfor %}
</div>{% endblock %}''',
    
    'analyze.html': '''{% extends "base.html" %}
{% block title %}Analyze Code{% endblock %}
{% block content %}
<div class="card">
    <h1 style="margin-bottom: 1.5rem; color: #333;">🔍 Analyze Code Security</h1>
    
    <form method="POST" action="{{ url_for('analyze_code') }}" enctype="multipart/form-data">
        <div class="form-group">
            <label>Upload File:</label>
            <input type="file" name="file" class="form-control">
        </div>
        
        <div class="form-group">
            <label>Or Paste Code:</label>
            <textarea name="code" class="code-editor" placeholder="Paste code here..."></textarea>
        </div>
        
        <button type="submit" class="btn">Analyze</button>
    </form>
</div>{% endblock %}'''
}

# Template Loader
class StringTemplateLoader:
    def __init__(self, templates_dict):
        self.templates = templates_dict
    
    def get_source(self, environment, template):
        if template in self.templates:
            source = self.templates[template]
            return source, None, lambda: True
        raise Exception(f"Template {template} not found!")

app.jinja_loader = StringTemplateLoader(HTML_TEMPLATES)

# ============= DATABASE FUNCTIONS =============
def init_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_admin BOOLEAN DEFAULT 0
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            filename TEXT,
            language TEXT,
            code_hash TEXT,
            issues_found INTEGER,
            severity_score INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            report_data TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vulnerability_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            pattern TEXT,
            description TEXT,
            severity TEXT,
            language TEXT,
            mitigation TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transformations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            source_lang TEXT NOT NULL,
            target_lang TEXT NOT NULL,
            source_code TEXT,
            transformed_code TEXT,
            processing_time REAL,
            success BOOLEAN DEFAULT 1,
            metrics TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('admin',))
    if cursor.fetchone()[0] == 0:
        admin_hash = generate_password_hash('admin123')
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, is_admin)
            VALUES (?, ?, ?, ?)
        ''', ('admin', 'admin@example.com', admin_hash, 1))
    
    cursor.execute('SELECT COUNT(*) FROM vulnerability_patterns')
    if cursor.fetchone()[0] == 0:
        patterns = [
            ('SQL Injection', r'execute\(.*?\+.*?\)', 'SQL injection vulnerability', 'HIGH', 'python', 'Use parameterized queries'),
            ('Hardcoded Password', r'password\s*=\s*["\'][^"\']{4,}["\']', 'Hardcoded password', 'HIGH', 'ALL', 'Use environment variables'),
            ('Command Injection', r'os\.system\(.*?\+.*?\)', 'Command injection', 'CRITICAL', 'python', 'Use subprocess with args list'),
        ]
        cursor.executemany('INSERT INTO vulnerability_patterns VALUES (NULL,?,?,?,?,?,?)', patterns)
    
    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

# ============= AUTHENTICATION =============
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not username or not email or not password:
            flash('All fields required!', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 8:
            flash('Password must be 8+ characters', 'danger')
            return redirect(url_for('register'))
        
        password_hash = generate_password_hash(password)
        
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                          (username, email, password_hash))
            conn.commit()
            flash('Registration successful!', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username/email exists!', 'danger')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = user['is_admin']
            flash('Login successful!', 'success')
            return redirect(url_for('ai_dashboard'))
        else:
            flash('Invalid credentials!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out!', 'info')
    return redirect(url_for('index'))

# ============= MAIN ROUTES =============
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ai/dashboard')
def ai_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            COUNT(*) as total_transformations,
            AVG(processing_time) as avg_transformation_time,
            (COUNT(CASE WHEN success = 1 THEN 1 END) * 100.0 / COUNT(*)) as success_rate
        FROM transformations 
        WHERE user_id = ?
    ''', (session['user_id'],))
    
    stats_row = cursor.fetchone()
    stats = dict(stats_row) if stats_row else {
        'total_transformations': 0,
        'avg_transformation_time': 0,
        'success_rate': 0
    }
    stats['supported_languages'] = len(app.config['SUPPORTED_LANGUAGES'])
    
    cursor.execute('''
        SELECT * FROM transformations 
        WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT 5
    ''', (session['user_id'],))
    
    transformations = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return render_template('ai_dashboard.html',
                         stats=stats,
                         transformations=transformations,
                         username=session['username'])

# ============= AI TRANSFORMER =============
class AICodeTransformer:
    def __init__(self):
        self.ai_service = app.config['AI_SERVICE']
        
        # Enhanced fallback transformations
        self.fallback_transformations = {
            ('python', 'javascript'): {
                'patterns': [
                    (r'print\((.*?)\)', r'console.log(\1)'),
                    (r'def (\w+)\((.*?)\):', r'function \1(\2) {'),
                    (r'class (\w+):', r'class \1 {'),
                    (r'self\.', r'this.'),
                    (r'if (.*?):', r'if (\1) {'),
                    (r'elif (.*?):', r'else if (\1) {'),
                    (r'else:', r'} else {'),
                    (r'for (\w+) in range\((.*?)\):', r'for (let \1 = 0; \1 < \2; \1++) {'),
                    (r'for (\w+) in (\w+):', r'for (let \1 of \2) {'),
                    (r'# (.*)', r'// \1'),
                    (r'len\((\w+)\)', r'\1.length'),
                    (r'True', r'true'),
                    (r'False', r'false'),
                    (r'None', r'null'),
                    (r'"""(.*?)"""', r'/*\1*/'),
                ],
                'post_process': lambda code: code + '\n}' if 'function' in code else code
            },
            ('python', 'java'): {
                'patterns': [
                    (r'print\((.*?)\)', r'System.out.println(\1);'),
                    (r'def (\w+)\((.*?)\):', r'public static void \1(\2) {'),
                    (r'class (\w+):', r'public class \1 {'),
                    (r'self\.(\w+)', r'this.\1'),
                    (r'def __init__\(self(.*?)\):', r'public \1 {'),
                    (r'if (.*?):', r'if (\1) {'),
                    (r'elif (.*?):', r'else if (\1) {'),
                    (r'else:', r'} else {'),
                    (r'for (\w+) in range\((.*?)\):', r'for (int \1 = 0; \1 < \2; \1++) {'),
                    (r'# (.*)', r'// \1'),
                    (r'True', r'true'),
                    (r'False', r'false'),
                    (r'None', r'null'),
                ],
                'post_process': lambda code: 'public class Main {\n' + code + '\n}' if 'class' not in code else code
            },
            ('python', 'cpp'): {
                'patterns': [
                    (r'print\((.*?)\)', r'cout << \1 << endl;'),
                    (r'def (\w+)\((.*?)\):', r'void \1(\2) {'),
                    (r'class (\w+):', r'class \1 {'),
                    (r'def __init__\(self(.*?)\):', r'\1 {'),
                    (r'self\.(\w+)', r'this->\1'),
                    (r'if (.*?):', r'if (\1) {'),
                    (r'elif (.*?):', r'else if (\1) {'),
                    (r'else:', r'} else {'),
                    (r'for (\w+) in range\((.*?)\):', r'for (int \1 = 0; \1 < \2; \1++) {'),
                    (r'#include <iostream>', r'#include <iostream>\nusing namespace std;'),
                    (r'# (.*)', r'// \1'),
                    (r'True', r'true'),
                    (r'False', r'false'),
                ],
                'post_process': lambda code: '#include <iostream>\nusing namespace std;\n\n' + code if '#' not in code else code
            },
            ('javascript', 'python'): {
                'patterns': [
                    (r'console\.log\((.*?)\);?', r'print(\1)'),
                    (r'function (\w+)\((.*?)\)\s*{', r'def \1(\2):'),
                    (r'class (\w+)\s*{', r'class \1:'),
                    (r'this\.', r'self.'),
                    (r'if \((.*?)\)\s*{', r'if \1:'),
                    (r'} else if \((.*?)\)\s*{', r'elif \1:'),
                    (r'} else\s*{', r'else:'),
                    (r'for \(let (\w+) = 0; \1 < (.*?); \1\+\+\)\s*{', r'for \1 in range(\2):'),
                    (r'for \(let (\w+) of (.*?)\)\s*{', r'for \1 in \2:'),
                    (r'// (.*)', r'# \1'),
                    (r'true', r'True'),
                    (r'false', r'False'),
                    (r'null', r'None'),
                    (r'/\*(.*?)\*/', r'"""\1"""'),
                ],
                'post_process': lambda code: code.replace('{\n', ':').replace('\n}', '')
            },
            ('java', 'python'): {
                'patterns': [
                    (r'System\.out\.println\((.*?)\);', r'print(\1)'),
                    (r'public static void (\w+)\((.*?)\)\s*{', r'def \1(\2):'),
                    (r'public class (\w+)\s*{', r'class \1:'),
                    (r'this\.', r'self.'),
                    (r'if \((.*?)\)\s*{', r'if \1:'),
                    (r'} else if \((.*?)\)\s*{', r'elif \1:'),
                    (r'} else\s*{', r'else:'),
                    (r'for \(int (\w+) = 0; \1 < (.*?); \1\+\+\)\s*{', r'for \1 in range(\2):'),
                    (r'// (.*)', r'# \1'),
                    (r'true', r'True'),
                    (r'false', r'False'),
                    (r'null', r'None'),
                ],
                'post_process': lambda code: code.replace('{\n', ':').replace('\n}', '')
            },
            ('cpp', 'python'): {
                'patterns': [
                    (r'cout << (.*?) << endl;', r'print(\1)'),
                    (r'void (\w+)\((.*?)\)\s*{', r'def \1(\2):'),
                    (r'class (\w+)\s*{', r'class \1:'),
                    (r'this->', r'self.'),
                    (r'if \((.*?)\)\s*{', r'if \1:'),
                    (r'} else if \((.*?)\)\s*{', r'elif \1:'),
                    (r'} else\s*{', r'else:'),
                    (r'for \(int (\w+) = 0; \1 < (.*?); \1\+\+\)\s*{', r'for \1 in range(\2):'),
                    (r'// (.*)', r'# \1'),
                    (r'true', r'True'),
                    (r'false', r'False'),
                ],
                'post_process': lambda code: code.replace('{\n', ':').replace('\n}', '').replace('#include <iostream>\nusing namespace std;', '')
            }
        }
    
    def call_ai_service(self, prompt: str, system_prompt: str = "") -> str:
        if self.ai_service == 'openai' and app.config['OPENAI_API_KEY']:
            return self._call_openai(prompt, system_prompt)
        elif self.ai_service == 'ollama':
            return self._call_ollama(prompt)
        else:
            return self._fallback_transformation(prompt)
    
    def _call_openai(self, prompt: str, system_prompt: str) -> str:
        try:
            headers = {
                'Authorization': f'Bearer {app.config["OPENAI_API_KEY"]}',
                'Content-Type': 'application/json'
            }
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            data = {
                "model": app.config["OPENAI_MODEL"],
                "messages": messages,
                "temperature": 0.2,
                "max_tokens": 2000
            }
            
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                return f"Error: API returned status {response.status_code}"
                
        except Exception as e:
            return f"OpenAI API error: {str(e)}"
    
    def _call_ollama(self, prompt: str) -> str:
        try:
            data = {
                "model": app.config["OLLAMA_MODEL"],
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(
                app.config["OLLAMA_URL"],
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()['response']
            else:
                return f"Ollama error: {response.status_code}"
                
        except Exception as e:
            return f"Ollama error: {str(e)}"
    
    def _fallback_transformation(self, prompt: str) -> str:
        # Parse source and target languages from prompt
        source_lang = "python"
        target_lang = "javascript"
        
        # Try to extract languages from prompt
        lines = prompt.split('\n')
        for line in lines:
            if "Convert this" in line and "code to" in line:
                line = line.lower()
                parts = line.split('convert this')
                if len(parts) > 1:
                    remaining = parts[1]
                    lang_parts = remaining.split('code to')
                    if len(lang_parts) == 2:
                        source_lang = lang_parts[0].strip()
                        target_lang = lang_parts[1].strip().split()[0].rstrip(':')
        
        # Extract code from prompt
        code_start = prompt.find('```')
        if code_start != -1:
            code_end = prompt.find('```', code_start + 3)
            if code_end != -1:
                code = prompt[code_start + 3:code_end].strip()
                # Remove language identifier from code block
                if code.startswith(source_lang):
                    code = code[len(source_lang):].strip()
                elif '\n' in code:
                    code = code[code.find('\n')+1:]
            else:
                code = prompt
        else:
            code = prompt
        
        # Apply fallback transformation
        key = (source_lang, target_lang)
        if key in self.fallback_transformations:
            transformed_code = code
            for pattern, replacement in self.fallback_transformations[key]['patterns']:
                try:
                    transformed_code = re.sub(pattern, replacement, transformed_code, flags=re.MULTILINE)
                except:
                    continue
            
            # Apply post-processing
            post_process = self.fallback_transformations[key]['post_process']
            transformed_code = post_process(transformed_code)
            
            return f"""```{target_lang}
// AI Transformation (Fallback Mode)
// Note: This is a basic transformation. For better results, set up OpenAI API or Ollama.

{transformed_code}
```"""
        else:
            # Generic fallback for unsupported pairs
            return f"""```{target_lang}
// AI Transformation Service
// To enable full AI transformation:

// Option 1: Set up OpenAI API:
// 1. Get API key from https://platform.openai.com
// 2. Set environment variable: export OPENAI_API_KEY="your-key"

// Option 2: Set up Ollama (local):
// 1. Install from https://ollama.ai
// 2. Run: ollama pull codellama
// 3. Change AI_SERVICE to 'ollama' in config

// Original code ({source_lang}):
{code}

// Basic structure for {target_lang}:
// Your {source_lang} code would be transformed here with proper syntax.
// This requires AI service configuration.
```"""
    
    def transform_code(self, source_code: str, source_lang: str, target_lang: str, options: Dict) -> Dict:
        start_time = datetime.now()
        
        # FIXED: Using string concatenation instead of problematic f-strings
        user_prompt = "Convert this " + source_lang + " code to " + target_lang + ":\n\n"
        user_prompt += "```" + source_lang + "\n"
        user_prompt += source_code + "\n"
        user_prompt += "```\n\n"
        user_prompt += "Additional requirements:\n"
        user_prompt += "- Maintain exact functionality\n"
        user_prompt += "- Use " + target_lang + " best practices\n"
        
        if options.get('add_comments'):
            user_prompt += "- Add meaningful comments\n"
        if options.get('humanize_code'):
            user_prompt += "- Optimize for readability\n"
        if options.get('optimize_performance'):
            user_prompt += "- Optimize for performance\n"
        
        custom_prompt = options.get('custom_prompt', '')
        if custom_prompt:
            user_prompt += "- " + custom_prompt + "\n"
        
        user_prompt += "\nReturn ONLY the code in ```" + target_lang + "``` code block."
        
        system_prompt = "You are an expert code translator. Convert " + source_lang + " code to " + target_lang + ".\n"
        system_prompt += "Maintain exact functionality. Use " + target_lang + " best practices.\n"
        system_prompt += "Return ONLY the transformed code in a code block."
        
        # Call AI service
        response = self.call_ai_service(user_prompt, system_prompt)
        
        # Extract code from response
        transformed_code = response
        if '```' in response:
            lines = response.split('\n')
            code_lines = []
            in_code = False
            for line in lines:
                stripped = line.strip()
                if stripped.startswith('```'):
                    if in_code:
                        break
                    in_code = True
                    continue
                if in_code:
                    code_lines.append(line)
            transformed_code = '\n'.join(code_lines)
        
        # Clean up the code
        transformed_code = transformed_code.strip()
        code_start_marker = '```' + target_lang
        if transformed_code.startswith(code_start_marker):
            transformed_code = transformed_code[len(code_start_marker):].strip()
        if transformed_code.endswith('```'):
            transformed_code = transformed_code[:-3].strip()
        
        time_taken = (datetime.now() - start_time).total_seconds()
        
        return {
            'transformed_code': transformed_code,
            'source_language': source_lang,
            'target_language': target_lang,
            'source_length': len(source_code),
            'target_length': len(transformed_code),
            'time_taken': round(time_taken, 2),
            'success': len(transformed_code.strip()) > 10
        }
    
    def explain_code(self, code: str, language: str) -> str:
        # FIXED: Using string concatenation instead of f-string
        prompt = "Explain this " + language + " code in detail:\n\n"
        prompt += "```" + language + "\n"
        prompt += code + "\n"
        prompt += "```\n\n"
        prompt += "Provide:\n"
        prompt += "1. What the code does\n"
        prompt += "2. Key functions and their purposes\n"
        prompt += "3. Algorithm/logic explanation\n"
        prompt += "4. Potential improvements\n"
        prompt += "5. Time/space complexity if applicable\n\n"
        prompt += "Use simple, clear language suitable for developers."
        
        system_prompt = "You are a coding instructor who explains complex code in simple terms."
        
        return self.call_ai_service(prompt, system_prompt)

@app.route('/transform', methods=['GET', 'POST'])
def transform_code():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        source_code = request.form.get('source_code', '').strip()
        source_lang = request.form.get('source_language', 'python')
        target_lang = request.form.get('target_language', 'javascript')
        action = request.form.get('action', 'transform')
        
        options = {
            'humanize_code': request.form.get('humanize_code') == 'true',
            'add_comments': request.form.get('add_comments') == 'true',
            'optimize_performance': request.form.get('optimize_performance') == 'true',
            'custom_prompt': request.form.get('custom_prompt', '')
        }
        
        if not source_code:
            flash('Please provide code!', 'danger')
            return redirect(url_for('transform_code'))
        
        transformer = AICodeTransformer()
        result = None
        explanation = None
        
        if action == 'transform':
            result = transformer.transform_code(source_code, source_lang, target_lang, options)
            
            # Store in database
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO transformations 
                (user_id, source_lang, target_lang, source_code, transformed_code, 
                 processing_time, success, metrics)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (session['user_id'], source_lang, target_lang, source_code,
                  result['transformed_code'], result['time_taken'], 
                  result['success'], json.dumps(result)))
            conn.commit()
            conn.close()
            
            if result['success']:
                flash('Transformation successful!', 'success')
            else:
                flash('Transformation completed with limitations. Check configuration for AI features.', 'warning')
        
        elif action == 'explain':
            explanation = transformer.explain_code(source_code, source_lang)
            flash('Explanation generated!', 'success')
        
        languages = list(app.config['SUPPORTED_LANGUAGES'].items())
        return render_template('transform.html',
                             languages=languages,
                             source_code=source_code,
                             source_lang=source_lang,
                             target_lang=target_lang,
                             transformed_code=result['transformed_code'] if result else None,
                             transformation_metrics=result if result else None,
                             code_explanation=explanation,
                             custom_prompt=options['custom_prompt'])
    
    # GET request
    source_lang = request.args.get('from', 'python')
    target_lang = request.args.get('to', 'javascript')
    languages = list(app.config['SUPPORTED_LANGUAGES'].items())
    
    return render_template('transform.html',
                         languages=languages,
                         source_lang=source_lang,
                         target_lang=target_lang)

@app.route('/humanize', methods=['GET'])
def humanize_code():
    return redirect(url_for('transform_code'))

@app.route('/explain', methods=['GET'])
def explain_code():
    return redirect(url_for('transform_code'))

@app.route('/optimize', methods=['GET'])
def optimize_code():
    return redirect(url_for('transform_code'))

@app.route('/download/code')
def download_code():
    code = request.args.get('code', '')
    lang = request.args.get('lang', 'txt')
    filename = request.args.get('filename', 'code')
    
    extensions = {
        'python': 'py', 'javascript': 'js', 'typescript': 'ts',
        'java': 'java', 'cpp': 'cpp', 'c': 'c',
        'csharp': 'cs', 'php': 'php', 'ruby': 'rb',
        'go': 'go', 'rust': 'rs', 'swift': 'swift',
        'kotlin': 'kt'
    }
    
    ext = extensions.get(lang, 'txt')
    
    # Create response
    response = app.response_class(
        response=code,
        status=200,
        mimetype='text/plain'
    )
    response.headers.set('Content-Disposition', 'attachment', filename=f'{filename}.{ext}')
    return response

# ============= SECURITY ANALYZER =============
class CodeAnalyzer:
    def __init__(self, code: str, language: str = 'python'):
        self.code = code
        self.language = language
        self.issues = []
    
    def detect_vulnerabilities(self):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM vulnerability_patterns WHERE language = ? OR language = "ALL"', (self.language,))
        patterns = cursor.fetchall()
        conn.close()
        
        for pattern in patterns:
            matches = re.finditer(pattern['pattern'], self.code, re.IGNORECASE)
            for match in matches:
                line_num = self.code[:match.start()].count('\n') + 1
                self.issues.append({
                    'type': pattern['name'],
                    'description': pattern['description'],
                    'severity': pattern['severity'],
                    'line': line_num,
                    'code_snippet': self.code.split('\n')[line_num-1][:100] if line_num <= len(self.code.split('\n')) else '',
                    'mitigation': pattern['mitigation']
                })
        
        return self.issues
    
    def generate_report(self):
        severity_score = min(len(self.issues) * 10, 100)
        return {
            'total_issues': len(self.issues),
            'severity_score': severity_score,
            'issues': self.issues,
            'timestamp': datetime.now().isoformat()
        }

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM analyses WHERE user_id = ? ORDER BY created_at DESC LIMIT 10', (session['user_id'],))
    analyses = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return render_template('dashboard.html', analyses=analyses)

@app.route('/analyze', methods=['GET', 'POST'])
def analyze_code():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        code = ''
        filename = 'pasted_code.py'
        
        if 'file' in request.files:
            file = request.files['file']
            if file.filename != '':
                filename = secure_filename(file.filename)
                code = file.read().decode('utf-8')
        
        if not code and 'code' in request.form:
            code = request.form['code']
        
        if not code:
            flash('No code provided!', 'danger')
            return redirect(url_for('analyze_code'))
        
        analyzer = CodeAnalyzer(code)
        issues = analyzer.detect_vulnerabilities()
        report = analyzer.generate_report()
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO analyses (user_id, filename, issues_found, severity_score, report_data)
            VALUES (?, ?, ?, ?, ?)
        ''', (session['user_id'], filename, report['total_issues'], report['severity_score'], json.dumps(report)))
        analysis_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return render_template('results.html', report=report, analysis_id=analysis_id, filename=filename)
    
    return render_template('analyze.html')

@app.route('/analysis/<int:analysis_id>')
def view_analysis(analysis_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM analyses WHERE id = ? AND user_id = ?', (analysis_id, session['user_id']))
    analysis = cursor.fetchone()
    conn.close()
    
    if analysis:
        report = json.loads(analysis['report_data'])
        return render_template('results.html', report=report, analysis_id=analysis['id'], filename=analysis['filename'])
    
    flash('Analysis not found!', 'danger')
    return redirect(url_for('dashboard'))

# ============= ADMIN DASHBOARD =============
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required!', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total_users FROM users')
    total_users = cursor.fetchone()['total_users']
    
    cursor.execute('SELECT COUNT(*) as total_analyses FROM analyses')
    total_analyses = cursor.fetchone()['total_analyses']
    
    cursor.execute('SELECT COUNT(*) as total_transformations FROM transformations')
    total_transformations = cursor.fetchone()['total_transformations']
    
    conn.close()
    
    return f'''
    <div class="card">
        <h1>Admin Dashboard</h1>
        <p>Total Users: {total_users}</p>
        <p>Total Analyses: {total_analyses}</p>
        <p>Total Transformations: {total_transformations}</p>
        <a href="/">Back to Home</a>
    </div>
    '''

# ============= UTILITY ROUTES =============
@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.errorhandler(404)
def not_found(error):
    return '<h1>404 - Page Not Found</h1><p><a href="/">Go Home</a></p>', 404

@app.errorhandler(500)
def internal_error(error):
    return '<h1>500 - Server Error</h1><p>Something went wrong.</p>', 500

# ============= INITIALIZATION =============
# Always run init on startup (works with gunicorn too)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['SESSION_FILE_DIR'], exist_ok=True)
init_db()

if __name__ == '__main__':
    
    
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)