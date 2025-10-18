"""
Data Scientist agent implementation.
"""

from typing import List
from langchain.tools import BaseTool

from ..base_agent import BaseAgent, AgentCapability, AgentRegistry
from ...tools.database.queries import execute_sql
from ...tools.database.operations import get_data_as_dataframe
from ...tools.analytics.ml_models import (
    train_purchase_prediction_model,
    build_advanced_ml_model
)
from ...tools.analytics.eda import perform_exploratory_data_analysis
from ...tools.analytics.clustering import perform_clustering_analysis
from ...tools.analytics.statistics import advanced_statistical_analysis
from ...tools.visualization.dashboards import create_interactive_dashboard
from .prompts import DATA_SCIENTIST_PROMPT, DATA_SCIENTIST_DESCRIPTION


class DataScientistAgent(BaseAgent):
    """
    Data Scientist agent for machine learning, statistical analysis, and visualization.
    
    Capabilities:
    - Exploratory data analysis with automated insights
    - Advanced machine learning modeling with cross-validation
    - Customer segmentation and clustering analysis
    - Statistical hypothesis testing and analysis
    - Interactive dashboard creation
    - Predictive modeling for business use cases
    """
    
    def __init__(self):
        super().__init__(
            name="DataScientist",
            description=DATA_SCIENTIST_DESCRIPTION,
            tools=self.get_tools(),
            prompt_template=self.get_prompt_template()
        )
        
        # Register capabilities
        self.capabilities = [
            AgentCapability.SQL_EXECUTION,
            AgentCapability.MACHINE_LEARNING,
            AgentCapability.STATISTICAL_ANALYSIS,
            AgentCapability.CLUSTERING,
            AgentCapability.INTERACTIVE_DASHBOARDS,
            AgentCapability.DATA_VISUALIZATION
        ]
    
    def get_prompt_template(self) -> str:
        """Get the Data Scientist prompt template."""
        return DATA_SCIENTIST_PROMPT
    
    def get_tools(self) -> List[BaseTool]:
        """Get the Data Scientist tools."""
        return [
            get_data_as_dataframe,
            train_purchase_prediction_model,
            execute_sql,
            perform_exploratory_data_analysis,
            build_advanced_ml_model,
            perform_clustering_analysis,
            create_interactive_dashboard,
            advanced_statistical_analysis
        ]


def create_data_scientist_agent() -> DataScientistAgent:
    """
    Factory function to create and register a Data Scientist agent.
    
    Returns:
        DataScientistAgent: Configured Data Scientist agent instance
    """
    agent = DataScientistAgent()
    AgentRegistry.register(agent)
    return agent


# For backward compatibility with existing code
def create_data_scientist_agent_legacy():
    """Legacy function for backward compatibility."""
    return create_data_scientist_agent()._agent_executor