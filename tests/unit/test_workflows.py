"""
Unit tests for workflow orchestration.
"""

import pytest
from unittest.mock import Mock, patch

from src.data_pipeline_agents.workflows import SimpleRouter, CollaborativeWorkflow, BasicRoutingWorkflow


class TestSimpleRouter:
    """Test the SimpleRouter class."""
    
    def test_router_initialization(self, mock_settings):
        """Test router initialization."""
        with patch('src.data_pipeline_agents.workflows.simple_routing.ChatOpenAI'):
            router = SimpleRouter()
            assert router is not None
    
    @patch('src.data_pipeline_agents.workflows.simple_routing.ChatOpenAI')
    def test_route_query(self, mock_chat_openai, mock_settings):
        """Test query routing."""
        # Mock the structured LLM response
        mock_llm = Mock()
        mock_result = Mock()
        mock_result.destination = "DataAnalyst"
        mock_llm.invoke.return_value = mock_result
        
        mock_chat_openai.return_value.with_structured_output.return_value = mock_llm
        
        router = SimpleRouter()
        destination = router.route_query("Show me sales data")
        
        assert destination == "DataAnalyst"
    
    @patch('src.data_pipeline_agents.agents.AgentRegistry.get_agent')
    @patch('src.data_pipeline_agents.workflows.simple_routing.ChatOpenAI')
    def test_execute_query(self, mock_chat_openai, mock_get_agent, mock_settings):
        """Test query execution."""
        # Setup mocks
        mock_agent = Mock()
        mock_agent.invoke.return_value = {"output": "Test response"}
        mock_get_agent.return_value = mock_agent
        
        mock_llm = Mock()
        mock_result = Mock()
        mock_result.destination = "DataAnalyst"
        mock_llm.invoke.return_value = mock_result
        mock_chat_openai.return_value.with_structured_output.return_value = mock_llm
        
        router = SimpleRouter()
        result = router.execute_query("Test query")
        
        assert result["agent"] == "DataAnalyst"
        assert result["output"] == "Test response"


class TestCollaborativeWorkflow:
    """Test the CollaborativeWorkflow class."""
    
    @patch('src.data_pipeline_agents.workflows.collaborative.SimpleRouter')
    def test_workflow_initialization(self, mock_router, mock_settings):
        """Test collaborative workflow initialization."""
        workflow = CollaborativeWorkflow()
        assert workflow is not None
        assert workflow.router is not None
    
    @patch('src.data_pipeline_agents.agents.AgentRegistry.get_agent')
    @patch('src.data_pipeline_agents.workflows.collaborative.SimpleRouter')
    def test_execute_agent_node(self, mock_router, mock_get_agent, mock_settings):
        """Test agent node execution."""
        # Setup mock agent
        mock_agent = Mock()
        mock_agent.invoke.return_value = {"output": "Test response"}
        mock_get_agent.return_value = mock_agent
        
        workflow = CollaborativeWorkflow()
        
        # Mock state
        state = {
            "messages": [Mock(content="Test query")],
            "task_results": {}
        }
        
        result = workflow._execute_agent_node("DataAnalyst", state)
        
        assert "messages" in result
        assert "task_results" in result
        assert "next_agent" in result


class TestBasicRoutingWorkflow:
    """Test the BasicRoutingWorkflow class."""
    
    @patch('src.data_pipeline_agents.workflows.basic_routing.SimpleRouter')
    def test_workflow_initialization(self, mock_router, mock_settings):
        """Test basic routing workflow initialization."""
        workflow = BasicRoutingWorkflow()
        assert workflow is not None
        assert workflow.router is not None
    
    @patch('src.data_pipeline_agents.agents.AgentRegistry.get_agent')
    @patch('src.data_pipeline_agents.workflows.basic_routing.SimpleRouter')
    def test_execute_agent_node(self, mock_router, mock_get_agent, mock_settings):
        """Test agent node execution in basic workflow."""
        # Setup mock agent
        mock_agent = Mock()
        mock_agent.invoke.return_value = {"output": "Test response"}
        mock_get_agent.return_value = mock_agent
        
        workflow = BasicRoutingWorkflow()
        
        # Mock state
        state = {
            "messages": [Mock(content="Test query")]
        }
        
        result = workflow._execute_agent_node("DataAnalyst", state)
        
        assert "messages" in result
        assert len(result["messages"]) == 1