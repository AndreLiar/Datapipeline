"""
Unit tests for configuration system.
"""

import pytest
import os
from unittest.mock import patch

from src.data_pipeline_agents.config.settings import Settings, OpenAIConfig, DatabaseConfig


class TestSettings:
    """Test the Settings configuration."""
    
    def test_settings_from_env(self):
        """Test loading settings from environment variables."""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "OPENAI_MODEL": "gpt-4",
            "OPENAI_TEMPERATURE": "0.5",
            "DATABASE_HOST": "localhost",
            "DATABASE_PORT": "5432",
            "DATABASE_NAME": "test_db",
            "DATABASE_USER": "test_user",
            "DATABASE_PASSWORD": "test_pass"
        }
        
        with patch.dict(os.environ, env_vars):
            settings = Settings()
            
            assert settings.openai.api_key == "test-key"
            assert settings.openai.model == "gpt-4"
            assert settings.openai.temperature == 0.5
            assert settings.database.host == "localhost"
            assert settings.database.port == 5432
            assert settings.database.database == "test_db"
    
    def test_settings_validation(self):
        """Test settings validation."""
        # Test invalid temperature
        with pytest.raises(ValueError):
            OpenAIConfig(
                api_key="test-key",
                model="gpt-4",
                temperature=2.0  # Invalid: > 1.0
            )
        
        # Test invalid port
        with pytest.raises(ValueError):
            DatabaseConfig(
                host="localhost",
                port=70000,  # Invalid: > 65535
                database="test_db",
                username="test_user",
                password="test_pass"
            )
    
    def test_openai_config_defaults(self):
        """Test OpenAI configuration defaults."""
        config = OpenAIConfig(api_key="test-key")
        
        assert config.model == "gpt-4"
        assert config.temperature == 0.0
    
    def test_database_config_defaults(self):
        """Test Database configuration defaults."""
        config = DatabaseConfig(
            host="localhost",
            database="test_db",
            username="test_user",
            password="test_pass"
        )
        
        assert config.port == 5432