"""
Sophisticated Error Handling and Recovery System.
"""

import json
import uuid
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
import re

from .models import (
    FailurePattern, WorkflowStep, WorkflowPlan, AgentType, 
    TaskComplexity, WorkflowStatus, RecoveryPlan
)


@dataclass
class ErrorContext:
    """Context information for error analysis."""
    error_type: str
    error_message: str
    agent_type: AgentType
    task_description: str
    execution_time: int
    memory_usage: float
    retry_count: int
    timestamp: datetime
    context_data: Dict[str, Any]


class ErrorRecoverySystem:
    """
    Advanced error handling and recovery system with pattern detection and adaptive strategies.
    """
    
    def __init__(self, max_error_history: int = 1000):
        self.max_error_history = max_error_history
        self.error_history = deque(maxlen=max_error_history)
        self.failure_patterns = {}
        self.recovery_strategies = self._initialize_recovery_strategies()
        self.checkpoints = {}  # workflow_id -> checkpoint_data
        
    def _initialize_recovery_strategies(self) -> Dict[str, Dict[str, Any]]:
        """Initialize recovery strategies for different error types."""
        return {
            # Database connectivity issues
            "database_connection": {
                "strategies": [
                    {"name": "retry_with_backoff", "success_rate": 0.8, "duration": 30},
                    {"name": "switch_connection_pool", "success_rate": 0.9, "duration": 60},
                    {"name": "fallback_to_cached_data", "success_rate": 0.6, "duration": 15}
                ],
                "max_retries": 3,
                "escalation_threshold": 3
            },
            
            # Timeout errors
            "timeout_error": {
                "strategies": [
                    {"name": "extend_timeout", "success_rate": 0.7, "duration": 45},
                    {"name": "optimize_query", "success_rate": 0.8, "duration": 30},
                    {"name": "chunk_processing", "success_rate": 0.9, "duration": 90}
                ],
                "max_retries": 2,
                "escalation_threshold": 2
            },
            
            # Memory issues
            "memory_error": {
                "strategies": [
                    {"name": "reduce_batch_size", "success_rate": 0.9, "duration": 45},
                    {"name": "garbage_collection", "success_rate": 0.7, "duration": 10},
                    {"name": "stream_processing", "success_rate": 0.95, "duration": 120}
                ],
                "max_retries": 2,
                "escalation_threshold": 1
            },
            
            # Data quality issues
            "data_quality": {
                "strategies": [
                    {"name": "clean_invalid_data", "success_rate": 0.8, "duration": 30},
                    {"name": "interpolate_missing_values", "success_rate": 0.7, "duration": 20},
                    {"name": "exclude_problematic_data", "success_rate": 0.6, "duration": 15}
                ],
                "max_retries": 2,
                "escalation_threshold": 2
            },
            
            # Permission/access errors
            "permission_error": {
                "strategies": [
                    {"name": "request_elevated_access", "success_rate": 0.9, "duration": 5},
                    {"name": "use_alternative_endpoint", "success_rate": 0.7, "duration": 20},
                    {"name": "read_only_analysis", "success_rate": 0.5, "duration": 30}
                ],
                "max_retries": 1,
                "escalation_threshold": 1
            },
            
            # Model/algorithm errors
            "algorithm_error": {
                "strategies": [
                    {"name": "adjust_parameters", "success_rate": 0.8, "duration": 30},
                    {"name": "use_simpler_model", "success_rate": 0.9, "duration": 45},
                    {"name": "fallback_to_statistical", "success_rate": 0.7, "duration": 25}
                ],
                "max_retries": 2,
                "escalation_threshold": 2
            }
        }
    
    def record_error(self, error: Exception, context: Dict[str, Any]) -> str:
        """
        Record error with context for pattern analysis.
        
        Args:
            error: Exception that occurred
            context: Execution context
            
        Returns:
            Error record ID
        """
        error_id = f"err_{uuid.uuid4().hex[:8]}"
        
        error_context = ErrorContext(
            error_type=self._classify_error(error),
            error_message=str(error),
            agent_type=AgentType(context.get('agent_type', 'DataAnalyst')),
            task_description=context.get('task_description', ''),
            execution_time=context.get('execution_time', 0),
            memory_usage=context.get('memory_usage', 0.0),
            retry_count=context.get('retry_count', 0),
            timestamp=datetime.now(),
            context_data=context
        )
        
        self.error_history.append((error_id, error_context))
        
        # Update failure patterns
        self._update_failure_patterns(error_context)
        
        return error_id
    
    def detect_failure_patterns(self, error_log: List[Exception]) -> FailurePattern:
        """
        Detect patterns in failure sequences.
        
        Args:
            error_log: Recent error log entries
            
        Returns:
            Detected failure pattern
        """
        # Analyze recent errors for patterns
        recent_errors = list(self.error_history)[-50:] if len(self.error_history) >= 50 else list(self.error_history)
        
        if not recent_errors:
            return self._create_empty_pattern()
        
        # Group errors by type
        error_type_counts = defaultdict(int)
        agent_error_counts = defaultdict(int)
        common_messages = defaultdict(int)
        
        for error_id, error_ctx in recent_errors:
            error_type_counts[error_ctx.error_type] += 1
            agent_error_counts[error_ctx.agent_type.value] += 1
            
            # Extract common error message patterns
            message_pattern = self._extract_message_pattern(error_ctx.error_message)
            if message_pattern:
                common_messages[message_pattern] += 1
        
        # Find most common pattern
        most_common_error_type = max(error_type_counts, key=error_type_counts.get)
        frequency = error_type_counts[most_common_error_type]
        
        # Analyze causes
        common_causes = self._analyze_common_causes(most_common_error_type, recent_errors)
        
        # Generate solutions
        suggested_solutions = self._generate_solutions(most_common_error_type, common_causes)
        
        # Calculate confidence based on pattern frequency
        confidence = min(frequency / len(recent_errors), 1.0)
        
        return FailurePattern(
            pattern_id=f"pattern_{uuid.uuid4().hex[:8]}",
            failure_type=most_common_error_type,
            common_causes=common_causes,
            affected_agents=[AgentType(agent) for agent in agent_error_counts.keys()],
            frequency=frequency,
            suggested_solutions=suggested_solutions,
            confidence=confidence
        )
    
    def suggest_alternative_approaches(self, failed_approach: str) -> List[str]:
        """
        Suggest alternative approaches based on failure analysis.
        
        Args:
            failed_approach: Description of the failed approach
            
        Returns:
            List of alternative approaches
        """
        # Classify the failed approach
        approach_type = self._classify_approach(failed_approach)
        
        # Generate alternatives based on approach type
        alternatives = {
            "sql_query": [
                "Optimize query with indexes and smaller result sets",
                "Break complex query into simpler sub-queries",
                "Use cached results or pre-computed aggregations",
                "Switch to streaming query processing"
            ],
            "data_processing": [
                "Process data in smaller chunks or batches",
                "Use more efficient data structures (e.g., columnar)",
                "Implement parallel processing where possible",
                "Apply data sampling for large datasets"
            ],
            "machine_learning": [
                "Try simpler model with fewer parameters",
                "Use feature selection to reduce dimensionality",
                "Apply cross-validation with smaller folds",
                "Switch to online learning approach"
            ],
            "visualization": [
                "Create simpler charts with aggregated data",
                "Use static images instead of interactive plots",
                "Implement data pagination for large datasets",
                "Generate summary visualizations only"
            ],
            "data_extraction": [
                "Extract data in smaller time windows",
                "Use incremental extraction instead of full load",
                "Implement data compression during extraction",
                "Add retry logic with exponential backoff"
            ]
        }
        
        return alternatives.get(approach_type, [
            "Simplify the approach and reduce complexity",
            "Break the task into smaller, manageable steps",
            "Use alternative tools or methods",
            "Implement progressive processing with checkpoints"
        ])
    
    def implement_rollback_strategy(self, checkpoint: Dict[str, Any]) -> bool:
        """
        Implement rollback to a previous checkpoint.
        
        Args:
            checkpoint: Checkpoint data to rollback to
            
        Returns:
            Success status of rollback
        """
        try:
            workflow_id = checkpoint.get('workflow_id')
            if not workflow_id:
                return False
            
            # Validate checkpoint data
            required_fields = ['workflow_state', 'agent_states', 'timestamp']
            if not all(field in checkpoint for field in required_fields):
                return False
            
            # Check if checkpoint is recent enough (within last hour)
            checkpoint_time = datetime.fromisoformat(checkpoint['timestamp'])
            if datetime.now() - checkpoint_time > timedelta(hours=1):
                return False
            
            # Implement rollback logic
            rollback_steps = [
                self._reset_agent_states(checkpoint['agent_states']),
                self._restore_workflow_state(checkpoint['workflow_state']),
                self._clear_intermediate_results(workflow_id),
                self._reset_error_counters(workflow_id)
            ]
            
            # Execute rollback steps
            for step_func in rollback_steps:
                if not step_func:
                    return False
            
            # Record successful rollback
            self._record_rollback_success(workflow_id, checkpoint)
            
            return True
            
        except Exception as e:
            print(f"Error implementing rollback: {e}")
            return False
    
    def create_checkpoint(self, workflow_id: str, workflow_state: Dict[str, Any], 
                         agent_states: Dict[str, Any]) -> str:
        """
        Create a checkpoint for rollback capability.
        
        Args:
            workflow_id: Workflow identifier
            workflow_state: Current workflow state
            agent_states: Current agent states
            
        Returns:
            Checkpoint identifier
        """
        checkpoint_id = f"checkpoint_{uuid.uuid4().hex[:8]}"
        
        checkpoint_data = {
            'checkpoint_id': checkpoint_id,
            'workflow_id': workflow_id,
            'workflow_state': workflow_state.copy(),
            'agent_states': agent_states.copy(),
            'timestamp': datetime.now().isoformat(),
            'memory_snapshot': self._create_memory_snapshot(workflow_id)
        }
        
        self.checkpoints[workflow_id] = checkpoint_data
        
        # Keep only recent checkpoints (last 10 per workflow)
        self._cleanup_old_checkpoints(workflow_id)
        
        return checkpoint_id
    
    def get_recovery_recommendation(self, error_type: str, retry_count: int, 
                                  context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get recovery recommendation based on error analysis.
        
        Args:
            error_type: Type of error encountered
            retry_count: Number of retries already attempted
            context: Current execution context
            
        Returns:
            Recovery recommendation with strategy and parameters
        """
        # Get recovery strategies for error type
        strategies = self.recovery_strategies.get(error_type, {})
        if not strategies:
            return self._get_generic_recovery_recommendation(retry_count)
        
        max_retries = strategies.get('max_retries', 3)
        escalation_threshold = strategies.get('escalation_threshold', 2)
        
        # Check if we should escalate
        if retry_count >= escalation_threshold:
            return {
                "action": "escalate",
                "reason": f"Exceeded retry threshold ({retry_count} >= {escalation_threshold})",
                "next_steps": ["Manual intervention required", "Consider alternative approach"],
                "estimated_duration": 0
            }
        
        # Check if we've exceeded max retries
        if retry_count >= max_retries:
            return {
                "action": "abort",
                "reason": f"Maximum retries exceeded ({retry_count} >= {max_retries})",
                "next_steps": ["Task aborted", "Consider workflow redesign"],
                "estimated_duration": 0
            }
        
        # Select best strategy based on success rate and context
        available_strategies = strategies.get('strategies', [])
        best_strategy = self._select_best_strategy(available_strategies, context, retry_count)
        
        return {
            "action": "retry",
            "strategy": best_strategy['name'],
            "reason": f"Applying {best_strategy['name']} strategy",
            "success_probability": best_strategy['success_rate'],
            "estimated_duration": best_strategy['duration'],
            "parameters": self._get_strategy_parameters(best_strategy['name'], context)
        }
    
    def _classify_error(self, error: Exception) -> str:
        """Classify error type for pattern analysis."""
        error_message = str(error).lower()
        error_type = type(error).__name__.lower()
        
        if any(keyword in error_message for keyword in ['connection', 'connect', 'database']):
            return "database_connection"
        elif any(keyword in error_message for keyword in ['timeout', 'time out']):
            return "timeout_error"
        elif any(keyword in error_message for keyword in ['memory', 'out of memory', 'oom']):
            return "memory_error"
        elif any(keyword in error_message for keyword in ['permission', 'access', 'forbidden']):
            return "permission_error"
        elif any(keyword in error_message for keyword in ['data', 'invalid', 'null', 'missing']):
            return "data_quality"
        elif any(keyword in error_message for keyword in ['model', 'algorithm', 'convergence']):
            return "algorithm_error"
        else:
            return "unknown_error"
    
    def _update_failure_patterns(self, error_context: ErrorContext) -> None:
        """Update failure patterns with new error data."""
        pattern_key = f"{error_context.error_type}_{error_context.agent_type.value}"
        
        if pattern_key not in self.failure_patterns:
            self.failure_patterns[pattern_key] = {
                "count": 0,
                "first_seen": error_context.timestamp,
                "last_seen": error_context.timestamp,
                "common_messages": defaultdict(int),
                "avg_execution_time": 0,
                "total_execution_time": 0
            }
        
        pattern = self.failure_patterns[pattern_key]
        pattern["count"] += 1
        pattern["last_seen"] = error_context.timestamp
        pattern["common_messages"][error_context.error_message] += 1
        pattern["total_execution_time"] += error_context.execution_time
        pattern["avg_execution_time"] = pattern["total_execution_time"] / pattern["count"]
    
    def _create_empty_pattern(self) -> FailurePattern:
        """Create empty failure pattern when no patterns detected."""
        return FailurePattern(
            pattern_id=f"empty_{uuid.uuid4().hex[:8]}",
            failure_type="no_pattern",
            common_causes=["Insufficient error data"],
            affected_agents=[],
            frequency=0,
            suggested_solutions=["Continue monitoring for patterns"],
            confidence=0.0
        )
    
    def _extract_message_pattern(self, error_message: str) -> Optional[str]:
        """Extract common pattern from error message."""
        # Remove specific numbers, IDs, and timestamps
        pattern = re.sub(r'\d+', '<NUM>', error_message)
        pattern = re.sub(r'[a-fA-F0-9-]{8,}', '<ID>', pattern)
        pattern = re.sub(r'\d{4}-\d{2}-\d{2}', '<DATE>', pattern)
        
        return pattern if len(pattern) < len(error_message) else None
    
    def _analyze_common_causes(self, error_type: str, recent_errors: List[Tuple[str, ErrorContext]]) -> List[str]:
        """Analyze common causes for specific error type."""
        causes = []
        
        type_errors = [ctx for _, ctx in recent_errors if ctx.error_type == error_type]
        if not type_errors:
            return ["Unknown cause"]
        
        # Analyze execution time patterns
        avg_exec_time = sum(ctx.execution_time for ctx in type_errors) / len(type_errors)
        if avg_exec_time > 300:  # 5 minutes
            causes.append("Long execution times indicating resource constraints")
        
        # Analyze memory usage patterns
        memory_usage = [ctx.memory_usage for ctx in type_errors if ctx.memory_usage > 0]
        if memory_usage and sum(memory_usage) / len(memory_usage) > 1024:  # > 1GB
            causes.append("High memory usage patterns")
        
        # Analyze retry patterns
        high_retry_count = sum(1 for ctx in type_errors if ctx.retry_count > 2)
        if high_retry_count > len(type_errors) * 0.5:
            causes.append("Persistent issues requiring multiple retries")
        
        # Agent-specific causes
        agent_types = set(ctx.agent_type for ctx in type_errors)
        if len(agent_types) == 1:
            causes.append(f"Issues specific to {list(agent_types)[0].value} agent")
        
        return causes if causes else ["General system instability"]
    
    def _generate_solutions(self, error_type: str, common_causes: List[str]) -> List[str]:
        """Generate solutions based on error type and causes."""
        solutions = []
        
        # Error-type specific solutions
        error_solutions = {
            "database_connection": [
                "Implement connection pooling with retry logic",
                "Add database health checks before operations",
                "Use connection timeouts and circuit breakers"
            ],
            "timeout_error": [
                "Optimize query performance with proper indexing",
                "Implement query timeout with graceful degradation",
                "Use asynchronous processing for long operations"
            ],
            "memory_error": [
                "Implement streaming data processing",
                "Use data chunking and pagination",
                "Add memory monitoring and garbage collection"
            ]
        }
        
        solutions.extend(error_solutions.get(error_type, []))
        
        # Cause-specific solutions
        for cause in common_causes:
            if "resource constraints" in cause.lower():
                solutions.append("Scale system resources or optimize resource usage")
            elif "high memory" in cause.lower():
                solutions.append("Implement memory-efficient algorithms")
            elif "multiple retries" in cause.lower():
                solutions.append("Review and improve error handling logic")
        
        return list(set(solutions))  # Remove duplicates
    
    def _classify_approach(self, approach_description: str) -> str:
        """Classify the type of approach that failed."""
        description_lower = approach_description.lower()
        
        if any(keyword in description_lower for keyword in ['select', 'query', 'sql']):
            return "sql_query"
        elif any(keyword in description_lower for keyword in ['process', 'transform', 'clean']):
            return "data_processing"
        elif any(keyword in description_lower for keyword in ['model', 'predict', 'train']):
            return "machine_learning"
        elif any(keyword in description_lower for keyword in ['chart', 'plot', 'visualization']):
            return "visualization"
        elif any(keyword in description_lower for keyword in ['extract', 'load', 'import']):
            return "data_extraction"
        else:
            return "general"
    
    def _reset_agent_states(self, agent_states: Dict[str, Any]) -> bool:
        """Reset agent states to checkpoint values."""
        try:
            # Implementation would depend on agent state management system
            # For now, return True as placeholder
            return True
        except Exception:
            return False
    
    def _restore_workflow_state(self, workflow_state: Dict[str, Any]) -> bool:
        """Restore workflow state to checkpoint values."""
        try:
            # Implementation would depend on workflow state management
            # For now, return True as placeholder
            return True
        except Exception:
            return False
    
    def _clear_intermediate_results(self, workflow_id: str) -> bool:
        """Clear intermediate results that may be corrupted."""
        try:
            # Implementation would clear cached/intermediate results
            # For now, return True as placeholder
            return True
        except Exception:
            return False
    
    def _reset_error_counters(self, workflow_id: str) -> bool:
        """Reset error counters for the workflow."""
        try:
            # Reset retry counters and error flags
            # For now, return True as placeholder
            return True
        except Exception:
            return False
    
    def _record_rollback_success(self, workflow_id: str, checkpoint: Dict[str, Any]) -> None:
        """Record successful rollback for analytics."""
        rollback_record = {
            "workflow_id": workflow_id,
            "checkpoint_id": checkpoint.get('checkpoint_id'),
            "rollback_time": datetime.now().isoformat(),
            "success": True
        }
        # Would typically store this in analytics system
    
    def _create_memory_snapshot(self, workflow_id: str) -> Dict[str, Any]:
        """Create memory snapshot for checkpoint."""
        return {
            "workflow_id": workflow_id,
            "timestamp": datetime.now().isoformat(),
            "memory_usage": "snapshot_placeholder"
        }
    
    def _cleanup_old_checkpoints(self, workflow_id: str) -> None:
        """Keep only recent checkpoints for a workflow."""
        # Implementation would maintain only last N checkpoints
        pass
    
    def _get_generic_recovery_recommendation(self, retry_count: int) -> Dict[str, Any]:
        """Get generic recovery recommendation when no specific strategy exists."""
        if retry_count >= 3:
            return {
                "action": "abort",
                "reason": "Maximum generic retries exceeded",
                "next_steps": ["Manual investigation required"],
                "estimated_duration": 0
            }
        else:
            return {
                "action": "retry",
                "strategy": "exponential_backoff",
                "reason": "Generic retry with backoff",
                "success_probability": max(0.3 - (retry_count * 0.1), 0.1),
                "estimated_duration": 30 * (2 ** retry_count),
                "parameters": {"backoff_factor": 2, "base_delay": 30}
            }
    
    def _select_best_strategy(self, strategies: List[Dict[str, Any]], 
                            context: Dict[str, Any], retry_count: int) -> Dict[str, Any]:
        """Select best recovery strategy based on context and history."""
        if not strategies:
            return {"name": "generic_retry", "success_rate": 0.5, "duration": 30}
        
        # Score strategies based on success rate and context
        scored_strategies = []
        for strategy in strategies:
            score = strategy['success_rate']
            
            # Adjust score based on context
            if context.get('memory_usage', 0) > 1024 and 'memory' in strategy['name']:
                score += 0.1
            elif context.get('execution_time', 0) > 300 and 'timeout' in strategy['name']:
                score += 0.1
            
            # Penalize strategies that have failed before
            if retry_count > 0:
                score -= 0.1 * retry_count
            
            scored_strategies.append((score, strategy))
        
        # Return strategy with highest score
        best_strategy = max(scored_strategies, key=lambda x: x[0])[1]
        return best_strategy
    
    def _get_strategy_parameters(self, strategy_name: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Get parameters for specific recovery strategy."""
        strategy_params = {
            "retry_with_backoff": {
                "backoff_factor": 2,
                "base_delay": 10,
                "max_delay": 300
            },
            "extend_timeout": {
                "timeout_multiplier": 2.0,
                "max_timeout": 600
            },
            "reduce_batch_size": {
                "size_reduction_factor": 0.5,
                "min_batch_size": 100
            },
            "chunk_processing": {
                "chunk_size": context.get('original_size', 10000) // 4,
                "parallel_chunks": 2
            }
        }
        
        return strategy_params.get(strategy_name, {})