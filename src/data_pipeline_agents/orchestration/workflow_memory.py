"""
Workflow Memory System with Vector Database Integration.
"""

import json
import uuid
import hashlib
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import asdict
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import pickle
import os

from .models import WorkflowContext, AgentType, WorkflowStatus


class WorkflowMemory:
    """
    Persistent memory system for storing and retrieving workflow context using vector embeddings.
    """
    
    def __init__(self, memory_dir: str = "workflow_memory", embedding_model: str = "all-MiniLM-L6-v2"):
        self.memory_dir = memory_dir
        self.embedding_model_name = embedding_model
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)
        self.embedding_dim = 384  # Dimension for all-MiniLM-L6-v2
        
        # Initialize FAISS index for similarity search
        self.index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product for cosine similarity
        
        # Storage for metadata
        self.workflow_metadata = {}  # workflow_id -> WorkflowContext
        self.index_to_workflow = {}  # index_position -> workflow_id
        
        # Create memory directory
        os.makedirs(memory_dir, exist_ok=True)
        
        # Load existing memory if available
        self._load_persistent_memory()
    
    def store_execution_context(self, workflow_id: str, context: Dict[str, Any]) -> bool:
        """
        Store workflow execution context with vector embeddings.
        
        Args:
            workflow_id: Unique workflow identifier
            context: Complete execution context including results, performance metrics
            
        Returns:
            Success status
        """
        try:
            # Extract key information for embedding
            query_text = context.get('query', '')
            results_summary = self._summarize_results(context.get('results', {}))
            agent_sequence = context.get('agent_sequence', [])
            
            # Create text representation for embedding
            embedding_text = self._create_embedding_text(query_text, results_summary, agent_sequence)
            
            # Generate embedding
            embedding = self.embedding_model.encode(embedding_text)
            embedding = embedding / np.linalg.norm(embedding)  # Normalize for cosine similarity
            
            # Store in FAISS index
            current_index = self.index.ntotal
            self.index.add(np.array([embedding]))
            self.index_to_workflow[current_index] = workflow_id
            
            # Create workflow context object
            workflow_context = WorkflowContext(
                workflow_id=workflow_id,
                query_type=self._classify_query_type(query_text),
                agent_sequence=[AgentType(agent) if isinstance(agent, str) else agent 
                               for agent in agent_sequence],
                success=context.get('success', True),
                execution_time=context.get('execution_time', 0),
                key_insights=self._extract_key_insights(context),
                performance_metrics=context.get('performance_metrics', {}),
                created_at=datetime.now()
            )
            
            # Store metadata
            self.workflow_metadata[workflow_id] = workflow_context
            
            # Persist to disk
            self._persist_memory()
            
            return True
            
        except Exception as e:
            print(f"Error storing execution context: {e}")
            return False
    
    def retrieve_similar_workflows(self, query: str, top_k: int = 5, 
                                 similarity_threshold: float = 0.7) -> List[WorkflowContext]:
        """
        Retrieve similar workflow contexts based on query similarity.
        
        Args:
            query: Current query to find similar workflows for
            top_k: Number of similar workflows to retrieve
            similarity_threshold: Minimum similarity score (0-1)
            
        Returns:
            List of similar workflow contexts
        """
        try:
            if self.index.ntotal == 0:
                return []
            
            # Generate embedding for query
            query_embedding = self.embedding_model.encode(query)
            query_embedding = query_embedding / np.linalg.norm(query_embedding)
            
            # Search for similar workflows
            similarities, indices = self.index.search(np.array([query_embedding]), top_k)
            
            # Filter by similarity threshold and retrieve contexts
            similar_workflows = []
            for similarity, index in zip(similarities[0], indices[0]):
                if similarity >= similarity_threshold and index in self.index_to_workflow:
                    workflow_id = self.index_to_workflow[index]
                    if workflow_id in self.workflow_metadata:
                        workflow_context = self.workflow_metadata[workflow_id]
                        # Add similarity score to context
                        workflow_context.performance_metrics['similarity_score'] = float(similarity)
                        similar_workflows.append(workflow_context)
            
            return similar_workflows
            
        except Exception as e:
            print(f"Error retrieving similar workflows: {e}")
            return []
    
    def learn_from_outcomes(self, workflow_id: str, success: bool, metrics: Dict[str, Any]) -> None:
        """
        Learn from workflow outcomes to improve future recommendations.
        
        Args:
            workflow_id: Workflow identifier
            success: Whether the workflow was successful
            metrics: Performance and outcome metrics
        """
        try:
            if workflow_id in self.workflow_metadata:
                # Update workflow context with outcome
                context = self.workflow_metadata[workflow_id]
                context.success = success
                context.performance_metrics.update(metrics)
                
                # Store lessons learned
                if not success:
                    self._record_failure_pattern(context, metrics)
                else:
                    self._record_success_pattern(context, metrics)
                
                # Persist updates
                self._persist_memory()
                
        except Exception as e:
            print(f"Error learning from outcomes: {e}")
    
    def get_workflow_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about stored workflows.
        
        Returns:
            Dictionary with workflow statistics
        """
        if not self.workflow_metadata:
            return {"total_workflows": 0, "success_rate": 0, "avg_execution_time": 0}
        
        contexts = list(self.workflow_metadata.values())
        total_workflows = len(contexts)
        successful_workflows = sum(1 for ctx in contexts if ctx.success)
        
        success_rate = (successful_workflows / total_workflows) * 100 if total_workflows > 0 else 0
        avg_execution_time = sum(ctx.execution_time for ctx in contexts) / total_workflows if total_workflows > 0 else 0
        
        # Agent usage statistics
        agent_usage = {}
        for ctx in contexts:
            for agent in ctx.agent_sequence:
                agent_name = agent.value if hasattr(agent, 'value') else str(agent)
                agent_usage[agent_name] = agent_usage.get(agent_name, 0) + 1
        
        # Query type statistics
        query_types = {}
        for ctx in contexts:
            query_types[ctx.query_type] = query_types.get(ctx.query_type, 0) + 1
        
        return {
            "total_workflows": total_workflows,
            "success_rate": success_rate,
            "avg_execution_time": avg_execution_time,
            "agent_usage": agent_usage,
            "query_types": query_types,
            "memory_size_mb": self._calculate_memory_size()
        }
    
    def _create_embedding_text(self, query: str, results_summary: str, agent_sequence: List) -> str:
        """Create text representation for embedding generation."""
        agents_text = " -> ".join([str(agent) for agent in agent_sequence])
        return f"Query: {query}. Results: {results_summary}. Agents: {agents_text}"
    
    def _summarize_results(self, results: Dict[str, Any]) -> str:
        """Create a summary of workflow results for embedding."""
        if not results:
            return "No results"
        
        # Extract key information from results
        summary_parts = []
        
        if 'final_answer' in results:
            summary_parts.append(f"Answer: {str(results['final_answer'])[:200]}")
        
        if 'metrics' in results:
            metrics = results['metrics']
            metric_summary = ", ".join([f"{k}: {v}" for k, v in metrics.items() if isinstance(v, (int, float))])
            summary_parts.append(f"Metrics: {metric_summary}")
        
        if 'insights' in results:
            insights = results['insights'][:100] if isinstance(results['insights'], str) else str(results['insights'])[:100]
            summary_parts.append(f"Insights: {insights}")
        
        return ". ".join(summary_parts) if summary_parts else "Results processed"
    
    def _classify_query_type(self, query: str) -> str:
        """Classify query into general categories."""
        query_lower = query.lower()
        
        classification_keywords = {
            "kpi_analysis": ["kpi", "metric", "performance", "revenue", "customer"],
            "dashboard": ["dashboard", "visualization", "chart", "report", "graph"],
            "data_quality": ["quality", "clean", "validate", "check", "error"],
            "prediction": ["predict", "forecast", "model", "future", "trend"],
            "segmentation": ["segment", "cluster", "group", "customer", "behavior"],
            "executive": ["executive", "summary", "board", "presentation", "strategic"]
        }
        
        for query_type, keywords in classification_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                return query_type
        
        return "general_analysis"
    
    def _extract_key_insights(self, context: Dict[str, Any]) -> List[str]:
        """Extract key insights from workflow context."""
        insights = []
        
        # Extract insights from results
        results = context.get('results', {})
        if isinstance(results, dict):
            if 'insights' in results:
                if isinstance(results['insights'], list):
                    insights.extend(results['insights'])
                else:
                    insights.append(str(results['insights']))
            
            if 'recommendations' in results:
                if isinstance(results['recommendations'], list):
                    insights.extend(results['recommendations'])
                else:
                    insights.append(str(results['recommendations']))
        
        # Add performance insights
        if context.get('execution_time', 0) > 300:  # 5 minutes
            insights.append("Long execution time - consider optimization")
        
        if context.get('success', True):
            insights.append("Workflow completed successfully")
        else:
            insights.append("Workflow encountered issues")
        
        return insights[:10]  # Limit to top 10 insights
    
    def _record_failure_pattern(self, context: WorkflowContext, metrics: Dict[str, Any]) -> None:
        """Record patterns from failed workflows for learning."""
        failure_patterns_file = os.path.join(self.memory_dir, "failure_patterns.json")
        
        failure_info = {
            "query_type": context.query_type,
            "agent_sequence": [agent.value for agent in context.agent_sequence],
            "error_type": metrics.get('error_type', 'unknown'),
            "timestamp": datetime.now().isoformat()
        }
        
        # Load existing patterns
        patterns = []
        if os.path.exists(failure_patterns_file):
            try:
                with open(failure_patterns_file, 'r') as f:
                    patterns = json.load(f)
            except:
                patterns = []
        
        patterns.append(failure_info)
        
        # Keep only recent patterns (last 1000)
        patterns = patterns[-1000:]
        
        # Save updated patterns
        with open(failure_patterns_file, 'w') as f:
            json.dump(patterns, f, indent=2)
    
    def _record_success_pattern(self, context: WorkflowContext, metrics: Dict[str, Any]) -> None:
        """Record patterns from successful workflows for learning."""
        success_patterns_file = os.path.join(self.memory_dir, "success_patterns.json")
        
        success_info = {
            "query_type": context.query_type,
            "agent_sequence": [agent.value for agent in context.agent_sequence],
            "execution_time": context.execution_time,
            "performance_score": metrics.get('performance_score', 1.0),
            "timestamp": datetime.now().isoformat()
        }
        
        # Load existing patterns
        patterns = []
        if os.path.exists(success_patterns_file):
            try:
                with open(success_patterns_file, 'r') as f:
                    patterns = json.load(f)
            except:
                patterns = []
        
        patterns.append(success_info)
        
        # Keep only recent patterns (last 1000)
        patterns = patterns[-1000:]
        
        # Save updated patterns
        with open(success_patterns_file, 'w') as f:
            json.dump(patterns, f, indent=2)
    
    def _persist_memory(self) -> None:
        """Persist memory to disk."""
        try:
            # Save FAISS index
            index_file = os.path.join(self.memory_dir, "workflow_index.faiss")
            faiss.write_index(self.index, index_file)
            
            # Save metadata
            metadata_file = os.path.join(self.memory_dir, "workflow_metadata.pkl")
            with open(metadata_file, 'wb') as f:
                pickle.dump({
                    'workflow_metadata': self.workflow_metadata,
                    'index_to_workflow': self.index_to_workflow
                }, f)
                
        except Exception as e:
            print(f"Error persisting memory: {e}")
    
    def _load_persistent_memory(self) -> None:
        """Load memory from disk."""
        try:
            # Load FAISS index
            index_file = os.path.join(self.memory_dir, "workflow_index.faiss")
            if os.path.exists(index_file):
                self.index = faiss.read_index(index_file)
            
            # Load metadata
            metadata_file = os.path.join(self.memory_dir, "workflow_metadata.pkl")
            if os.path.exists(metadata_file):
                with open(metadata_file, 'rb') as f:
                    data = pickle.load(f)
                    self.workflow_metadata = data.get('workflow_metadata', {})
                    self.index_to_workflow = data.get('index_to_workflow', {})
                    
        except Exception as e:
            print(f"Error loading persistent memory: {e}")
            # Initialize empty memory on load failure
            self.index = faiss.IndexFlatIP(self.embedding_dim)
            self.workflow_metadata = {}
            self.index_to_workflow = {}
    
    def _calculate_memory_size(self) -> float:
        """Calculate memory usage in MB."""
        try:
            total_size = 0
            
            # FAISS index size
            index_file = os.path.join(self.memory_dir, "workflow_index.faiss")
            if os.path.exists(index_file):
                total_size += os.path.getsize(index_file)
            
            # Metadata size
            metadata_file = os.path.join(self.memory_dir, "workflow_metadata.pkl")
            if os.path.exists(metadata_file):
                total_size += os.path.getsize(metadata_file)
            
            # Pattern files
            for pattern_file in ["failure_patterns.json", "success_patterns.json"]:
                file_path = os.path.join(self.memory_dir, pattern_file)
                if os.path.exists(file_path):
                    total_size += os.path.getsize(file_path)
            
            return total_size / (1024 * 1024)  # Convert to MB
            
        except Exception as e:
            print(f"Error calculating memory size: {e}")
            return 0.0
    
    def clear_old_memories(self, days_threshold: int = 30) -> int:
        """
        Clear workflows older than threshold.
        
        Args:
            days_threshold: Number of days to keep memories
            
        Returns:
            Number of memories cleared
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            cleared_count = 0
            
            # Find old workflows
            old_workflow_ids = []
            for workflow_id, context in self.workflow_metadata.items():
                if context.created_at < cutoff_date:
                    old_workflow_ids.append(workflow_id)
            
            # Remove old workflows
            for workflow_id in old_workflow_ids:
                if workflow_id in self.workflow_metadata:
                    del self.workflow_metadata[workflow_id]
                    cleared_count += 1
            
            # Rebuild index without old workflows
            if cleared_count > 0:
                self._rebuild_index()
                self._persist_memory()
            
            return cleared_count
            
        except Exception as e:
            print(f"Error clearing old memories: {e}")
            return 0
    
    def _rebuild_index(self) -> None:
        """Rebuild FAISS index after removing old workflows."""
        try:
            # Create new index
            new_index = faiss.IndexFlatIP(self.embedding_dim)
            new_index_to_workflow = {}
            
            # Re-add all current workflows
            for workflow_id, context in self.workflow_metadata.items():
                # Recreate embedding (simplified approach)
                embedding_text = f"Query type: {context.query_type}. Agents: {', '.join([str(a) for a in context.agent_sequence])}"
                embedding = self.embedding_model.encode(embedding_text)
                embedding = embedding / np.linalg.norm(embedding)
                
                current_index = new_index.ntotal
                new_index.add(np.array([embedding]))
                new_index_to_workflow[current_index] = workflow_id
            
            # Update references
            self.index = new_index
            self.index_to_workflow = new_index_to_workflow
            
        except Exception as e:
            print(f"Error rebuilding index: {e}")