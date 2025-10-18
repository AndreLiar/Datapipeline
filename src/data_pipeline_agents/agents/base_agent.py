"""
Base agent class providing common functionality for all agents.
"""

from abc import ABC, abstractmethod
from typing import List, Any, Dict, Optional
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.tools import BaseTool

from ..config import get_settings


class BaseAgent(ABC):
    """Base class for all data pipeline agents."""
    
    def __init__(
        self,
        name: str,
        description: str,
        tools: List[BaseTool],
        prompt_template: str,
        temperature: float = 0.0
    ):
        self.name = name
        self.description = description
        self.tools = tools
        self.prompt_template = prompt_template
        self.temperature = temperature
        
        # Initialize LLM and agent
        self._llm = self._create_llm()
        self._agent_executor = self._create_agent()
    
    def _create_llm(self) -> ChatOpenAI:
        """Create the language model instance."""
        settings = get_settings()
        return ChatOpenAI(
            temperature=self.temperature,
            model_name=settings.openai.model,
            api_key=settings.openai.api_key
        )
    
    def _create_agent(self) -> AgentExecutor:
        """Create the agent executor."""
        prompt = PromptTemplate.from_template(self.prompt_template)
        agent = create_react_agent(self._llm, self.tools, prompt)
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10,
            max_execution_time=300  # 5 minutes timeout
        )
    
    def invoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Invoke the agent with input data.
        
        Args:
            input_data: Dictionary containing 'input' key with the query
            
        Returns:
            Dictionary with 'output' key containing the response
        """
        try:
            result = self._agent_executor.invoke(input_data)
            return result
        except Exception as e:
            return {
                "output": f"Error in {self.name}: {str(e)}",
                "error": True
            }
    
    async def ainvoke(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Async version of invoke."""
        try:
            result = await self._agent_executor.ainvoke(input_data)
            return result
        except Exception as e:
            return {
                "output": f"Error in {self.name}: {str(e)}",
                "error": True
            }
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tool names."""
        return [tool.name for tool in self.tools]
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get agent information."""
        return {
            "name": self.name,
            "description": self.description,
            "tools": self.get_available_tools(),
            "model": get_settings().openai.model,
            "temperature": self.temperature
        }
    
    @abstractmethod
    def get_prompt_template(self) -> str:
        """Get the agent's prompt template. Must be implemented by subclasses."""
        pass
    
    @abstractmethod
    def get_tools(self) -> List[BaseTool]:
        """Get the agent's tools. Must be implemented by subclasses."""
        pass
    
    def __str__(self) -> str:
        return f"{self.name} Agent"
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', tools={len(self.tools)})>"


class AgentCapability:
    """Enum-like class for agent capabilities."""
    
    SQL_EXECUTION = "sql_execution"
    DATA_VISUALIZATION = "data_visualization"
    DATA_QUALITY = "data_quality"
    ETL_PIPELINES = "etl_pipelines"
    MACHINE_LEARNING = "machine_learning"
    STATISTICAL_ANALYSIS = "statistical_analysis"
    CLUSTERING = "clustering"
    INTERACTIVE_DASHBOARDS = "interactive_dashboards"
    MONITORING = "monitoring"
    BACKUP_RESTORE = "backup_restore"
    PERFORMANCE_OPTIMIZATION = "performance_optimization"


class AgentRegistry:
    """Registry for managing agent instances."""
    
    _agents: Dict[str, BaseAgent] = {}
    
    @classmethod
    def register(cls, agent: BaseAgent) -> None:
        """Register an agent in the registry."""
        cls._agents[agent.name] = agent
    
    @classmethod
    def get_agent(cls, name: str) -> Optional[BaseAgent]:
        """Get an agent by name."""
        return cls._agents.get(name)
    
    @classmethod
    def list_agents(cls) -> List[str]:
        """List all registered agent names."""
        return list(cls._agents.keys())
    
    @classmethod
    def get_all_agents(cls) -> Dict[str, BaseAgent]:
        """Get all registered agents."""
        return cls._agents.copy()
    
    @classmethod
    def clear(cls) -> None:
        """Clear all registered agents."""
        cls._agents.clear()