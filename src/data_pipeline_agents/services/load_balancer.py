"""
Load Balancer Service
Handles request distribution, health checking, and traffic management
"""

import asyncio
import time
import logging
import random
import hashlib
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import aiohttp
import json

from ..config.scaling_config import scaling_config, LoadBalancingStrategy

logger = logging.getLogger(__name__)

@dataclass
class Instance:
    id: str
    host: str
    port: int
    weight: float = 1.0
    healthy: bool = True
    last_health_check: Optional[datetime] = None
    response_time_avg: float = 0.0
    active_connections: int = 0
    total_requests: int = 0
    failed_requests: int = 0
    
    @property
    def endpoint(self) -> str:
        return f"http://{self.host}:{self.port}"
    
    @property
    def health_score(self) -> float:
        """Calculate health score based on various metrics"""
        if not self.healthy:
            return 0.0
        
        # Base score from response time (lower is better)
        response_score = max(0, 1 - (self.response_time_avg / 1000))  # Normalize to 1 second
        
        # Error rate score
        error_rate = self.failed_requests / max(self.total_requests, 1)
        error_score = max(0, 1 - error_rate * 5)  # 20% error rate = 0 score
        
        # Connection load score
        connection_score = max(0, 1 - (self.active_connections / 100))  # Normalize to 100 connections
        
        return (response_score + error_score + connection_score) / 3

@dataclass 
class LoadBalancerStats:
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    average_response_time: float = 0.0
    requests_per_second: float = 0.0
    active_instances: int = 0
    last_reset: datetime = field(default_factory=datetime.now)

class HealthChecker:
    def __init__(self, load_balancer: 'LoadBalancer'):
        self.load_balancer = load_balancer
        self.check_interval = scaling_config.load_balancer.health_check_interval
        self.timeout = scaling_config.load_balancer.health_check_timeout
        self.running = False
        
    async def start(self):
        """Start health checking background task"""
        self.running = True
        asyncio.create_task(self._health_check_loop())
        logger.info("Health checker started")
    
    async def stop(self):
        """Stop health checking"""
        self.running = False
        logger.info("Health checker stopped")
    
    async def _health_check_loop(self):
        """Main health checking loop"""
        while self.running:
            try:
                await self._check_all_instances()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"Health check loop error: {e}")
                await asyncio.sleep(5)  # Wait before retrying
    
    async def _check_all_instances(self):
        """Check health of all registered instances"""
        tasks = []
        for instance in self.load_balancer.instances.values():
            task = asyncio.create_task(self._check_instance_health(instance))
            tasks.append(task)
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _check_instance_health(self, instance: Instance):
        """Check health of a single instance"""
        try:
            start_time = time.time()
            
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout)) as session:
                async with session.get(f"{instance.endpoint}/health") as response:
                    response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                    
                    if response.status == 200:
                        instance.healthy = True
                        instance.response_time_avg = (instance.response_time_avg + response_time) / 2
                        logger.debug(f"Instance {instance.id} is healthy (response time: {response_time:.1f}ms)")
                    else:
                        instance.healthy = False
                        logger.warning(f"Instance {instance.id} returned status {response.status}")
                        
        except Exception as e:
            instance.healthy = False
            logger.warning(f"Health check failed for instance {instance.id}: {e}")
        
        instance.last_health_check = datetime.now()

