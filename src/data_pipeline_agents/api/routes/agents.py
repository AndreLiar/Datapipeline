"""
Agent management API routes
"""

from typing import List
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ...security import get_current_user

router = APIRouter()

class Agent(BaseModel):
    id: str
    type: str
    status: str
    capabilities: List[str]

@router.get("/", response_model=List[Agent])
async def get_agents(current_user: str = Depends(get_current_user)):
    """Get all available agents"""
    # Mock agent data
    agents = [
        Agent(
            id="analyst_1",
            type="data_analyst",
            status="active",
            capabilities=["sql_queries", "visualization", "reporting"]
        ),
        Agent(
            id="engineer_1", 
            type="data_engineer",
            status="active",
            capabilities=["etl_pipelines", "data_validation", "monitoring"]
        ),
        Agent(
            id="scientist_1",
            type="data_scientist", 
            status="active",
            capabilities=["ml_models", "statistics", "experimentation"]
        )
    ]
    return agents

@router.get("/{agent_id}")
async def get_agent(agent_id: str, current_user: str = Depends(get_current_user)):
    """Get specific agent details"""
    # In production, this would query the agent registry
    return {
        "id": agent_id,
        "type": "data_analyst",
        "status": "active",
        "capabilities": ["sql_queries", "visualization"],
        "current_tasks": [],
        "performance_metrics": {
            "tasks_completed": 45,
            "success_rate": 0.98,
            "avg_execution_time": 12.5
        }
    }