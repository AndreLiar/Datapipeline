"""
System monitoring and management API routes
"""

import psutil
from datetime import datetime
from fastapi import APIRouter, Depends

from ...security import get_current_user

router = APIRouter()

@router.get("/health")
async def get_system_health():
    """Get system health status"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "unified-data-pipeline-agents",
        "version": "4.0.0"
    }

@router.get("/stats")
async def get_system_stats(current_user: str = Depends(get_current_user)):
    """Get system statistics"""
    cpu_percent = psutil.cpu_percent()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "system": {
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "disk_usage": (disk.used / disk.total) * 100,
            "timestamp": datetime.now().isoformat()
        },
        "orchestrator": {
            "total_workflows": 3,  # Mock data
            "running_workflows": 1,
            "active_agents": 3,
            "success_rate": 0.95
        }
    }

@router.get("/metrics")
async def get_system_metrics(current_user: str = Depends(get_current_user)):
    """Get detailed system metrics"""
    cpu_percent = psutil.cpu_percent()
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "metrics": {
            "cpu_usage": cpu_percent,
            "memory_usage": memory.percent,
            "disk_usage": (disk.used / disk.total) * 100,
            "network_io": {
                "bytes_sent": 0,  # Would be collected from monitoring
                "bytes_recv": 0
            },
            "workflow_metrics": {
                "total_executed": 156,
                "success_rate": 0.94,
                "avg_execution_time": 45.2
            }
        },
        "timestamp": datetime.now().isoformat()
    }