class LoadBalancer:
    def __init__(self):
        self.instances: Dict[str, Instance] = {}
        self.strategy = scaling_config.load_balancer.strategy
        self.health_checker = HealthChecker(self)
        self.stats = LoadBalancerStats()
        self.round_robin_index = 0
        self.sticky_sessions: Dict[str, str] = {}  # session_id -> instance_id
        
    async def start(self):
        """Start the load balancer"""
        await self.health_checker.start()
        logger.info(f"Load balancer started with strategy: {self.strategy.value}")
    
    async def stop(self):
        """Stop the load balancer"""
        await self.health_checker.stop()
        logger.info("Load balancer stopped")
    
    def register_instance(self, instance: Instance):
        """Register a new instance"""
        self.instances[instance.id] = instance
        logger.info(f"Registered instance {instance.id} at {instance.endpoint}")
    
    def unregister_instance(self, instance_id: str):
        """Unregister an instance"""
        if instance_id in self.instances:
            del self.instances[instance_id]
            logger.info(f"Unregistered instance {instance_id}")
    
    def get_healthy_instances(self) -> List[Instance]:
        """Get list of healthy instances"""
        return [instance for instance in self.instances.values() if instance.healthy]
    
    async def select_instance(self, request_info: Optional[Dict[str, Any]] = None) -> Optional[Instance]:
        """Select an instance based on the configured strategy"""
        healthy_instances = self.get_healthy_instances()
        
        if not healthy_instances:
            logger.error("No healthy instances available")
            return None
        
        # Handle sticky sessions
        if scaling_config.load_balancer.sticky_sessions and request_info:
            session_id = request_info.get('session_id')
            if session_id and session_id in self.sticky_sessions:
                instance_id = self.sticky_sessions[session_id]
                if instance_id in self.instances and self.instances[instance_id].healthy:
                    return self.instances[instance_id]
        
        # Select instance based on strategy
        if self.strategy == LoadBalancingStrategy.ROUND_ROBIN:
            instance = self._select_round_robin(healthy_instances)
        elif self.strategy == LoadBalancingStrategy.LEAST_CONNECTIONS:
            instance = self._select_least_connections(healthy_instances)
        elif self.strategy == LoadBalancingStrategy.WEIGHTED_ROUND_ROBIN:
            instance = self._select_weighted_round_robin(healthy_instances)
        elif self.strategy == LoadBalancingStrategy.IP_HASH:
            instance = self._select_ip_hash(healthy_instances, request_info)
        else:
            instance = healthy_instances[0]  # Fallback
        
        # Update sticky session if enabled
        if scaling_config.load_balancer.sticky_sessions and request_info:
            session_id = request_info.get('session_id')
            if session_id and instance:
                self.sticky_sessions[session_id] = instance.id
        
        return instance
    
    def _select_round_robin(self, instances: List[Instance]) -> Instance:
        """Round robin selection"""
        instance = instances[self.round_robin_index % len(instances)]
        self.round_robin_index += 1
        return instance
    
    def _select_least_connections(self, instances: List[Instance]) -> Instance:
        """Select instance with least active connections"""
        return min(instances, key=lambda x: x.active_connections)
    
    def _select_weighted_round_robin(self, instances: List[Instance]) -> Instance:
        """Weighted round robin based on health scores"""
        weights = [instance.health_score * instance.weight for instance in instances]
        total_weight = sum(weights)
        
        if total_weight == 0:
            return instances[0]
        
        # Weighted random selection
        r = random.uniform(0, total_weight)
        cumulative = 0
        
        for i, weight in enumerate(weights):
            cumulative += weight
            if r <= cumulative:
                return instances[i]
        
        return instances[-1]  # Fallback
    
    def _select_ip_hash(self, instances: List[Instance], request_info: Optional[Dict[str, Any]]) -> Instance:
        """Select instance based on client IP hash"""
        if not request_info or 'client_ip' not in request_info:
            return instances[0]
        
        client_ip = request_info['client_ip']
        hash_value = int(hashlib.md5(client_ip.encode()).hexdigest(), 16)
        index = hash_value % len(instances)
        return instances[index]
    
    async def forward_request(self, instance: Instance, method: str, path: str, 
                            headers: Dict[str, str], body: Optional[bytes] = None) -> Dict[str, Any]:
        """Forward request to selected instance"""
        instance.active_connections += 1
        instance.total_requests += 1
        start_time = time.time()
        
        try:
            url = f"{instance.endpoint}{path}"
            
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    data=body,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    response_body = await response.read()
                    response_time = (time.time() - start_time) * 1000
                    
                    # Update stats
                    instance.response_time_avg = (instance.response_time_avg + response_time) / 2
                    self.stats.total_requests += 1
                    
                    if response.status < 400:
                        self.stats.successful_requests += 1
                    else:
                        self.stats.failed_requests += 1
                        instance.failed_requests += 1
                    
                    return {
                        'status': response.status,
                        'headers': dict(response.headers),
                        'body': response_body,
                        'response_time': response_time
                    }
                    
        except Exception as e:
            logger.error(f"Request forwarding failed for instance {instance.id}: {e}")
            instance.failed_requests += 1
            self.stats.failed_requests += 1
            raise
        finally:
            instance.active_connections -= 1
    
    async def handle_request(self, method: str, path: str, headers: Dict[str, str], 
                           body: Optional[bytes] = None, request_info: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Handle incoming request with load balancing"""
        max_retries = scaling_config.load_balancer.max_retries
        last_exception = None
        
        for attempt in range(max_retries + 1):
            try:
                instance = await self.select_instance(request_info)
                if not instance:
                    raise Exception("No healthy instances available")
                
                response = await self.forward_request(instance, method, path, headers, body)
                return response
                
            except Exception as e:
                last_exception = e
                logger.warning(f"Request attempt {attempt + 1} failed: {e}")
                
                if attempt < max_retries:
                    # Wait before retry
                    await asyncio.sleep(0.1 * (attempt + 1))
        
        # All retries failed
        raise Exception(f"Request failed after {max_retries + 1} attempts. Last error: {last_exception}")
    
    def update_instance_weights(self, weights: Dict[str, float]):
        """Update instance weights for load balancing"""
        for instance_id, weight in weights.items():
            if instance_id in self.instances:
                self.instances[instance_id].weight = weight
                logger.debug(f"Updated weight for instance {instance_id}: {weight}")
    
    def get_instance_stats(self) -> Dict[str, Any]:
        """Get statistics for all instances"""
        instance_stats = {}
        
        for instance_id, instance in self.instances.items():
            instance_stats[instance_id] = {
                'healthy': instance.healthy,
                'weight': instance.weight,
                'health_score': instance.health_score,
                'response_time_avg': instance.response_time_avg,
                'active_connections': instance.active_connections,
                'total_requests': instance.total_requests,
                'failed_requests': instance.failed_requests,
                'error_rate': instance.failed_requests / max(instance.total_requests, 1),
                'last_health_check': instance.last_health_check.isoformat() if instance.last_health_check else None
            }
        
        return instance_stats
    
    def get_load_balancer_stats(self) -> Dict[str, Any]:
        """Get overall load balancer statistics"""
        # Calculate requests per second
        time_diff = (datetime.now() - self.stats.last_reset).total_seconds()
        rps = self.stats.total_requests / max(time_diff, 1)
        
        # Calculate average response time
        healthy_instances = self.get_healthy_instances()
        avg_response_time = (
            sum(instance.response_time_avg for instance in healthy_instances) / len(healthy_instances)
            if healthy_instances else 0
        )
        
        return {
            'strategy': self.strategy.value,
            'total_requests': self.stats.total_requests,
            'successful_requests': self.stats.successful_requests,
            'failed_requests': self.stats.failed_requests,
            'success_rate': self.stats.successful_requests / max(self.stats.total_requests, 1),
            'requests_per_second': rps,
            'average_response_time': avg_response_time,
            'active_instances': len(self.get_healthy_instances()),
            'total_instances': len(self.instances),
            'sticky_sessions': len(self.sticky_sessions),
            'uptime_seconds': time_diff
        }
    
    def reset_stats(self):
        """Reset load balancer statistics"""
        self.stats = LoadBalancerStats()
        logger.info("Load balancer statistics reset")

# Global load balancer instance
load_balancer = LoadBalancer()