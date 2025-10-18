"""
Workflow template API routes
"""

from typing import List
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ...security import get_current_user

router = APIRouter()

class Template(BaseModel):
    name: str
    description: str
    parameters: List[str]
    category: str = "general"

@router.get("/", response_model=List[Template])
async def get_templates(current_user: str = Depends(get_current_user)):
    """Get all workflow templates"""
    templates = [
        Template(
            name="Data Analysis Pipeline",
            description="Standard data analysis workflow with EDA and reporting",
            parameters=["data_source", "analysis_type", "output_format"],
            category="analytics"
        ),
        Template(
            name="ETL Process",
            description="Extract, Transform, Load pipeline for data processing",
            parameters=["source_db", "target_db", "transformation_rules"],
            category="engineering"
        ),
        Template(
            name="ML Training Pipeline",
            description="Machine learning model training and evaluation workflow",
            parameters=["dataset", "model_type", "validation_split", "hyperparameters"],
            category="machine_learning"
        ),
        Template(
            name="Data Quality Check",
            description="Comprehensive data quality validation workflow",
            parameters=["data_source", "quality_rules", "threshold"],
            category="quality"
        ),
        Template(
            name="Real-time Analytics",
            description="Streaming data analytics with real-time insights",
            parameters=["stream_source", "window_size", "aggregations"],
            category="streaming"
        )
    ]
    return templates

@router.get("/{template_name}")
async def get_template(template_name: str, current_user: str = Depends(get_current_user)):
    """Get specific template details"""
    # Mock template details
    return {
        "name": template_name,
        "description": "Detailed template description",
        "parameters": ["param1", "param2", "param3"],
        "category": "analytics",
        "version": "1.0.0",
        "tasks": [
            {
                "name": "Data Loading",
                "agent_type": "data_engineer",
                "parameters": {"source": "{{data_source}}"}
            },
            {
                "name": "Analysis",
                "agent_type": "data_analyst", 
                "parameters": {"type": "{{analysis_type}}"}
            }
        ]
    }