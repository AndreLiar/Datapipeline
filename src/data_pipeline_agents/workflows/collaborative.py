"""
Collaborative workflow allowing agents to delegate tasks to each other.
"""

from typing import Dict, Any, TypedDict, Annotated, Sequence
from langchain_core.messages import HumanMessage, BaseMessage, AIMessage
from langgraph.graph import StateGraph, END
import operator

from ..config import get_settings
from ..agents import AgentRegistry
from .simple_routing import SimpleRouter


class CollaborativeAgentState(TypedDict):
    """State for collaborative workflows."""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    current_task: str
    task_results: dict
    workflow_complete: bool
    next_agent: str


class CollaborativeWorkflow:
    """
    Collaborative workflow system allowing agents to delegate to each other.
    """
    
    def __init__(self):
        self.router = SimpleRouter()
        self.app = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """Build the collaborative workflow graph."""
        workflow = StateGraph(CollaborativeAgentState)
        
        # Add agent nodes
        workflow.add_node("DataAnalyst", self._data_analyst_node)
        workflow.add_node("DataEngineer", self._data_engineer_node)
        workflow.add_node("DataScientist", self._data_scientist_node)
        workflow.add_node("Router", self._router_node)
        
        # Set entry point
        workflow.set_entry_point("Router")
        
        # Add conditional edges from router
        workflow.add_conditional_edges(
            "Router",
            lambda state: state["next_agent"],
            {
                "DataAnalyst": "DataAnalyst",
                "DataEngineer": "DataEngineer", 
                "DataScientist": "DataScientist"
            }
        )
        
        # Add conditional edges for each agent
        workflow.add_conditional_edges(
            "DataAnalyst",
            self._should_continue,
            {
                "DataEngineer": "DataEngineer",
                "DataScientist": "DataScientist",
                "FINISH": END
            }
        )
        
        workflow.add_conditional_edges(
            "DataEngineer", 
            self._should_continue,
            {
                "DataAnalyst": "DataAnalyst",
                "DataScientist": "DataScientist",
                "FINISH": END
            }
        )
        
        workflow.add_conditional_edges(
            "DataScientist",
            self._should_continue,
            {
                "DataAnalyst": "DataAnalyst", 
                "DataEngineer": "DataEngineer",
                "FINISH": END
            }
        )
        
        return workflow.compile()
    
    def _router_node(self, state: CollaborativeAgentState) -> Dict[str, Any]:
        """Initial router node to determine workflow starting point."""
        query = state["messages"][-1].content
        destination = self.router.route_query(query)
        
        return {
            "current_task": f"Collaborative workflow for: {query}",
            "next_agent": destination
        }
    
    def _data_analyst_node(self, state: CollaborativeAgentState) -> Dict[str, Any]:
        """Data Analyst node with collaboration capability."""
        return self._execute_agent_node("DataAnalyst", state)
    
    def _data_engineer_node(self, state: CollaborativeAgentState) -> Dict[str, Any]:
        """Data Engineer node with collaboration capability.""" 
        return self._execute_agent_node("DataEngineer", state)
    
    def _data_scientist_node(self, state: CollaborativeAgentState) -> Dict[str, Any]:
        """Data Scientist node with collaboration capability."""
        return self._execute_agent_node("DataScientist", state)
    
    def _execute_agent_node(self, agent_name: str, state: CollaborativeAgentState) -> Dict[str, Any]:
        """Execute an agent and check for delegation."""
        query = state["messages"][-1].content
        current_task = state.get("current_task", "")
        
        # Enhanced query with collaboration context
        enhanced_query = f"""
        Task: {current_task}
        Original Query: {query}
        
        Previous results from other agents: {state.get('task_results', {})}
        
        If you need help from other agents, mention:
        - "DELEGATE_TO_DATA_ENGINEER" for data engineering work
        - "DELEGATE_TO_DATA_SCIENTIST" for machine learning work  
        - "DELEGATE_TO_DATA_ANALYST" for analysis and visualization
        
        Otherwise, complete the task yourself.
        """
        
        # Get agent and execute
        agent = AgentRegistry.get_agent(agent_name)
        if not agent:
            return {
                "messages": [AIMessage(content=f"Error: {agent_name} not found", name=agent_name)],
                "workflow_complete": True,
                "next_agent": "FINISH"
            }
        
        result = agent.invoke({"input": enhanced_query})
        output = result["output"]
        
        # Check for delegation
        next_agent = "FINISH"
        if "DELEGATE_TO_DATA_ENGINEER" in output:
            next_agent = "DataEngineer"
        elif "DELEGATE_TO_DATA_SCIENTIST" in output:
            next_agent = "DataScientist"
        elif "DELEGATE_TO_DATA_ANALYST" in output:
            next_agent = "DataAnalyst"
        
        # Update task results
        new_task_results = state.get("task_results", {}).copy()
        new_task_results[agent_name.lower()] = output
        
        return {
            "messages": [AIMessage(content=output, name=agent_name)],
            "task_results": new_task_results,
            "next_agent": next_agent,
            "workflow_complete": next_agent == "FINISH"
        }
    
    def _should_continue(self, state: CollaborativeAgentState) -> str:
        """Determine if workflow should continue or end."""
        if state.get("workflow_complete", False):
            return "FINISH"
        return state.get("next_agent", "FINISH")
    
    def execute(self, query: str) -> Dict[str, Any]:
        """Execute collaborative workflow for a query."""
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "task_results": {},
            "workflow_complete": False,
            "current_task": "",
            "next_agent": ""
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