"""
Data Analyst agent implementation.
"""

from typing import List
from langchain.tools import BaseTool

from ..base_agent import BaseAgent, AgentCapability, AgentRegistry
from ...tools.database.queries import execute_sql
from ...tools.visualization.charts import create_bar_chart
from ...tools.visualization.advanced_charts import (
    create_line_chart, create_pie_chart, create_scatter_plot, create_heatmap,
    create_multi_series_chart, create_business_comparison_chart
)
from ...tools.visualization.dashboards import (
    create_interactive_dashboard, create_business_metrics_dashboard, 
    create_executive_summary_dashboard
)
from ...tools.analytics.business_kpis import (
    calculate_customer_acquisition_cost, calculate_customer_lifetime_value,
    calculate_monthly_recurring_revenue, calculate_comprehensive_business_kpis
)
from ...tools.analytics.executive_reporting import (
    generate_executive_summary, generate_performance_alerts,
    create_board_presentation_summary
)
from ...tools.analytics.business_templates import (
    run_cohort_analysis_template, run_rfm_analysis_template,
    run_seasonal_trend_analysis, run_competitive_benchmarking
)
from ...tools.analytics.statistics import advanced_statistical_analysis
from .prompts import DATA_ANALYST_PROMPT, DATA_ANALYST_DESCRIPTION


class DataAnalystAgent(BaseAgent):
    """
    Data Analyst agent for comprehensive business intelligence and analysis.
    
    Capabilities:
    - Execute SQL queries against the database
    - Create advanced visualizations (line, pie, scatter, heatmaps)
    - Build interactive dashboards with Plotly
    - Calculate business KPIs (CAC, CLV, MRR)
    - Generate executive reports and board presentations
    - Run business analysis templates (RFM, cohort, seasonal)
    - Perform advanced statistical analysis
    - Create performance alerts and monitoring
    - Provide competitive benchmarking insights
    """
    
    def __init__(self):
        super().__init__(
            name="DataAnalyst",
            description=DATA_ANALYST_DESCRIPTION,
            tools=self.get_tools(),
            prompt_template=self.get_prompt_template()
        )
        
        # Register capabilities
        self.capabilities = [
            AgentCapability.SQL_EXECUTION,
            AgentCapability.DATA_VISUALIZATION
        ]
    
    def get_prompt_template(self) -> str:
        """Get the Data Analyst prompt template."""
        return DATA_ANALYST_PROMPT
    
    def get_tools(self) -> List[BaseTool]:
        """Get the Data Analyst tools."""
        return [
            # Database tools
            execute_sql,
            
            # Basic visualization
            create_bar_chart,
            
            # Advanced charts
            create_line_chart,
            create_pie_chart, 
            create_scatter_plot,
            create_heatmap,
            create_multi_series_chart,
            create_business_comparison_chart,
            
            # Interactive dashboards
            create_interactive_dashboard,
            create_business_metrics_dashboard,
            create_executive_summary_dashboard,
            
            # Business KPIs
            calculate_customer_acquisition_cost,
            calculate_customer_lifetime_value,
            calculate_monthly_recurring_revenue,
            calculate_comprehensive_business_kpis,
            
            # Executive reporting
            generate_executive_summary,
            generate_performance_alerts, 
            create_board_presentation_summary,
            
            # Business analysis templates
            run_cohort_analysis_template,
            run_rfm_analysis_template,
            run_seasonal_trend_analysis,
            run_competitive_benchmarking,
            
            # Advanced analytics
            advanced_statistical_analysis
        ]


def create_data_analyst_agent() -> DataAnalystAgent:
    """
    Factory function to create and register a Data Analyst agent.
    
    Returns:
        DataAnalystAgent: Configured Data Analyst agent instance
    """
    agent = DataAnalystAgent()
    AgentRegistry.register(agent)
    return agent


# For backward compatibility with existing code
def create_data_analyst_agent_legacy():
    """Legacy function for backward compatibility."""
    return create_data_analyst_agent()._agent_executor