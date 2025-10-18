"""
Configuration module for data pipeline agents.

Provides centralized configuration management with validation and type safety.
"""

from .settings import (
    Settings,
    DatabaseSettings,
    OpenAISettings,
    StreamlitSettings,
    LangSmithSettings,
    get_settings,
    validate_settings,
    settings
)

from .database import (
    get_db_connection,
    get_connection,
    return_connection,
    initialize_connection_pool,
    close_connection_pool,
    test_connection,
    get_db_connection_legacy  # For backward compatibility
)

__all__ = [
    # Settings
    "Settings",
    "DatabaseSettings", 
    "OpenAISettings",
    "StreamlitSettings",
    "LangSmithSettings",
    "get_settings",
    "validate_settings",
    "settings",
    
    # Database
    "get_db_connection",
    "get_connection",
    "return_connection",
    "initialize_connection_pool",
    "close_connection_pool", 
    "test_connection",
    "get_db_connection_legacy",
]