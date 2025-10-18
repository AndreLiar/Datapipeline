"""
Goal-Based Orchestration System with Success Criteria and Adaptive Planning.
"""

import uuid
import json
from typing import Dict, List, Optional, Any, Set
from datetime import datetime, timedelta
from dataclasses import asdict
import re

from .models import (
    Goal, Criterion, ProgressScore, NewPlan, WorkflowPlan, WorkflowStep,
    AgentType, TaskComplexity, WorkflowStatus
)


class GoalOrchestrator:
    """
    Goal-aware orchestration system that defines success criteria, evaluates progress,
    and dynamically re-plans workflows to achieve business objectives.
    """
    
    def __init__(self):
        self.active_goals = {}  # goal_id -> Goal
        self.goal_progress = {}  # goal_id -> ProgressScore
        self.goal_workflows = {}  # goal_id -> List[workflow_id]
        self.business_metrics = self._initialize_business_metrics()
        self.success_patterns = self._initialize_success_patterns()
        
    def _initialize_business_metrics(self) -> Dict[str, Dict[str, Any]]:
        """Initialize business metrics and their evaluation criteria."""
        return {
            "revenue_analysis": {
                "primary_metrics": ["total_revenue", "revenue_growth", "average_order_value"],
                "success_thresholds": {"revenue_growth": 5.0, "data_quality": 95.0},
                "required_outputs": ["revenue_trend_chart", "kpi_summary", "insights"]
            },
            "customer_analysis": {
                "primary_metrics": ["customer_lifetime_value", "churn_rate", "acquisition_cost"],
                "success_thresholds": {"churn_rate": 5.0, "clv_accuracy": 90.0},
                "required_outputs": ["customer_segments", "retention_analysis", "recommendations"]
            },
            "predictive_modeling": {
                "primary_metrics": ["model_accuracy", "precision", "recall"],
                "success_thresholds": {"model_accuracy": 80.0, "data_completeness": 90.0},
                "required_outputs": ["trained_model", "performance_metrics", "predictions"]
            },
            "operational_dashboard": {
                "primary_metrics": ["dashboard_completeness", "data_freshness", "user_accessibility"],
                "success_thresholds": {"completeness": 95.0, "freshness_hours": 24},
                "required_outputs": ["interactive_dashboard", "kpi_indicators", "drill_down_capability"]
            },
            "executive_reporting": {
                "primary_metrics": ["report_comprehensiveness", "insight_quality", "actionability"],
                "success_thresholds": {"comprehensiveness": 90.0, "insight_count": 5},
                "required_outputs": ["executive_summary", "key_insights", "strategic_recommendations"]
            }
        }
    
    def _initialize_success_patterns(self) -> Dict[str, List[str]]:
        """Initialize patterns that indicate successful outcomes."""
        return {
            "data_quality_indicators": [
                "data quality score > 90%",
                "missing values < 5%",
                "no critical data errors",
                "successful validation checks"
            ],
            "analysis_quality_indicators": [
                "insights generated > 3",
                "statistical significance achieved",
                "clear trends identified",
                "actionable recommendations provided"
            ],
            "visualization_quality_indicators": [
                "interactive features working",
                "data loads within 5 seconds",
                "all chart types rendered",
                "export functionality available"
            ],
            "model_quality_indicators": [
                "accuracy > 80%",
                "cross-validation successful",
                "feature importance identified",
                "predictions generated"
            ]
        }
    
    def define_success_criteria(self, business_objective: str) -> List[Criterion]:
        """
        Define success criteria based on business objective.
        
        Args:
            business_objective: High-level business objective description
            
        Returns:
            List of specific success criteria
        """
        # Classify the business objective
        objective_type = self._classify_business_objective(business_objective)
        
        # Get base criteria for the objective type
        base_criteria = self._get_base_criteria(objective_type)
        
        # Customize criteria based on specific objective details
        customized_criteria = self._customize_criteria(base_criteria, business_objective)
        
        # Add quality and performance criteria
        quality_criteria = self._add_quality_criteria(objective_type)
        
        # Combine all criteria
        all_criteria = customized_criteria + quality_criteria
        
        return all_criteria
    
    def _classify_business_objective(self, objective: str) -> str:
        """Classify business objective into predefined categories."""
        objective_lower = objective.lower()
        
        classification_patterns = {
            "revenue_analysis": ["revenue", "sales", "income", "financial performance", "profit"],
            "customer_analysis": ["customer", "churn", "retention", "clv", "lifetime value", "segmentation"],
            "predictive_modeling": ["predict", "forecast", "model", "machine learning", "future trends"],
            "operational_dashboard": ["dashboard", "monitoring", "operational", "real-time", "kpi tracking"],
            "executive_reporting": ["executive", "summary", "board", "strategic", "management report"],
            "data_quality": ["quality", "validation", "cleaning", "accuracy", "completeness"],
            "market_analysis": ["market", "competitive", "industry", "benchmarking", "positioning"]
        }
        
        for obj_type, keywords in classification_patterns.items():
            if any(keyword in objective_lower for keyword in keywords):
                return obj_type
        
        return "general_analysis"
    
    def _get_base_criteria(self, objective_type: str) -> List[Criterion]:
        """Get base success criteria for objective type."""
        criteria_templates = {
            "revenue_analysis": [
                Criterion("revenue_calculation", "Revenue metrics calculated accurately", 
                         "revenue_accuracy", 95.0, None, 0.3),
                Criterion("trend_analysis", "Revenue trends identified and analyzed", 
                         "trend_completeness", 90.0, None, 0.2),
                Criterion("visualization_quality", "Revenue visualizations created successfully", 
                         "chart_completeness", 100.0, None, 0.2),
                Criterion("insight_generation", "Actionable insights provided", 
                         "insight_count", 3.0, None, 0.3)
            ],
            "customer_analysis": [
                Criterion("segmentation_quality", "Customer segments identified effectively", 
                         "segment_clarity", 85.0, None, 0.25),
                Criterion("retention_analysis", "Customer retention patterns analyzed", 
                         "retention_completeness", 90.0, None, 0.25),
                Criterion("clv_calculation", "Customer lifetime value calculated", 
                         "clv_accuracy", 90.0, None, 0.25),
                Criterion("recommendations", "Actionable customer strategies provided", 
                         "recommendation_count", 5.0, None, 0.25)
            ],
            "predictive_modeling": [
                Criterion("model_accuracy", "Model achieves minimum accuracy threshold", 
                         "accuracy_score", 80.0, None, 0.4),
                Criterion("model_validation", "Model properly validated with cross-validation", 
                         "validation_completeness", 100.0, None, 0.3),
                Criterion("feature_analysis", "Feature importance analyzed and documented", 
                         "feature_completeness", 90.0, None, 0.2),
                Criterion("prediction_generation", "Predictions generated successfully", 
                         "prediction_completeness", 95.0, None, 0.1)
            ]
        }
        
        return criteria_templates.get(objective_type, [
            Criterion("task_completion", "Primary task completed successfully", 
                     "completion_rate", 100.0, None, 0.5),
            Criterion("quality_standard", "Output meets quality standards", 
                     "quality_score", 85.0, None, 0.3),
            Criterion("insights_provided", "Meaningful insights generated", 
                     "insight_quality", 80.0, None, 0.2)
        ])
    
    def _customize_criteria(self, base_criteria: List[Criterion], objective: str) -> List[Criterion]:
        """Customize criteria based on specific objective details."""
        customized = []
        
        for criterion in base_criteria:
            # Adjust weights based on objective priorities
            if "dashboard" in objective.lower() and "visualization" in criterion.name:
                criterion.weight += 0.1
            elif "executive" in objective.lower() and "insight" in criterion.name:
                criterion.weight += 0.15
            elif "predictive" in objective.lower() and "accuracy" in criterion.name:
                criterion.weight += 0.1
            
            # Adjust target values based on complexity
            if "comprehensive" in objective.lower():
                criterion.target_value *= 1.1  # Raise standards for comprehensive analysis
            elif "quick" in objective.lower() or "simple" in objective.lower():
                criterion.target_value *= 0.9  # Lower standards for quick analysis
            
            customized.append(criterion)
        
        return customized
    
    def _add_quality_criteria(self, objective_type: str) -> List[Criterion]:
        """Add quality and performance criteria."""
        quality_criteria = [
            Criterion("execution_efficiency", "Task completed within reasonable time", 
                     "execution_time_minutes", 60.0, None, 0.1),
            Criterion("error_rate", "Minimal errors during execution", 
                     "error_percentage", 5.0, None, 0.1),
            Criterion("data_freshness", "Analysis uses current data", 
                     "data_age_hours", 24.0, None, 0.1)
        ]
        
        # Add objective-specific quality criteria
        if objective_type in ["predictive_modeling", "customer_analysis"]:
            quality_criteria.append(
                Criterion("statistical_significance", "Results are statistically significant", 
                         "p_value", 0.05, None, 0.15)
            )
        
        if objective_type in ["operational_dashboard", "executive_reporting"]:
            quality_criteria.append(
                Criterion("accessibility", "Results accessible to target audience", 
                         "accessibility_score", 90.0, None, 0.1)
            )
        
        return quality_criteria
    
    def create_goal(self, title: str, description: str, business_objective: str, 
                   priority: int = 1, deadline: Optional[datetime] = None, owner: str = "system") -> str:
        """
        Create a new goal with defined success criteria.
        
        Args:
            title: Goal title
            description: Detailed goal description
            business_objective: Business objective this goal supports
            priority: Goal priority (1-10)
            deadline: Optional deadline
            owner: Goal owner
            
        Returns:
            Goal ID
        """
        goal_id = f"goal_{uuid.uuid4().hex[:8]}"
        
        # Define success criteria
        criteria = self.define_success_criteria(business_objective)
        
        # Create goal object
        goal = Goal(
            goal_id=goal_id,
            title=title,
            description=description,
            criteria=criteria,
            priority=priority,
            deadline=deadline,
            owner=owner
        )
        
        # Store goal
        self.active_goals[goal_id] = goal
        self.goal_progress[goal_id] = ProgressScore(
            overall_score=0.0,
            completed_criteria=0,
            total_criteria=len(criteria),
            bottlenecks=[],
            recommendations=[],
            estimated_completion_time=None
        )
        self.goal_workflows[goal_id] = []
        
        return goal_id
    
    def evaluate_progress(self, current_results: Dict[str, Any], goal_id: Optional[str] = None) -> ProgressScore:
        """
        Evaluate progress against goal criteria.
        
        Args:
            current_results: Current execution results and metrics
            goal_id: Specific goal to evaluate (if None, evaluates all active goals)
            
        Returns:
            Progress score with recommendations
        """
        if goal_id and goal_id not in self.active_goals:
            raise ValueError(f"Goal {goal_id} not found")
        
        goals_to_evaluate = [goal_id] if goal_id else list(self.active_goals.keys())
        
        if not goals_to_evaluate:
            return ProgressScore(0.0, 0, 0, [], ["No active goals to evaluate"], None)
        
        # For now, evaluate the first/specified goal
        target_goal_id = goals_to_evaluate[0]
        goal = self.active_goals[target_goal_id]
        
        # Evaluate each criterion
        completed_criteria = 0
        total_score = 0.0
        bottlenecks = []
        recommendations = []
        
        for criterion in goal.criteria:
            # Extract metric value from results
            metric_value = self._extract_metric_value(criterion.metric_name, current_results)
            criterion.current_value = metric_value
            
            # Evaluate criterion achievement
            if metric_value is not None:
                if self._is_criterion_achieved(criterion, metric_value):
                    criterion.achieved = True
                    completed_criteria += 1
                    total_score += criterion.weight
                else:
                    # Partial credit based on progress
                    progress_ratio = min(metric_value / criterion.target_value, 1.0)
                    total_score += criterion.weight * progress_ratio
                    
                    # Identify bottlenecks
                    if progress_ratio < 0.5:
                        bottlenecks.append(f"Low progress on {criterion.name}: {metric_value:.1f}/{criterion.target_value:.1f}")
            else:
                bottlenecks.append(f"Missing data for {criterion.name}")
        
        # Generate recommendations
        recommendations = self._generate_progress_recommendations(goal, bottlenecks, current_results)
        
        # Estimate completion time
        completion_time = self._estimate_completion_time(goal, completed_criteria, total_score)
        
        # Create progress score
        progress_score = ProgressScore(
            overall_score=total_score,
            completed_criteria=completed_criteria,
            total_criteria=len(goal.criteria),
            bottlenecks=bottlenecks,
            recommendations=recommendations,
            estimated_completion_time=completion_time
        )
        
        # Update stored progress
        self.goal_progress[target_goal_id] = progress_score
        
        return progress_score
    
    def replan_workflow(self, current_state: Dict[str, Any], target_goals: List[Goal]) -> NewPlan:
        """
        Re-plan workflow based on current state and target goals.
        
        Args:
            current_state: Current workflow state and progress
            target_goals: Goals to optimize for
            
        Returns:
            New optimized workflow plan
        """
        if not target_goals:
            raise ValueError("At least one target goal required for re-planning")
        
        # Analyze current state
        current_plan_id = current_state.get('workflow_id', 'unknown')
        completed_steps = current_state.get('completed_steps', [])
        current_results = current_state.get('results', {})
        
        # Identify gaps and opportunities
        gaps = self._identify_goal_gaps(target_goals, current_results)
        opportunities = self._identify_optimization_opportunities(current_state, target_goals)
        
        # Generate new workflow steps
        new_steps = self._generate_optimized_steps(gaps, opportunities, current_state)
        
        # Create new plan
        plan_id = f"replan_{uuid.uuid4().hex[:8]}"
        changes_made = self._document_changes(completed_steps, new_steps)
        
        new_plan = NewPlan(
            plan_id=plan_id,
            original_plan_id=current_plan_id,
            changes_made=changes_made,
            new_steps=new_steps,
            reasoning=self._generate_replan_reasoning(gaps, opportunities),
            expected_improvement=self._calculate_expected_improvement(target_goals, new_steps)
        )
        
        return new_plan
    
    def _extract_metric_value(self, metric_name: str, results: Dict[str, Any]) -> Optional[float]:
        """Extract metric value from results dictionary."""
        # Direct lookup
        if metric_name in results:
            value = results[metric_name]
            return float(value) if isinstance(value, (int, float)) else None
        
        # Nested lookup
        for key, value in results.items():
            if isinstance(value, dict) and metric_name in value:
                nested_value = value[metric_name]
                return float(nested_value) if isinstance(nested_value, (int, float)) else None
        
        # Pattern matching for common metrics
        metric_patterns = {
            "accuracy_score": ["accuracy", "acc", "score"],
            "revenue_accuracy": ["revenue", "total_revenue", "sales"],
            "completion_rate": ["completion", "progress", "done"],
            "error_percentage": ["error", "errors", "failure_rate"],
            "insight_count": ["insights", "recommendations", "findings"]
        }
        
        patterns = metric_patterns.get(metric_name, [metric_name])
        for pattern in patterns:
            for key, value in results.items():
                if pattern.lower() in key.lower():
                    return float(value) if isinstance(value, (int, float)) else None
        
        return None
    
    def _is_criterion_achieved(self, criterion: Criterion, metric_value: float) -> bool:
        """Check if criterion is achieved based on metric value."""
        # For most metrics, higher is better
        if criterion.metric_name in ["error_percentage", "execution_time_minutes", "data_age_hours", "p_value"]:
            # For these metrics, lower is better
            return metric_value <= criterion.target_value
        else:
            # For most metrics, higher is better
            return metric_value >= criterion.target_value
    
    def _generate_progress_recommendations(self, goal: Goal, bottlenecks: List[str], 
                                         current_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations to improve progress."""
        recommendations = []
        
        # Address bottlenecks
        for bottleneck in bottlenecks:
            if "accuracy" in bottleneck.lower():
                recommendations.append("Consider feature engineering or model tuning to improve accuracy")
            elif "data" in bottleneck.lower():
                recommendations.append("Ensure data quality and completeness before analysis")
            elif "insight" in bottleneck.lower():
                recommendations.append("Focus on generating more actionable insights from analysis")
            elif "visualization" in bottleneck.lower():
                recommendations.append("Enhance visualizations with interactive features")
        
        # General recommendations based on goal type
        if any("model" in criterion.name.lower() for criterion in goal.criteria):
            recommendations.append("Consider ensemble methods or advanced algorithms")
        
        if any("dashboard" in criterion.name.lower() for criterion in goal.criteria):
            recommendations.append("Ensure dashboard responsiveness and user experience")
        
        # Time-based recommendations
        if goal.deadline and datetime.now() + timedelta(hours=24) > goal.deadline:
            recommendations.append("Consider simplifying analysis to meet deadline")
        
        return recommendations[:5]  # Limit to top 5 recommendations
    
    def _estimate_completion_time(self, goal: Goal, completed_criteria: int, total_score: float) -> Optional[int]:
        """Estimate time to complete goal in minutes."""
        if completed_criteria == len(goal.criteria):
            return 0  # Already complete
        
        remaining_criteria = len(goal.criteria) - completed_criteria
        
        # Base time estimates per criterion type
        time_estimates = {
            "model": 45,
            "analysis": 30,
            "visualization": 20,
            "calculation": 15,
            "quality": 10
        }
        
        total_time = 0
        for criterion in goal.criteria:
            if not criterion.achieved:
                # Estimate time based on criterion type
                criterion_time = 30  # Default
                for criterion_type, time_estimate in time_estimates.items():
                    if criterion_type in criterion.name.lower():
                        criterion_time = time_estimate
                        break
                
                # Adjust based on current progress
                if criterion.current_value:
                    progress_ratio = min(criterion.current_value / criterion.target_value, 1.0)
                    criterion_time *= (1.0 - progress_ratio)
                
                total_time += criterion_time
        
        return max(int(total_time), 5)  # Minimum 5 minutes
    
    def _identify_goal_gaps(self, goals: List[Goal], current_results: Dict[str, Any]) -> List[str]:
        """Identify gaps between current results and goal requirements."""
        gaps = []
        
        for goal in goals:
            for criterion in goal.criteria:
                metric_value = self._extract_metric_value(criterion.metric_name, current_results)
                
                if metric_value is None:
                    gaps.append(f"Missing metric: {criterion.metric_name} for {criterion.name}")
                elif not self._is_criterion_achieved(criterion, metric_value):
                    gap_size = abs(criterion.target_value - metric_value)
                    gaps.append(f"Gap in {criterion.name}: {gap_size:.1f} points below target")
        
        return gaps
    
    def _identify_optimization_opportunities(self, current_state: Dict[str, Any], 
                                           goals: List[Goal]) -> List[str]:
        """Identify opportunities to optimize workflow for goal achievement."""
        opportunities = []
        
        # Analyze current workflow efficiency
        execution_time = current_state.get('execution_time', 0)
        if execution_time > 300:  # 5 minutes
            opportunities.append("Optimize workflow for faster execution")
        
        # Analyze agent utilization
        agent_sequence = current_state.get('agent_sequence', [])
        if len(agent_sequence) > 3:
            opportunities.append("Consider parallel agent execution where possible")
        
        # Goal-specific opportunities
        for goal in goals:
            high_weight_criteria = [c for c in goal.criteria if c.weight > 0.3]
            if high_weight_criteria:
                opportunities.append(f"Focus on high-impact criteria: {', '.join([c.name for c in high_weight_criteria])}")
        
        return opportunities
    
    def _generate_optimized_steps(self, gaps: List[str], opportunities: List[str], 
                                current_state: Dict[str, Any]) -> List[WorkflowStep]:
        """Generate optimized workflow steps to address gaps and opportunities."""
        steps = []
        step_priority = 1
        
        # Address critical gaps first
        for gap in gaps[:3]:  # Focus on top 3 gaps
            if "missing metric" in gap.lower():
                steps.append(WorkflowStep(
                    agent_type=self._select_agent_for_gap(gap),
                    task_description=f"Calculate missing metric: {self._extract_metric_from_gap(gap)}",
                    expected_output=f"Metric value for {self._extract_metric_from_gap(gap)}",
                    dependencies=[],
                    estimated_duration=20,
                    priority=step_priority
                ))
                step_priority += 1
            elif "gap in" in gap.lower():
                steps.append(WorkflowStep(
                    agent_type=self._select_agent_for_improvement(gap),
                    task_description=f"Improve performance: {gap}",
                    expected_output=f"Enhanced results addressing: {gap}",
                    dependencies=[],
                    estimated_duration=30,
                    priority=step_priority
                ))
                step_priority += 1
        
        # Add optimization steps
        for opportunity in opportunities[:2]:  # Focus on top 2 opportunities
            if "parallel" in opportunity.lower():
                # Split current step into parallel steps
                continue  # Would implement parallel execution logic
            else:
                steps.append(WorkflowStep(
                    agent_type=AgentType.DATA_ANALYST,
                    task_description=f"Optimization: {opportunity}",
                    expected_output=f"Optimized workflow component",
                    dependencies=[],
                    estimated_duration=15,
                    priority=step_priority
                ))
                step_priority += 1
        
        return steps
    
    def _select_agent_for_gap(self, gap: str) -> AgentType:
        """Select appropriate agent to address a specific gap."""
        gap_lower = gap.lower()
        
        if any(keyword in gap_lower for keyword in ["model", "accuracy", "prediction"]):
            return AgentType.DATA_SCIENTIST
        elif any(keyword in gap_lower for keyword in ["data", "quality", "extraction"]):
            return AgentType.DATA_ENGINEER
        else:
            return AgentType.DATA_ANALYST
    
    def _select_agent_for_improvement(self, gap: str) -> AgentType:
        """Select appropriate agent for improvement tasks."""
        return self._select_agent_for_gap(gap)  # Same logic for now
    
    def _extract_metric_from_gap(self, gap: str) -> str:
        """Extract metric name from gap description."""
        # Simple regex to extract metric name
        match = re.search(r"Missing metric: (\w+)", gap)
        return match.group(1) if match else "unknown_metric"
    
    def _document_changes(self, completed_steps: List[str], new_steps: List[WorkflowStep]) -> List[str]:
        """Document changes made in re-planning."""
        changes = []
        
        if len(new_steps) > len(completed_steps):
            changes.append(f"Added {len(new_steps) - len(completed_steps)} optimization steps")
        
        agent_types = set(step.agent_type for step in new_steps)
        changes.append(f"Involves {len(agent_types)} agent types: {', '.join([a.value for a in agent_types])}")
        
        total_duration = sum(step.estimated_duration for step in new_steps)
        changes.append(f"Estimated total duration: {total_duration} minutes")
        
        return changes
    
    def _generate_replan_reasoning(self, gaps: List[str], opportunities: List[str]) -> str:
        """Generate reasoning for the re-plan."""
        reasoning_parts = []
        
        if gaps:
            reasoning_parts.append(f"Addressing {len(gaps)} identified gaps in goal achievement")
        
        if opportunities:
            reasoning_parts.append(f"Leveraging {len(opportunities)} optimization opportunities")
        
        reasoning_parts.append("Re-planned to maximize goal achievement probability")
        
        return ". ".join(reasoning_parts)
    
    def _calculate_expected_improvement(self, goals: List[Goal], new_steps: List[WorkflowStep]) -> str:
        """Calculate expected improvement from new plan."""
        improvement_factors = []
        
        # Calculate improvement based on step focus
        if any("accuracy" in step.task_description.lower() for step in new_steps):
            improvement_factors.append("15-25% accuracy improvement expected")
        
        if any("optimization" in step.task_description.lower() for step in new_steps):
            improvement_factors.append("30-40% execution time reduction expected")
        
        if any("metric" in step.task_description.lower() for step in new_steps):
            improvement_factors.append("Complete goal criteria coverage expected")
        
        return ". ".join(improvement_factors) if improvement_factors else "Improved goal achievement expected"