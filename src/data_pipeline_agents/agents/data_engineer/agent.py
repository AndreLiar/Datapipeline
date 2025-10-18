"""
Data Engineer agent implementation.
"""

from typing import List
from langchain.tools import BaseTool

from ..base_agent import BaseAgent, AgentCapability, AgentRegistry
from ...tools.database.operations import insert_customers_from_csv
from ...tools.database.queries import execute_sql
from ...tools.engineering.quality import data_quality_assessment
from ...tools.engineering.transformations import bulk_data_transform
from ...tools.engineering.pipelines import create_data_pipeline
from ...tools.engineering.monitoring import (
    schedule_data_backup,
    monitor_data_changes,
    optimize_table_performance
)
from ...tools.engineering.clickhouse_warehouse import (
    extract_to_clickhouse,
    bulk_load_to_warehouse,
    create_analytical_tables,
    warehouse_data_quality_check,
    optimize_warehouse_table
)
from .prompts import DATA_ENGINEER_PROMPT, DATA_ENGINEER_DESCRIPTION


class DataEngineerAgent(BaseAgent):
    """
    Data Engineer agent for data pipeline management, quality, and optimization.
    
    Capabilities:
    - Data quality assessment and monitoring
    - ETL pipeline creation and management
    - Data transformations and cleaning
    - Backup and restore operations
    - Performance optimization and tuning
    - Data monitoring and alerting
    - ClickHouse data warehouse operations
    - Raw data extraction and loading (E&L)
    - Analytical table creation and optimization
    """
    
    def __init__(self):
        super().__init__(
            name="DataEngineer",
            description=DATA_ENGINEER_DESCRIPTION,
            tools=self.get_tools(),
            prompt_template=self.get_prompt_template()
        )
        
        # Register capabilities
        self.capabilities = [
            AgentCapability.SQL_EXECUTION,
            AgentCapability.DATA_QUALITY,
            AgentCapability.ETL_PIPELINES,
            AgentCapability.MONITORING,
            AgentCapability.BACKUP_RESTORE,
            AgentCapability.PERFORMANCE_OPTIMIZATION
        ]
    
    def get_prompt_template(self) -> str:
        """Get the Data Engineer prompt template."""
        return DATA_ENGINEER_PROMPT
    
    def get_tools(self) -> List[BaseTool]:
        """Get the Data Engineer tools."""
        return [
            # PostgreSQL operations
            insert_customers_from_csv,
            execute_sql,
            data_quality_assessment,
            bulk_data_transform,
            create_data_pipeline,
            schedule_data_backup,
            monitor_data_changes,
            optimize_table_performance,
            # ClickHouse warehouse operations
            extract_to_clickhouse,
            bulk_load_to_warehouse,
            create_analytical_tables,
            warehouse_data_quality_check,
            optimize_warehouse_table
        ]


def create_data_engineer_agent() -> DataEngineerAgent:
    """
    Factory function to create and register a Data Engineer agent.
    
    Returns:
        DataEngineerAgent: Configured Data Engineer agent instance
    """
    agent = DataEngineerAgent()
    AgentRegistry.register(agent)
    return agent


# For backward compatibility with existing code
def create_data_engineer_agent_legacy():
    """Legacy function for backward compatibility."""
    return create_data_engineer_agent()._agent_executor