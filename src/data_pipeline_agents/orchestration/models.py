"""
Data models for agentic orchestration system.
"""

from typing import Dict, List, Optional, Any, Enum
from dataclasses import dataclass
from datetime import datetime
from enum import Enum as PyEnum


class TaskComplexity(PyEnum):
    """Task complexity levels."""
    SIMPLE = "simple"
    MODERATE = "moderate"  
    COMPLEX = "complex"
    ENTERPRISE = "enterprise"


class AgentType(PyEnum):
    """Available agent types."""
    DATA_ENGINEER = "DataEngineer"
    DATA_ANALYST = "DataAnalyst"
    DATA_SCIENTIST = "DataScientist"


class WorkflowStatus(PyEnum):
    """Workflow execution status."""
    PLANNED = "planned"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    RECOVERED = "recovered"


class ActionType(PyEnum):
    """Next action types."""
    CONTINUE = "continue"
    DELEGATE = "delegate"
    RETRY = "retry"
    ESCALATE = "escalate"
    COMPLETE = "complete"
    ABORT = "abort"


@dataclass
class WorkflowStep:
    """Individual step in a workflow plan."""
    agent_type: AgentType
    task_description: str
    expected_output: str
    dependencies: List[str]
    estimated_duration: int  # minutes
    priority: int  # 1-10
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class WorkflowPlan:
    """Complete workflow execution plan."""
    workflow_id: str
    title: str
    description: str
    complexity: TaskComplexity
    steps: List[WorkflowStep]
    estimated_total_duration: int
    success_criteria: List[str]
    created_at: datetime
    parallel_execution: bool = False


@dataclass
class AgentState:
    """Current state of an agent execution."""
    agent_type: AgentType
    current_task: str
    status: WorkflowStatus
    progress_percentage: float
    last_output: Optional[str]
    error_message: Optional[str]
    execution_time: int  # seconds
    memory_usage: float  # MB
    started_at: datetime
    context: Dict[str, Any]


@dataclass
class NextAction:
    """Recommended next action in workflow."""
    action_type: ActionType
    target_agent: Optional[AgentType]
    reasoning: str
    parameters: Dict[str, Any]
    confidence_score: float  # 0.0-1.0
    alternative_actions: List['NextAction']


@dataclass
class RecoveryPlan:
    """Plan for recovering from failures."""
    recovery_id: str
    failure_type: str
    root_cause: str
    recovery_steps: List[WorkflowStep]
    fallback_plan: Optional['WorkflowPlan']
    estimated_recovery_time: int
    success_probability: float


@dataclass
class WorkflowContext:
    """Context from previous workflow executions."""
    workflow_id: str
    query_type: str
    agent_sequence: List[AgentType]
    success: bool
    execution_time: int
    key_insights: List[str]
    performance_metrics: Dict[str, float]
    created_at: datetime


@dataclass 
class FailurePattern:
    """Detected pattern in failures."""
    pattern_id: str
    failure_type: str
    common_causes: List[str]
    affected_agents: List[AgentType]
    frequency: int
    suggested_solutions: List[str]
    confidence: float


@dataclass
class Criterion:
    """Success criterion for goal evaluation."""
    name: str
    description: str
    metric_name: str
    target_value: float
    current_value: Optional[float]
    weight: float  # importance weight
    achieved: bool = False


@dataclass
class ProgressScore:
    """Progress evaluation result."""
    overall_score: float  # 0.0-1.0
    completed_criteria: int
    total_criteria: int
    bottlenecks: List[str]
    recommendations: List[str]
    estimated_completion_time: Optional[int]


@dataclass
class Goal:
    """Business goal definition."""
    goal_id: str
    title: str
    description: str
    criteria: List[Criterion]
    priority: int
    deadline: Optional[datetime]
    owner: str


@dataclass
class NewPlan:
    """Re-planned workflow."""
    plan_id: str
    original_plan_id: str
    changes_made: List[str]
    new_steps: List[WorkflowStep]
    reasoning: str
    expected_improvement: str