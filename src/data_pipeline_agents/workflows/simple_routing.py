"""
Simple routing workflow for single-agent queries.
"""

from typing import Dict, Any
from langchain_core.messages import HumanMessage, BaseMessage
from langchain_core.pydantic_v1 import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from ..config import get_settings
from ..agents import AgentRegistry


class RouteQuery(BaseModel):
    """Route a user query to the most relevant agent."""
    destination: str = Field(
        ...,
        description="The name of the agent to route the query to.",
        enum=["DataAnalyst", "DataEngineer", "DataScientist", "FINISH"],
    )


class SimpleRouter:
    """Simple router for directing queries to appropriate agents."""
    
    def __init__(self):
        settings = get_settings()
        self.llm = ChatOpenAI(
            model=settings.openai.model, 
            temperature=0, 
            api_key=settings.openai.api_key
        )
        self.structured_llm = self.llm.with_structured_output(RouteQuery)
        
        # Routing prompt
        system = """You are an expert at routing a user query to the appropriate agent.
        The available agents are:
        - DataAnalyst: For data exploration and analysis.
        - DataEngineer: For data pipeline and database management.
        - DataScientist: For predictive modeling and machine learning.
        - FINISH: If the query is resolved or does not require any agent.

        Based on the user query, route it to the most relevant agent."""
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system),
            ("human", "{message}"),
        ])
        
        self.router = self.prompt | self.structured_llm
    
    def route_query(self, query: str) -> str:
        """Route a query to the appropriate agent."""
        result = self.router.invoke({"message": query})
        return result.destination
    
    def execute_query(self, query: str) -> Dict[str, Any]:
        """Execute a query with the appropriate agent."""
        destination = self.route_query(query)
        
        if destination == "FINISH":
            return {
                "agent": "Router",
                "output": "Query does not require agent processing.",
                "destination": destination
            }
        
        # Get agent from registry
        agent = AgentRegistry.get_agent(destination)
        if not agent:
            return {
                "agent": "Router",
                "output": f"Error: Agent '{destination}' not found.",
                "error": True
            }
        
        # Execute with agent
        result = agent.invoke({"input": query})
        result["agent"] = destination
        result["destination"] = destination
        
        return result