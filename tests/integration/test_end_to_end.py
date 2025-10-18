"""
End-to-end integration tests.
"""

import pytest
from unittest.mock import Mock, patch

from src.data_pipeline_agents.workflows import BasicRoutingWorkflow
from src.data_pipeline_agents.cli import execute_basic_workflow


class TestEndToEndWorkflow:
    """Test complete end-to-end workflows."""
    
    @patch('src.data_pipeline_agents.agents.AgentRegistry.get_agent')
    @patch('src.data_pipeline_agents.workflows.simple_routing.ChatOpenAI')
    def test_basic_workflow_execution(self, mock_chat_openai, mock_get_agent, mock_settings):
        """Test basic workflow from query to response."""
        # Setup mock agent
        mock_agent = Mock()
        mock_agent.invoke.return_value = {"output": "Query executed successfully"}
        mock_get_agent.return_value = mock_agent
        
        # Setup mock router
        mock_llm = Mock()
        mock_result = Mock()
        mock_result.destination = "DataAnalyst"
        mock_llm.invoke.return_value = mock_result
        mock_chat_openai.return_value.with_structured_output.return_value = mock_llm
        
        workflow = BasicRoutingWorkflow()
        result = workflow.execute("Show me customer data")
        
        assert result["workflow_complete"] is True
        assert len(result["results"]) > 0
        assert result["results"][0]["agent"] == "DataAnalyst"
    
    @patch('builtins.print')
    @patch('src.data_pipeline_agents.workflows.BasicRoutingWorkflow')
    def test_cli_basic_workflow(self, mock_workflow_class, mock_print, mock_settings):
        """Test CLI basic workflow execution."""
        # Setup mock workflow
        mock_workflow = Mock()
        mock_result = {
            "results": [
                {"agent": "DataAnalyst", "content": "Test response", "step": 1}
            ]
        }
        mock_workflow.execute.return_value = mock_result
        mock_workflow_class.return_value = mock_workflow
        
        # Execute CLI function
        execute_basic_workflow("Test query")
        
        # Verify workflow was called
        mock_workflow.execute.assert_called_once_with("Test query")
        
        # Verify output was printed
        mock_print.assert_called()


class TestAgentIntegration:
    """Test agent integration with tools and database."""
    
    @pytest.mark.skip(reason="Requires actual database connection")
    def test_data_analyst_with_real_database(self):
        """Test Data Analyst with real database (skip by default)."""
        # This test would require actual database setup
        # Only run in specific test environments
        pass
    
    @patch('src.data_pipeline_agents.config.database.get_db_connection')
    def test_agent_tool_integration(self, mock_db_connection, mock_settings):
        """Test agent integration with tools."""
        # Mock database connection
        mock_cursor = Mock()
        mock_cursor.fetchall.return_value = [("Customer1", 1000), ("Customer2", 2000)]
        mock_connection = Mock()
        mock_connection.cursor.return_value.__enter__.return_value = mock_cursor
        mock_db_connection.return_value = mock_connection
        
        # This would test actual tool execution
        # Implementation depends on specific tool structure