"""
API module for Data Pipeline Agents
Provides REST API endpoints for agent management and workflow orchestration
"""

from .main import app, create_app
from .routes import *

__all__ = ["app", "create_app"]