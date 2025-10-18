"""
Intelligent Controller Agent with dynamic planning capabilities.
"""

import re
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import asdict

from .models import (
    WorkflowPlan, WorkflowStep, AgentState, NextAction, RecoveryPlan,
    TaskComplexity, AgentType, WorkflowStatus, ActionType
)


class IntelligentOrchestrator:
    """
    Enhanced controller with dynamic planning, monitoring, and failure handling.
    """
    
    def __init__(self):
        self.workflow_patterns = self._initialize_patterns()
        self.performance_history = {}
        self.failure_patterns = {}
        self.active_workflows = {}
    
    def _initialize_patterns(self) -> Dict[str, Dict]:
        """Initialize known workflow patterns and agent capabilities."""
        return {
            # Data Engineering patterns
            "data_quality": {
                "agents": [AgentType.DATA_ENGINEER],
                "complexity": TaskComplexity.SIMPLE,
                "duration": 15,
                "keywords": ["quality", "validate", "clean", "etl", "pipeline"]
            },
            "data_pipeline": {
                "agents": [AgentType.DATA_ENGINEER, AgentType.DATA_ANALYST],
                "complexity": TaskComplexity.MODERATE,
                "duration": 45,
                "keywords": ["pipeline", "transform", "load", "extract"]
            },
            
            # Business Analytics patterns  
            "kpi_analysis": {
                "agents": [AgentType.DATA_ANALYST],
                "complexity": TaskComplexity.SIMPLE,
                "duration": 20,
                "keywords": ["kpi", "metric", "revenue", "customer", "analysis"]
            },
            "dashboard": {
                "agents": [AgentType.DATA_ANALYST],
                "complexity": TaskComplexity.MODERATE,
                "duration": 30,
                "keywords": ["dashboard", "visualization", "chart", "report"]
            },
            "executive_report": {
                "agents": [AgentType.DATA_ANALYST],
                "complexity": TaskComplexity.COMPLEX,
                "duration": 60,
                "keywords": ["executive", "summary", "board", "presentation"]
            },
            
            # Data Science patterns
            "ml_model": {
                "agents": [AgentType.DATA_SCIENTIST],
                "complexity": TaskComplexity.COMPLEX,
                "duration": 90,
                "keywords": ["predict", "model", "machine learning", "ml", "forecast"]
            },
            "clustering": {
                "agents": [AgentType.DATA_SCIENTIST],
                "complexity": TaskComplexity.MODERATE,
                "duration": 45,
                "keywords": ["cluster", "segment", "group", "classification"]
            },
            
            # Cross-functional patterns
            "end_to_end_analysis": {
                "agents": [AgentType.DATA_ENGINEER, AgentType.DATA_ANALYST, AgentType.DATA_SCIENTIST],
                "complexity": TaskComplexity.ENTERPRISE,
                "duration": 180,
                "keywords": ["complete", "full", "comprehensive", "end-to-end"]
            },
            "customer_insights": {
                "agents": [AgentType.DATA_ANALYST, AgentType.DATA_SCIENTIST],
                "complexity": TaskComplexity.COMPLEX,
                "duration": 120,
                "keywords": ["customer", "churn", "retention", "behavior", "insights"]
            }
        }
    
    def analyze_task_complexity(self, query: str) -> WorkflowPlan:
        """
        Analyze query complexity and create dynamic workflow plan.
        
        Args:
            query: User query to analyze
            
        Returns:
            WorkflowPlan with optimized agent sequence and timing
        """
        # Extract key information from query
        query_lower = query.lower()
        matched_patterns = self._match_patterns(query_lower)
        
        # Determine complexity
        complexity = self._determine_complexity(query_lower, matched_patterns)
        
        # Select optimal agent sequence
        agent_sequence = self._select_agent_sequence(matched_patterns, complexity)
        
        # Create workflow steps
        workflow_steps = self._create_workflow_steps(agent_sequence, query, complexity)
        
        # Generate workflow plan
        workflow_id = f"wf_{uuid.uuid4().hex[:8]}"
        
        plan = WorkflowPlan(
            workflow_id=workflow_id,
            title=self._generate_workflow_title(query, matched_patterns),
            description=f"Dynamic workflow for: {query}",
            complexity=complexity,
            steps=workflow_steps,
            estimated_total_duration=sum(step.estimated_duration for step in workflow_steps),
            success_criteria=self._define_success_criteria(query, matched_patterns),
            created_at=datetime.now(),
            parallel_execution=self._can_execute_parallel(workflow_steps)
        )
        
        self.active_workflows[workflow_id] = plan
        return plan
    
    def _match_patterns(self, query: str) -> List[str]:
        """Match query against known patterns."""
        matches = []
        for pattern_name, pattern_data in self.workflow_patterns.items():
            if any(keyword in query for keyword in pattern_data["keywords"]):
                matches.append(pattern_name)
        return matches
    
    def _determine_complexity(self, query: str, patterns: List[str]) -> TaskComplexity:
        """Determine task complexity based on query and patterns."""
        complexity_indicators = {
            TaskComplexity.SIMPLE: ["show", "get", "simple", "quick", "basic"],
            TaskComplexity.MODERATE: ["analyze", "create", "build", "generate"],
            TaskComplexity.COMPLEX: ["comprehensive", "detailed", "advanced", "optimize"],
            TaskComplexity.ENTERPRISE: ["end-to-end", "complete", "full pipeline", "enterprise"]
        }
        
        # Check for complexity keywords
        for complexity, keywords in complexity_indicators.items():
            if any(keyword in query for keyword in keywords):
                return complexity
        
        # Base complexity on patterns
        if len(patterns) > 2:
            return TaskComplexity.ENTERPRISE
        elif len(patterns) > 1:
            return TaskComplexity.COMPLEX
        elif patterns:
            return self.workflow_patterns[patterns[0]]["complexity"]
        else:
            return TaskComplexity.MODERATE
    
    def _select_agent_sequence(self, patterns: List[str], complexity: TaskComplexity) -> List[AgentType]:
        """Select optimal agent sequence based on patterns and complexity."""
        if not patterns:
            return [AgentType.DATA_ANALYST]  # Default
        
        # Collect all required agents
        required_agents = set()
        for pattern in patterns:
            required_agents.update(self.workflow_patterns[pattern]["agents"])
        
        # Determine optimal sequence
        agent_sequence = []
        
        # Always start with Data Engineer for data preparation if needed
        if complexity in [TaskComplexity.COMPLEX, TaskComplexity.ENTERPRISE]:
            if AgentType.DATA_ENGINEER in required_agents:
                agent_sequence.append(AgentType.DATA_ENGINEER)
                required_agents.remove(AgentType.DATA_ENGINEER)
        
        # Add Data Analyst for business insights
        if AgentType.DATA_ANALYST in required_agents:
            agent_sequence.append(AgentType.DATA_ANALYST)
            required_agents.remove(AgentType.DATA_ANALYST)
        
        # Add Data Scientist for advanced analytics
        if AgentType.DATA_SCIENTIST in required_agents:
            agent_sequence.append(AgentType.DATA_SCIENTIST)
            required_agents.remove(AgentType.DATA_SCIENTIST)
        
        # Add any remaining agents
        agent_sequence.extend(list(required_agents))
        
        return agent_sequence if agent_sequence else [AgentType.DATA_ANALYST]
    
    def _create_workflow_steps(self, agents: List[AgentType], query: str, complexity: TaskComplexity) -> List[WorkflowStep]:
        """Create detailed workflow steps for each agent."""
        steps = []
        base_duration = {
            TaskComplexity.SIMPLE: 15,
            TaskComplexity.MODERATE: 30,
            TaskComplexity.COMPLEX: 60,
            TaskComplexity.ENTERPRISE: 90
        }
        
        for i, agent in enumerate(agents):
            step = WorkflowStep(
                agent_type=agent,
                task_description=self._generate_task_description(agent, query, i, len(agents)),
                expected_output=self._generate_expected_output(agent, query),
                dependencies=[f"step_{i-1}"] if i > 0 else [],
                estimated_duration=base_duration[complexity],
                priority=len(agents) - i,  # Higher priority for earlier steps
                max_retries=3
            )
            steps.append(step)
        
        return steps
    
    def _generate_task_description(self, agent: AgentType, query: str, step_index: int, total_steps: int) -> str:
        """Generate specific task description for each agent."""
        task_templates = {
            AgentType.DATA_ENGINEER: f"Prepare and validate data for: {query}",
            AgentType.DATA_ANALYST: f"Analyze and create business insights for: {query}",
            AgentType.DATA_SCIENTIST: f"Build predictive models and advanced analytics for: {query}"
        }
        
        base_task = task_templates.get(agent, f"Process request: {query}")
        
        if total_steps > 1:
            base_task += f" (Step {step_index + 1} of {total_steps})"
        
        return base_task
    
    def _generate_expected_output(self, agent: AgentType, query: str) -> str:
        """Generate expected output description for each agent."""
        output_templates = {
            AgentType.DATA_ENGINEER: "Clean, validated datasets with quality reports",
            AgentType.DATA_ANALYST: "Business insights, KPIs, and visualizations",
            AgentType.DATA_SCIENTIST: "Predictive models and statistical analysis"
        }
        return output_templates.get(agent, "Processed results")
    
    def _generate_workflow_title(self, query: str, patterns: List[str]) -> str:
        """Generate descriptive workflow title."""
        if patterns:
            main_pattern = patterns[0].replace("_", " ").title()
            return f"{main_pattern} Workflow"
        else:
            return f"Data Analysis Workflow"
    
    def _define_success_criteria(self, query: str, patterns: List[str]) -> List[str]:
        """Define success criteria based on query and patterns."""
        criteria = ["Task completed without errors", "Results delivered within time limit"]
        
        # Add pattern-specific criteria
        pattern_criteria = {
            "kpi_analysis": ["Business KPIs calculated successfully"],
            "dashboard": ["Interactive dashboard created"],
            "ml_model": ["Model trained with >80% accuracy"],
            "data_quality": ["Data quality score >90%"],
            "executive_report": ["Executive summary generated"]
        }
        
        for pattern in patterns:
            if pattern in pattern_criteria:
                criteria.extend(pattern_criteria[pattern])
        
        return criteria
    
    def _can_execute_parallel(self, steps: List[WorkflowStep]) -> bool:
        """Determine if steps can be executed in parallel."""
        # Simple heuristic: if no dependencies, can run in parallel
        return len(steps) > 1 and all(not step.dependencies for step in steps)
    
    def select_optimal_agent_sequence(self, requirements: List[str]) -> List[str]:
        """
        Select optimal agent sequence based on specific requirements.
        
        Args:
            requirements: List of capability requirements
            
        Returns:
            Ordered list of agent names
        """
        agent_capabilities = {
            AgentType.DATA_ENGINEER: [
                "data_ingestion", "data_cleaning", "etl_pipeline", 
                "data_quality", "performance_optimization"
            ],
            AgentType.DATA_ANALYST: [
                "business_intelligence", "kpi_calculation", "dashboard_creation",
                "executive_reporting", "customer_segmentation"
            ],
            AgentType.DATA_SCIENTIST: [
                "machine_learning", "predictive_modeling", "clustering",
                "statistical_analysis", "advanced_analytics"
            ]
        }
        
        # Score agents based on requirement match
        agent_scores = {}
        for agent, capabilities in agent_capabilities.items():
            score = sum(1 for req in requirements if req in capabilities)
            if score > 0:
                agent_scores[agent] = score
        
        # Sort by score and return sequence
        sorted_agents = sorted(agent_scores.items(), key=lambda x: x[1], reverse=True)
        return [agent.value for agent, _ in sorted_agents]
    
    def monitor_progress(self, current_state: AgentState) -> NextAction:
        """
        Monitor workflow progress and recommend next actions.
        
        Args:
            current_state: Current state of agent execution
            
        Returns:
            Recommended next action
        """
        # Analyze current state
        if current_state.error_message:
            return self._handle_error_state(current_state)
        
        if current_state.progress_percentage >= 100:
            return self._handle_completion(current_state)
        
        if current_state.execution_time > 300:  # 5 minutes
            return self._handle_long_running_task(current_state)
        
        # Normal progress monitoring
        confidence = min(current_state.progress_percentage / 100, 0.9)
        
        return NextAction(
            action_type=ActionType.CONTINUE,
            target_agent=current_state.agent_type,
            reasoning=f"Task progressing normally ({current_state.progress_percentage:.1f}% complete)",
            parameters={"monitor_interval": 30},
            confidence_score=confidence,
            alternative_actions=[]
        )
    
    def _handle_error_state(self, state: AgentState) -> NextAction:
        """Handle error conditions."""
        if "timeout" in state.error_message.lower():
            return NextAction(
                action_type=ActionType.RETRY,
                target_agent=state.agent_type,
                reasoning="Task timeout - retrying with extended time limit",
                parameters={"timeout_multiplier": 2.0},
                confidence_score=0.7,
                alternative_actions=[]
            )
        elif "memory" in state.error_message.lower():
            return NextAction(
                action_type=ActionType.ESCALATE,
                target_agent=None,
                reasoning="Memory issue requires resource optimization",
                parameters={"optimize_memory": True},
                confidence_score=0.8,
                alternative_actions=[]
            )
        else:
            return NextAction(
                action_type=ActionType.RETRY,
                target_agent=state.agent_type,
                reasoning=f"General error recovery: {state.error_message}",
                parameters={"retry_count": state.context.get("retry_count", 0) + 1},
                confidence_score=0.6,
                alternative_actions=[]
            )
    
    def _handle_completion(self, state: AgentState) -> NextAction:
        """Handle task completion."""
        workflow_id = state.context.get("workflow_id")
        if workflow_id and workflow_id in self.active_workflows:
            workflow = self.active_workflows[workflow_id]
            current_step = state.context.get("current_step", 0)
            
            if current_step < len(workflow.steps) - 1:
                # Move to next step
                next_agent = workflow.steps[current_step + 1].agent_type
                return NextAction(
                    action_type=ActionType.DELEGATE,
                    target_agent=next_agent,
                    reasoning=f"Completed step {current_step + 1}, delegating to {next_agent.value}",
                    parameters={"next_step": current_step + 1},
                    confidence_score=0.9,
                    alternative_actions=[]
                )
            else:
                # Workflow complete
                return NextAction(
                    action_type=ActionType.COMPLETE,
                    target_agent=None,
                    reasoning="All workflow steps completed successfully",
                    parameters={"workflow_complete": True},
                    confidence_score=1.0,
                    alternative_actions=[]
                )
        
        return NextAction(
            action_type=ActionType.COMPLETE,
            target_agent=None,
            reasoning="Task completed successfully",
            parameters={},
            confidence_score=0.95,
            alternative_actions=[]
        )
    
    def _handle_long_running_task(self, state: AgentState) -> NextAction:
        """Handle long-running tasks."""
        return NextAction(
            action_type=ActionType.CONTINUE,
            target_agent=state.agent_type,
            reasoning="Long-running task detected - continuing with monitoring",
            parameters={"extended_monitoring": True, "progress_updates": 60},
            confidence_score=0.7,
            alternative_actions=[
                NextAction(
                    action_type=ActionType.ESCALATE,
                    target_agent=None,
                    reasoning="Consider manual intervention for long-running task",
                    parameters={"manual_review": True},
                    confidence_score=0.3,
                    alternative_actions=[]
                )
            ]
        )
    
    def handle_failures(self, error: Exception, context: Dict[str, Any]) -> RecoveryPlan:
        """
        Handle failures and create recovery plans.
        
        Args:
            error: Exception that occurred
            context: Execution context when error happened
            
        Returns:
            Recovery plan with alternative approaches
        """
        failure_type = type(error).__name__
        error_message = str(error)
        
        # Analyze failure
        root_cause = self._analyze_failure_cause(error_message, context)
        
        # Create recovery steps
        recovery_steps = self._create_recovery_steps(failure_type, root_cause, context)
        
        # Generate fallback plan if needed
        fallback_plan = self._create_fallback_plan(context) if len(recovery_steps) == 0 else None
        
        recovery_id = f"recovery_{uuid.uuid4().hex[:8]}"
        
        return RecoveryPlan(
            recovery_id=recovery_id,
            failure_type=failure_type,
            root_cause=root_cause,
            recovery_steps=recovery_steps,
            fallback_plan=fallback_plan,
            estimated_recovery_time=sum(step.estimated_duration for step in recovery_steps),
            success_probability=self._estimate_recovery_probability(failure_type, root_cause)
        )
    
    def _analyze_failure_cause(self, error_message: str, context: Dict[str, Any]) -> str:
        """Analyze the root cause of failure."""
        if "connection" in error_message.lower():
            return "Database connectivity issue"
        elif "timeout" in error_message.lower():
            return "Task execution timeout"
        elif "memory" in error_message.lower():
            return "Insufficient memory resources"
        elif "permission" in error_message.lower():
            return "Access permission denied"
        elif "data" in error_message.lower():
            return "Data quality or availability issue"
        else:
            return "Unknown system error"
    
    def _create_recovery_steps(self, failure_type: str, root_cause: str, context: Dict[str, Any]) -> List[WorkflowStep]:
        """Create specific recovery steps based on failure analysis."""
        recovery_steps = []
        
        if "connectivity" in root_cause:
            recovery_steps.append(WorkflowStep(
                agent_type=AgentType.DATA_ENGINEER,
                task_description="Verify database connectivity and restore connection",
                expected_output="Database connection restored",
                dependencies=[],
                estimated_duration=5,
                priority=1
            ))
        
        if "timeout" in root_cause:
            recovery_steps.append(WorkflowStep(
                agent_type=context.get("current_agent", AgentType.DATA_ANALYST),
                task_description="Retry task with extended timeout and optimized approach",
                expected_output="Task completion within extended timeframe",
                dependencies=[],
                estimated_duration=context.get("original_duration", 30) * 2,
                priority=1
            ))
        
        if "memory" in root_cause:
            recovery_steps.append(WorkflowStep(
                agent_type=AgentType.DATA_ENGINEER,
                task_description="Optimize data processing for memory efficiency",
                expected_output="Memory-optimized data processing approach",
                dependencies=[],
                estimated_duration=15,
                priority=1
            ))
        
        return recovery_steps
    
    def _create_fallback_plan(self, context: Dict[str, Any]) -> Optional[WorkflowPlan]:
        """Create fallback workflow plan if recovery steps are insufficient."""
        # Create simplified workflow as fallback
        fallback_steps = [
            WorkflowStep(
                agent_type=AgentType.DATA_ANALYST,
                task_description="Execute simplified analysis with available data",
                expected_output="Basic analysis results",
                dependencies=[],
                estimated_duration=20,
                priority=1
            )
        ]
        
        return WorkflowPlan(
            workflow_id=f"fallback_{uuid.uuid4().hex[:8]}",
            title="Fallback Analysis Workflow",
            description="Simplified workflow to provide basic results",
            complexity=TaskComplexity.SIMPLE,
            steps=fallback_steps,
            estimated_total_duration=20,
            success_criteria=["Basic analysis completed"],
            created_at=datetime.now(),
            parallel_execution=False
        )
    
    def _estimate_recovery_probability(self, failure_type: str, root_cause: str) -> float:
        """Estimate probability of successful recovery."""
        base_probabilities = {
            "connectivity": 0.9,
            "timeout": 0.8,
            "memory": 0.7,
            "permission": 0.6,
            "data": 0.5,
            "unknown": 0.3
        }
        
        for cause_type, probability in base_probabilities.items():
            if cause_type in root_cause.lower():
                return probability
        
        return 0.4  # Default probability