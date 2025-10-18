"""
FastAPI-based web interface for Data Pipeline Agents
Production-ready dashboard with real-time monitoring
"""

from .dashboard import create_dashboard_app

__all__ = ["create_dashboard_app"]