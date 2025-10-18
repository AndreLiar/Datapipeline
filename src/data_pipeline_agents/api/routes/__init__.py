"""
API routes for Data Pipeline Agents
Provides RESTful endpoints for all system functionality
"""

from . import auth, workflows, agents, system, templates

__all__ = ["auth", "workflows", "agents", "system", "templates"]