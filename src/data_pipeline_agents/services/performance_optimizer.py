"""
Performance Optimization Service
Handles dynamic performance optimization, caching, and resource management
"""

import asyncio
import time
import psutil
import logging
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime, timedelta
import redis
from contextlib import asynccontextmanager

from ..config.scaling_config import scaling_config

logger = logging.getLogger(__name__)

class OptimizationLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    AGGRESSIVE = "aggressive"

@dataclass
class PerformanceMetrics:
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    disk_io_read: float
    disk_io_write: float
    network_bytes_sent: float
    network_bytes_recv: float
    active_connections: int
    response_time_avg: float
    response_time_95th: float
    requests_per_second: float
    error_rate: float

class CacheManager:
    def __init__(self):
        self.redis_client = None
        self.local_cache = {}
        self.cache_stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "deletes": 0
        }
        
    async def initialize(self):
        """Initialize cache connections"""
        if scaling_config.cache.enabled:
            try:
                self.redis_client = redis.Redis(
                    host=scaling_config.cache.host,
                    port=scaling_config.cache.port,
                    password=scaling_config.cache.password,
                    db=scaling_config.cache.db,
                    decode_responses=True
                )
                # Test connection
                await asyncio.get_event_loop().run_in_executor(
                    None, self.redis_client.ping
                )
                logger.info("Redis cache initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Redis cache: {e}")
                self.redis_client = None
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            # Try Redis first
            if self.redis_client:
                value = await asyncio.get_event_loop().run_in_executor(
                    None, self.redis_client.get, key
                )
                if value is not None:
                    self.cache_stats["hits"] += 1
                    return json.loads(value)
            
            # Fallback to local cache
            if key in self.local_cache:
                entry = self.local_cache[key]
                if entry["expires"] > datetime.now():
                    self.cache_stats["hits"] += 1
                    return entry["value"]
                else:
                    del self.local_cache[key]
            
            self.cache_stats["misses"] += 1
            return None
            
        except Exception as e:
            logger.error(f"Cache get error for key {key}: {e}")
            self.cache_stats["misses"] += 1
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        try:
            ttl = ttl or scaling_config.cache.ttl_default
            serialized_value = json.dumps(value)
            
            # Try Redis first
            if self.redis_client:
                await asyncio.get_event_loop().run_in_executor(
                    None, self.redis_client.setex, key, ttl, serialized_value
                )
                self.cache_stats["sets"] += 1
                return True
            
            # Fallback to local cache
            self.local_cache[key] = {
                "value": value,
                "expires": datetime.now() + timedelta(seconds=ttl)
            }
            self.cache_stats["sets"] += 1
            return True
            
        except Exception as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache"""
        try:
            deleted = False
            
            # Try Redis first
            if self.redis_client:
                result = await asyncio.get_event_loop().run_in_executor(
                    None, self.redis_client.delete, key
                )
                deleted = result > 0
            
            # Also remove from local cache
            if key in self.local_cache:
                del self.local_cache[key]
                deleted = True
            
            if deleted:
                self.cache_stats["deletes"] += 1
            
            return deleted
            
        except Exception as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.cache_stats["hits"] + self.cache_stats["misses"]
        hit_rate = self.cache_stats["hits"] / total_requests if total_requests > 0 else 0
        
        return {
            **self.cache_stats,
            "hit_rate": hit_rate,
            "total_requests": total_requests
        }

class ConnectionPoolManager:
    def __init__(self):
        self.pools = {}
        self.pool_stats = {}
    
    async def get_pool(self, pool_name: str, creator_func: Callable):
        """Get or create a connection pool"""
        if pool_name not in self.pools:
            self.pools[pool_name] = await creator_func()
            self.pool_stats[pool_name] = {
                "created": 0,
                "acquired": 0,
                "released": 0,
                "errors": 0
            }
        return self.pools[pool_name]
    
    @asynccontextmanager
    async def acquire_connection(self, pool_name: str):
        """Acquire connection from pool with automatic release"""
        pool = self.pools.get(pool_name)
        if not pool:
            raise RuntimeError(f"Pool {pool_name} not found")
        
        connection = None
        try:
            connection = await pool.acquire()
            self.pool_stats[pool_name]["acquired"] += 1
            yield connection
        except Exception as e:
            self.pool_stats[pool_name]["errors"] += 1
            logger.error(f"Connection pool error for {pool_name}: {e}")
            raise
        finally:
            if connection:
                await pool.release(connection)
                self.pool_stats[pool_name]["released"] += 1

class PerformanceOptimizer:
    def __init__(self):
        self.cache_manager = CacheManager()
        self.connection_pool_manager = ConnectionPoolManager()
        self.metrics_history = []
        self.optimization_level = OptimizationLevel.MEDIUM
        self.performance_targets = {
            "max_response_time": 200,  # milliseconds
            "max_cpu_usage": 80,      # percent
            "max_memory_usage": 85,   # percent
            "min_throughput": 100     # requests per second
        }
        self.optimization_actions = []
        
    async def initialize(self):
        """Initialize performance optimizer"""
        await self.cache_manager.initialize()
        logger.info("Performance optimizer initialized")
    
    async def collect_metrics(self) -> PerformanceMetrics:
        """Collect current system performance metrics"""
        try:
            # System metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk_io = psutil.disk_io_counters()
            network_io = psutil.net_io_counters()
            
            # Application metrics (would be collected from actual monitoring)
            # For now, using mock values
            active_connections = len(psutil.net_connections())
            response_time_avg = 150.0  # Mock value
            response_time_95th = 300.0  # Mock value
            requests_per_second = 120.0  # Mock value
            error_rate = 0.01  # Mock value
            
            metrics = PerformanceMetrics(
                timestamp=datetime.now(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                disk_io_read=disk_io.read_bytes if disk_io else 0,
                disk_io_write=disk_io.write_bytes if disk_io else 0,
                network_bytes_sent=network_io.bytes_sent if network_io else 0,
                network_bytes_recv=network_io.bytes_recv if network_io else 0,
                active_connections=active_connections,
                response_time_avg=response_time_avg,
                response_time_95th=response_time_95th,
                requests_per_second=requests_per_second,
                error_rate=error_rate
            )
            
            # Keep last 100 metrics for analysis
            self.metrics_history.append(metrics)
            if len(self.metrics_history) > 100:
                self.metrics_history.pop(0)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}")
            return None
    
    async def analyze_performance(self, metrics: PerformanceMetrics) -> Dict[str, Any]:
        """Analyze performance metrics and identify issues"""
        issues = []
        recommendations = []
        
        # CPU analysis
        if metrics.cpu_percent > self.performance_targets["max_cpu_usage"]:
            issues.append(f"High CPU usage: {metrics.cpu_percent:.1f}%")
            if metrics.cpu_percent > 90:
                recommendations.append("Consider scaling up or optimizing CPU-intensive tasks")
            elif metrics.cpu_percent > 80:
                recommendations.append("Monitor CPU usage and consider optimization")
        
        # Memory analysis
        if metrics.memory_percent > self.performance_targets["max_memory_usage"]:
            issues.append(f"High memory usage: {metrics.memory_percent:.1f}%")
            recommendations.append("Consider increasing memory or optimizing memory usage")
        
        # Response time analysis
        if metrics.response_time_avg > self.performance_targets["max_response_time"]:
            issues.append(f"Slow response time: {metrics.response_time_avg:.1f}ms")
            recommendations.append("Optimize database queries and enable caching")
        
        # Throughput analysis
        if metrics.requests_per_second < self.performance_targets["min_throughput"]:
            issues.append(f"Low throughput: {metrics.requests_per_second:.1f} req/s")
            recommendations.append("Consider load balancing and horizontal scaling")
        
        # Error rate analysis
        if metrics.error_rate > 0.05:  # 5% error rate
            issues.append(f"High error rate: {metrics.error_rate:.1%}")
            recommendations.append("Investigate and fix errors, implement circuit breakers")
        
        return {
            "issues": issues,
            "recommendations": recommendations,
            "overall_health": "good" if not issues else "warning" if len(issues) < 3 else "critical"
        }
    
    async def optimize_performance(self, metrics: PerformanceMetrics, analysis: Dict[str, Any]):
        """Apply performance optimizations based on analysis"""
        actions_taken = []
        
        # Adjust optimization level based on issues
        if analysis["overall_health"] == "critical":
            self.optimization_level = OptimizationLevel.AGGRESSIVE
        elif analysis["overall_health"] == "warning":
            self.optimization_level = OptimizationLevel.HIGH
        else:
            self.optimization_level = OptimizationLevel.MEDIUM
        
        # CPU optimizations
        if metrics.cpu_percent > 85:
            # Increase async worker pool size if not at max
            if scaling_config.async_config.worker_pool_size < 100:
                scaling_config.async_config.worker_pool_size = min(
                    scaling_config.async_config.worker_pool_size + 10, 100
                )
                actions_taken.append("Increased async worker pool size")
        
        # Memory optimizations
        if metrics.memory_percent > 80:
            # Clear local caches if using aggressive optimization
            if self.optimization_level == OptimizationLevel.AGGRESSIVE:
                self.cache_manager.local_cache.clear()
                actions_taken.append("Cleared local cache to free memory")
        
        # Response time optimizations
        if metrics.response_time_avg > 200:
            # Adjust cache TTL based on optimization level
            if self.optimization_level in [OptimizationLevel.HIGH, OptimizationLevel.AGGRESSIVE]:
                scaling_config.cache.ttl_default = min(
                    scaling_config.cache.ttl_default * 1.5, 7200
                )
                actions_taken.append("Increased cache TTL for better performance")
        
        # Connection pool optimizations
        if metrics.active_connections > scaling_config.database_pool.max_connections * 0.8:
            if scaling_config.database_pool.max_connections < 100:
                scaling_config.database_pool.max_connections = min(
                    scaling_config.database_pool.max_connections + 10, 100
                )
                actions_taken.append("Increased database connection pool size")
        
        self.optimization_actions.extend(actions_taken)
        return actions_taken
    
    async def get_optimization_recommendations(self) -> List[Dict[str, Any]]:
        """Get optimization recommendations based on historical data"""
        if len(self.metrics_history) < 10:
            return []
        
        recommendations = []
        
        # Analyze trends over last 10 metrics
        recent_metrics = self.metrics_history[-10:]
        
        # CPU trend analysis
        cpu_trend = [m.cpu_percent for m in recent_metrics]
        cpu_avg = sum(cpu_trend) / len(cpu_trend)
        cpu_increasing = all(cpu_trend[i] <= cpu_trend[i+1] for i in range(len(cpu_trend)-1))
        
        if cpu_avg > 70 and cpu_increasing:
            recommendations.append({
                "type": "scaling",
                "priority": "high",
                "description": "CPU usage is consistently high and increasing. Consider horizontal scaling.",
                "action": "scale_out"
            })
        
        # Memory trend analysis
        memory_trend = [m.memory_percent for m in recent_metrics]
        memory_avg = sum(memory_trend) / len(memory_trend)
        
        if memory_avg > 75:
            recommendations.append({
                "type": "memory",
                "priority": "medium",
                "description": "Memory usage is consistently high. Consider optimizing memory usage or increasing capacity.",
                "action": "optimize_memory"
            })
        
        # Response time analysis
        response_times = [m.response_time_avg for m in recent_metrics]
        response_avg = sum(response_times) / len(response_times)
        
        if response_avg > 300:
            recommendations.append({
                "type": "performance",
                "priority": "high",
                "description": "Response times are consistently slow. Implement caching and query optimization.",
                "action": "optimize_queries"
            })
        
        return recommendations
    
    async def apply_automatic_optimizations(self):
        """Apply automatic optimizations based on current state"""
        metrics = await self.collect_metrics()
        if not metrics:
            return
        
        analysis = await self.analyze_performance(metrics)
        actions = await self.optimize_performance(metrics, analysis)
        
        if actions:
            logger.info(f"Applied automatic optimizations: {actions}")
        
        return {
            "metrics": metrics,
            "analysis": analysis,
            "actions": actions
        }
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        if not self.metrics_history:
            return {"error": "No metrics available"}
        
        latest_metrics = self.metrics_history[-1]
        
        # Calculate averages over last hour (assuming 1 metric per minute)
        recent_count = min(60, len(self.metrics_history))
        recent_metrics = self.metrics_history[-recent_count:]
        
        avg_cpu = sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m.memory_percent for m in recent_metrics) / len(recent_metrics)
        avg_response_time = sum(m.response_time_avg for m in recent_metrics) / len(recent_metrics)
        avg_throughput = sum(m.requests_per_second for m in recent_metrics) / len(recent_metrics)
        
        return {
            "timestamp": latest_metrics.timestamp.isoformat(),
            "current_metrics": {
                "cpu_percent": latest_metrics.cpu_percent,
                "memory_percent": latest_metrics.memory_percent,
                "response_time_avg": latest_metrics.response_time_avg,
                "requests_per_second": latest_metrics.requests_per_second,
                "error_rate": latest_metrics.error_rate
            },
            "averages_last_hour": {
                "cpu_percent": avg_cpu,
                "memory_percent": avg_memory,
                "response_time_avg": avg_response_time,
                "requests_per_second": avg_throughput
            },
            "optimization_level": self.optimization_level.value,
            "cache_stats": self.cache_manager.get_stats(),
            "recent_actions": self.optimization_actions[-10:],  # Last 10 actions
            "performance_targets": self.performance_targets
        }

# Global performance optimizer instance
performance_optimizer = PerformanceOptimizer()