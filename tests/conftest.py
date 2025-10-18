"""
Pytest configuration and shared fixtures.
"""

import os
import sys
import pytest
from unittest.mock import Mock, patch

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


@pytest.fixture
def mock_openai():
    """Mock OpenAI API calls."""
    with patch('openai.ChatCompletion.create') as mock:
        mock.return_value.choices = [Mock(message=Mock(content="Mocked response"))]
        yield mock


@pytest.fixture
def mock_database():
    """Mock database connection."""
    with patch('src.data_pipeline_agents.config.database.get_db_connection') as mock:
        # Create a mock connection with cursor
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock.return_value = mock_conn
        yield mock_cursor


@pytest.fixture
def sample_query():
    """Sample query for testing."""
    return "Show me the top 5 customers by revenue"


@pytest.fixture
def sample_agent_response():
    """Sample agent response for testing."""
    return {
        "input": "test query",
        "output": "test response"
    }


@pytest.fixture
def mock_settings():
    """Mock settings configuration."""
    from src.data_pipeline_agents.config.settings import Settings, OpenAIConfig, DatabaseConfig
    
    return Settings(
        openai=OpenAIConfig(
            api_key="test-api-key",
            model="gpt-4",
            temperature=0.0
        ),
        database=DatabaseConfig(
            host="localhost",
            port=5432,
            database="test_db",
            username="test_user",
            password="test_pass"
        )
    )


@pytest.fixture(autouse=True)
def mock_env_settings(mock_settings):
    """Auto-use mock settings for all tests."""
    with patch('src.data_pipeline_agents.config.get_settings', return_value=mock_settings):
        yield mock_settings