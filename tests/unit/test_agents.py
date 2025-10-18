"""
Unit tests for agent implementations.
"""

import pytest
from unittest.mock import Mock, patch

from src.data_pipeline_agents.agents import AgentRegistry
from src.data_pipeline_agents.agents.base_agent import BaseAgent


class TestAgentRegistry:
    """Test the AgentRegistry class."""
    
    def test_registry_initialization(self):
        """Test that registry initializes correctly."""
        # The registry should be able to initialize
        assert AgentRegistry._agents is not None
    
    def test_get_agent_data_analyst(self, mock_settings):
        """Test getting Data Analyst agent."""
        with patch('src.data_pipeline_agents.agents.data_analyst.agent.create_data_analyst_agent') as mock_create:
            mock_agent = Mock()
            mock_create.return_value = mock_agent
            
            agent = AgentRegistry.get_agent("DataAnalyst")
            assert agent is not None
    
    def test_get_agent_invalid_name(self):
        """Test getting agent with invalid name."""
        agent = AgentRegistry.get_agent("InvalidAgent")
        assert agent is None
    
    def test_list_available_agents(self):
        """Test listing available agents."""
        agents = AgentRegistry.list_available_agents()
        expected_agents = ["DataAnalyst", "DataEngineer", "DataScientist"]
        
        for agent in expected_agents:
            assert agent in agents


class TestBaseAgent:
    """Test the BaseAgent class."""
    
    def test_base_agent_initialization(self, mock_settings):
        """Test BaseAgent initialization."""
        agent = BaseAgent("TestAgent", "Test agent for testing")
        
        assert agent.name == "TestAgent"
        assert agent.description == "Test agent for testing"
        assert agent.llm is not None
    
    def test_base_agent_invoke_not_implemented(self, mock_settings):
        """Test that BaseAgent invoke raises NotImplementedError."""
        agent = BaseAgent("TestAgent", "Test agent")
        
        with pytest.raises(NotImplementedError):
            agent.invoke({"input": "test"})
    
    @patch('src.data_pipeline_agents.agents.base_agent.ChatOpenAI')
    def test_base_agent_llm_configuration(self, mock_chat_openai, mock_settings):
        """Test that LLM is configured correctly."""
        BaseAgent("TestAgent", "Test agent")
        
        # Verify ChatOpenAI was called with correct parameters
        mock_chat_openai.assert_called_with(
            model=mock_settings.openai.model,
            temperature=mock_settings.openai.temperature,
            api_key=mock_settings.openai.api_key
        )