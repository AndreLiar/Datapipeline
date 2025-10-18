"""
Basic routing workflow for single-agent queries with conditional entry point.
"""

import sys
from typing import Dict, Any, TypedDict, Annotated, Sequence
from langchain_core.messages import HumanMessage, BaseMessage
from langgraph.graph import StateGraph, END
import operator

from ..config import get_settings
from ..agents import AgentRegistry
from .simple_routing import SimpleRouter


class BasicAgentState(TypedDict):
    """State for basic routing workflow."""
    messages: Annotated[Sequence[BaseMessage], operator.add]


class BasicRoutingWorkflow:
    """
    Basic routing workflow that directs queries to a single agent.
    """
    
    def __init__(self):
        self.router = SimpleRouter()
        self.app = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """Build the basic routing workflow graph."""
        workflow = StateGraph(BasicAgentState)
        
        # Add agent nodes
        workflow.add_node("DataAnalyst", self._data_analyst_node)
        workflow.add_node("DataEngineer", self._data_engineer_node)
        workflow.add_node("DataScientist", self._data_scientist_node)
        
        # Set conditional entry point
        workflow.set_conditional_entry_point(
            self._get_destination,
            {
                "DataAnalyst": "DataAnalyst",
                "DataEngineer": "DataEngineer",
                "DataScientist": "DataScientist",
                "FINISH": END,
            },
        )
        
        # All agents lead to END
        workflow.add_edge("DataAnalyst", END)
        workflow.add_edge("DataEngineer", END)
        workflow.add_edge("DataScientist", END)
        
        return workflow.compile()
    
    def _get_destination(self, state: BasicAgentState) -> str:
        """Determine which agent should handle the query."""
        query = state["messages"][-1].content
        return self.router.route_query(query)
    
    def _data_analyst_node(self, state: BasicAgentState) -> Dict[str, Any]:
        """Execute Data Analyst agent."""
        return self._execute_agent_node("DataAnalyst", state)
    
    def _data_engineer_node(self, state: BasicAgentState) -> Dict[str, Any]:
        """Execute Data Engineer agent."""
        return self._execute_agent_node("DataEngineer", state)
    
    def _data_scientist_node(self, state: BasicAgentState) -> Dict[str, Any]:
        """Execute Data Scientist agent."""
        return self._execute_agent_node("DataScientist", state)
    
    def _execute_agent_node(self, agent_name: str, state: BasicAgentState) -> Dict[str, Any]:
        """Execute specified agent."""
        query = state["messages"][-1].content
        
        # Get agent from registry
        agent = AgentRegistry.get_agent(agent_name)
        if not agent:
            return {
                "messages": [HumanMessage(
                    content=f"Error: {agent_name} not found", 
                    name=agent_name
                )]
            }
        
        # Execute agent
        result = agent.invoke({"input": query})
        return {
            "messages": [HumanMessage(
                content=result["output"], 
                name=agent_name
            )]
        }
    
    def execute(self, query: str) -> Dict[str, Any]:
        """Execute basic routing workflow for a query."""
        initial_state = {
            "messages": [HumanMessage(content=query)]
        }
        
        results = []
        for step in self.app.stream(initial_state):
            if "__end__" not in step:
                for node_name, node_output in step.items():
                    if "messages" in node_output and node_output["messages"]:
                        message = node_output["messages"][-1]
                        results.append({
                            "agent": getattr(message, 'name', node_name),
                            "content": message.content,
                            "step": len(results) + 1
                        })
        
        return {
            "query": query,
            "results": results,
            "workflow_complete": True
        }


def main():
    """Command-line interface for basic routing workflow."""
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        workflow = BasicRoutingWorkflow()
        
        for step in workflow.app.stream({"messages": [HumanMessage(content=query)]}):
            if "__end__" not in step:
                for key, value in step.items():
                    if "messages" in value:
                        last_message = value["messages"][-1]
                        if hasattr(last_message, 'name') and last_message.name != "human":
                            print(f"Agent: {last_message.name}")
                            print(f"Response: {last_message.content}")
                            print("----")
    else:
        print("Please provide a question as a command-line argument.")


if __name__ == "__main__":
    main()