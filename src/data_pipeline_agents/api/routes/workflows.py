"""
Workflow management API routes
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from ...security import get_current_user
from ...workflows.collaborative import CollaborativeWorkflow
from ...workflows.simple_routing import SimpleWorkflow

router = APIRouter()

class WorkflowCreate(BaseModel):
    name: str
    description: str = ""
    tags: List[str] = []
    tasks: List[dict] = []

class WorkflowResponse(BaseModel):
    workflow_id: str
    name: str
    description: str
    status: str
    created_at: str
    created_by: str
    task_count: int
    tags: List[str]

# In-memory storage for demo (replace with database in production)
workflows_db = {}

@router.get("/", response_model=dict)
async def get_workflows(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    current_user: str = Depends(get_current_user)
):
    """Get all workflows with optional filtering"""
    workflows = list(workflows_db.values())
    
    if status:
        workflows = [w for w in workflows if w.get("status") == status]
    
    return {
        "workflows": workflows[skip:skip + limit],
        "total": len(workflows),
        "skip": skip,
        "limit": limit
    }

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_workflow(
    workflow: WorkflowCreate,
    current_user: str = Depends(get_current_user)
):
    """Create a new workflow"""
    import time
    from datetime import datetime
    
    workflow_id = f"wf_{int(time.time())}"
    
    workflow_data = {
        "workflow_id": workflow_id,
        "name": workflow.name,
        "description": workflow.description,
        "tags": workflow.tags,
        "tasks": workflow.tasks,
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "created_by": current_user,
        "task_count": len(workflow.tasks)
    }
    
    workflows_db[workflow_id] = workflow_data
    return workflow_data

@router.get("/{workflow_id}")
async def get_workflow(
    workflow_id: str,
    current_user: str = Depends(get_current_user)
):
    """Get specific workflow details"""
    if workflow_id not in workflows_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    return workflows_db[workflow_id]

@router.post("/{workflow_id}/execute")
async def execute_workflow(
    workflow_id: str,
    current_user: str = Depends(get_current_user)
):
    """Execute a workflow"""
    if workflow_id not in workflows_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    workflow = workflows_db[workflow_id]
    workflow["status"] = "running"
    
    # Here you would integrate with the actual workflow execution system
    # For now, we'll just update the status
    
    return {
        "message": "Workflow execution started",
        "workflow_id": workflow_id,
        "status": "running"
    }

@router.delete("/{workflow_id}")
async def delete_workflow(
    workflow_id: str,
    current_user: str = Depends(get_current_user)
):
    """Delete a workflow"""
    if workflow_id not in workflows_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    del workflows_db[workflow_id]
    return {"message": "Workflow deleted successfully"}