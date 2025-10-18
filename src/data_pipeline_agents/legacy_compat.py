"""
Legacy compatibility layer for backwards compatibility.
Provides access to agents using the old import style.
"""

from .agents import AgentRegistry


def create_data_analyst_agent():
    """Legacy function to create Data Analyst agent."""
    return AgentRegistry.get_agent("DataAnalyst")


def create_data_engineer_agent():
    """Legacy function to create Data Engineer agent."""
    return AgentRegistry.get_agent("DataEngineer")


def create_data_scientist_agent():
    """Legacy function to create Data Scientist agent."""
    return AgentRegistry.get_agent("DataScientist")


# For direct imports from legacy code
__all__ = [
    "create_data_analyst_agent",
    "create_data_engineer_agent", 
    "create_data_scientist_agent"
]