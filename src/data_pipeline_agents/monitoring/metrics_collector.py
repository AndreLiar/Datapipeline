"""
Metrics Collection and Monitoring System.

Provides comprehensive monitoring capabilities including metrics collection,
performance tracking, alerting, and health checks for the data pipeline system.
"""

import asyncio
import logging
import time
import psutil
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from collections import deque, defaultdict
import threading
from pathlib import Path

class MetricType(Enum):
    """Types of metrics collected."""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    TIMER = "timer"

class AlertLevel(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

@dataclass
class Metric:
    """Individual metric data point."""
    name: str
    value: float
    metric_type: MetricType
    timestamp: datetime = field(default_factory=datetime.now)
    labels: Dict[str, str] = field(default_factory=dict)
    description: str = ""

@dataclass
class Alert:
    """System alert."""
    alert_id: str
    name: str
    description: str
    level: AlertLevel
    timestamp: datetime = field(default_factory=datetime.now)
    metric_name: str = ""
    threshold: float = 0.0
    current_value: float = 0.0
    acknowledged: bool = False
    resolved: bool = False

class MetricsCollector:
    """
    Comprehensive metrics collection and monitoring system.
    
    Collects system metrics, application metrics, and custom metrics,
    provides alerting capabilities and health monitoring.
    """
    
    def __init__(
        self,
        collection_interval: int = 10,
        retention_hours: int = 24,
        max_metrics_per_type: int = 1000,
        storage_path: str = "monitoring_data"
    ):
        """
        Initialize metrics collector.
        
        Args:
            collection_interval: Metrics collection interval in seconds
            retention_hours: How long to retain metrics data
            max_metrics_per_type: Maximum metrics to keep per type
            storage_path: Path for storing metrics data
        """
        self.logger = logging.getLogger(__name__)
        self.collection_interval = collection_interval
        self.retention_hours = retention_hours
        self.max_metrics_per_type = max_metrics_per_type
        
        # Storage
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # Metrics storage
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_metrics_per_type))
        self.alerts: Dict[str, Alert] = {}
        self.alert_rules: Dict[str, Dict[str, Any]] = {}
        
        # Collection state
        self.collection_active = False
        self.collection_thread = None
        
        # System monitoring
        self.system_metrics_enabled = True
        self.application_metrics_enabled = True
        
        # Performance tracking
        self.performance_stats = {
            'total_metrics_collected': 0,
            'alerts_triggered': 0,
            'collection_errors': 0,
            'last_collection_time': None,
            'collection_duration_avg': 0.0
        }
        
        # Alert handlers
        self.alert_handlers: List[Callable] = []
        
        # Initialize default alert rules
        self._initialize_default_alert_rules()
        
        self.logger.info("Metrics Collector initialized")
    
    def _initialize_default_alert_rules(self):
        """Initialize default alerting rules."""
        
        self.alert_rules = {
            'high_cpu_usage': {
                'metric': 'system_cpu_percent',
                'condition': 'greater_than',
                'threshold': 80.0,
                'level': AlertLevel.WARNING,
                'description': 'High CPU usage detected'
            },
            'high_memory_usage': {
                'metric': 'system_memory_percent',
                'condition': 'greater_than',
                'threshold': 85.0,
                'level': AlertLevel.WARNING,
                'description': 'High memory usage detected'
            },
            'low_disk_space': {
                'metric': 'system_disk_percent',
                'condition': 'greater_than',
                'threshold': 90.0,
                'level': AlertLevel.ERROR,
                'description': 'Low disk space detected'
            },
            'workflow_failure_rate': {
                'metric': 'workflow_failure_rate',
                'condition': 'greater_than',
                'threshold': 10.0,
                'level': AlertLevel.WARNING,
                'description': 'High workflow failure rate'
            },
            'agent_disconnect': {
                'metric': 'active_agents',
                'condition': 'less_than',
                'threshold': 1.0,
                'level': AlertLevel.ERROR,
                'description': 'No active agents detected'
            }
        }
    
    # ==============================================
    # METRICS COLLECTION
    # ==============================================
    
    def start_collection(self):
        """Start automatic metrics collection."""
        
        if self.collection_active:
            self.logger.warning("Metrics collection already active")
            return
        
        self.collection_active = True
        self.collection_thread = threading.Thread(target=self._collection_loop, daemon=True)
        self.collection_thread.start()
        
        self.logger.info("Started metrics collection")
    
    def stop_collection(self):
        """Stop automatic metrics collection."""
        
        self.collection_active = False
        
        if self.collection_thread:
            self.collection_thread.join(timeout=5.0)
        
        self.logger.info("Stopped metrics collection")
    
    def _collection_loop(self):
        """Main metrics collection loop."""
        
        while self.collection_active:
            try:
                start_time = time.time()
                
                # Collect system metrics
                if self.system_metrics_enabled:
                    self._collect_system_metrics()
                
                # Collect application metrics
                if self.application_metrics_enabled:
                    self._collect_application_metrics()
                
                # Check alert rules
                self._check_alert_rules()
                
                # Clean up old metrics
                self._cleanup_old_metrics()
                
                # Update performance stats
                collection_duration = time.time() - start_time
                self.performance_stats['last_collection_time'] = datetime.now()
                self.performance_stats['collection_duration_avg'] = (
                    self.performance_stats['collection_duration_avg'] * 0.9 + 
                    collection_duration * 0.1
                )
                
                # Wait for next collection
                time.sleep(self.collection_interval)
                
            except Exception as e:
                self.logger.error(f"Error in metrics collection: {e}")
                self.performance_stats['collection_errors'] += 1
                time.sleep(self.collection_interval)
    
    def _collect_system_metrics(self):
        """Collect system-level metrics."""
        
        try:
            now = datetime.now()
            
            # CPU metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            self.record_metric("system_cpu_percent", cpu_percent, MetricType.GAUGE, 
                             description="System CPU usage percentage")
            
            # Memory metrics
            memory = psutil.virtual_memory()
            self.record_metric("system_memory_percent", memory.percent, MetricType.GAUGE,
                             description="System memory usage percentage")
            self.record_metric("system_memory_available", memory.available / (1024**3), MetricType.GAUGE,
                             description="Available memory in GB")
            
            # Disk metrics
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            self.record_metric("system_disk_percent", disk_percent, MetricType.GAUGE,
                             description="System disk usage percentage")
            self.record_metric("system_disk_free", disk.free / (1024**3), MetricType.GAUGE,
                             description="Free disk space in GB")
            
            # Network metrics
            network = psutil.net_io_counters()
            self.record_metric("system_network_bytes_sent", network.bytes_sent, MetricType.COUNTER,
                             description="Total network bytes sent")
            self.record_metric("system_network_bytes_recv", network.bytes_recv, MetricType.COUNTER,
                             description="Total network bytes received")
            
            # Process metrics
            process_count = len(psutil.pids())
            self.record_metric("system_process_count", process_count, MetricType.GAUGE,
                             description="Number of running processes")
            
        except Exception as e:
            self.logger.error(f"Error collecting system metrics: {e}")
    
    def _collect_application_metrics(self):
        """Collect application-specific metrics."""
        
        try:
            # These would be collected from the actual orchestrator and communication bus
            # For now, we'll use placeholder values
            
            # Workflow metrics
            self.record_metric("total_workflows", 25, MetricType.GAUGE,
                             description="Total number of workflows")
            self.record_metric("running_workflows", 3, MetricType.GAUGE,
                             description="Number of running workflows")
            self.record_metric("completed_workflows", 20, MetricType.GAUGE,
                             description="Number of completed workflows")
            self.record_metric("failed_workflows", 2, MetricType.GAUGE,
                             description="Number of failed workflows")
            
            # Calculate failure rate
            total = 25
            failed = 2
            failure_rate = (failed / total * 100) if total > 0 else 0
            self.record_metric("workflow_failure_rate", failure_rate, MetricType.GAUGE,
                             description="Workflow failure rate percentage")
            
            # Agent metrics
            self.record_metric("active_agents", 3, MetricType.GAUGE,
                             description="Number of active agents")
            self.record_metric("total_messages_sent", 150, MetricType.COUNTER,
                             description="Total messages sent via communication bus")
            
            # Performance metrics
            self.record_metric("avg_workflow_execution_time", 45.6, MetricType.GAUGE,
                             description="Average workflow execution time in seconds")
            self.record_metric("api_requests_per_minute", 120, MetricType.GAUGE,
                             description="API requests per minute")
            
        except Exception as e:
            self.logger.error(f"Error collecting application metrics: {e}")
    
    def record_metric(
        self, 
        name: str, 
        value: float, 
        metric_type: MetricType,
        labels: Dict[str, str] = None,
        description: str = ""
    ):
        """
        Record a custom metric.
        
        Args:
            name: Metric name
            value: Metric value
            metric_type: Type of metric
            labels: Optional labels for the metric
            description: Metric description
        """
        
        metric = Metric(
            name=name,
            value=value,
            metric_type=metric_type,
            labels=labels or {},
            description=description
        )
        
        self.metrics[name].append(metric)
        self.performance_stats['total_metrics_collected'] += 1
    
    def get_metric_history(
        self, 
        metric_name: str, 
        hours: int = 1
    ) -> List[Metric]:
        """
        Get historical data for a metric.
        
        Args:
            metric_name: Name of the metric
            hours: Number of hours of history to return
            
        Returns:
            List of metric data points
        """
        
        if metric_name not in self.metrics:
            return []
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        return [
            metric for metric in self.metrics[metric_name]
            if metric.timestamp >= cutoff_time
        ]
    
    def get_latest_metric(self, metric_name: str) -> Optional[Metric]:
        """Get the latest value for a metric."""
        
        if metric_name not in self.metrics or not self.metrics[metric_name]:
            return None
        
        return self.metrics[metric_name][-1]
    
    def get_metric_summary(self, metric_name: str, hours: int = 1) -> Dict[str, float]:
        """
        Get statistical summary for a metric.
        
        Args:
            metric_name: Name of the metric
            hours: Number of hours to analyze
            
        Returns:
            Statistical summary (min, max, avg, current)
        """
        
        history = self.get_metric_history(metric_name, hours)
        
        if not history:
            return {}
        
        values = [m.value for m in history]
        
        return {
            'min': min(values),
            'max': max(values),
            'avg': sum(values) / len(values),
            'current': values[-1],
            'count': len(values)
        }
    
    # ==============================================
    # ALERTING
    # ==============================================
    
    def add_alert_rule(
        self,
        name: str,
        metric: str,
        condition: str,
        threshold: float,
        level: AlertLevel,
        description: str = ""
    ):
        """
        Add a new alert rule.
        
        Args:
            name: Alert rule name
            metric: Metric to monitor
            condition: Condition ('greater_than', 'less_than', 'equals')
            threshold: Threshold value
            level: Alert level
            description: Alert description
        """
        
        self.alert_rules[name] = {
            'metric': metric,
            'condition': condition,
            'threshold': threshold,
            'level': level,
            'description': description
        }
        
        self.logger.info(f"Added alert rule: {name}")
    
    def _check_alert_rules(self):
        """Check all alert rules against current metrics."""
        
        for rule_name, rule in self.alert_rules.items():
            try:
                metric_name = rule['metric']
                latest_metric = self.get_latest_metric(metric_name)
                
                if not latest_metric:
                    continue
                
                condition = rule['condition']
                threshold = rule['threshold']
                current_value = latest_metric.value
                
                # Check condition
                triggered = False
                
                if condition == 'greater_than' and current_value > threshold:
                    triggered = True
                elif condition == 'less_than' and current_value < threshold:
                    triggered = True
                elif condition == 'equals' and current_value == threshold:
                    triggered = True
                
                if triggered:
                    self._trigger_alert(rule_name, rule, current_value)
                else:
                    # Check if alert should be resolved
                    self._check_alert_resolution(rule_name, current_value)
                    
            except Exception as e:
                self.logger.error(f"Error checking alert rule {rule_name}: {e}")
    
    def _trigger_alert(self, rule_name: str, rule: Dict[str, Any], current_value: float):
        """Trigger an alert."""
        
        # Check if alert already exists and is not resolved
        existing_alert = self.alerts.get(rule_name)
        if existing_alert and not existing_alert.resolved:
            return
        
        alert_id = f"{rule_name}_{int(time.time())}"
        
        alert = Alert(
            alert_id=alert_id,
            name=rule_name,
            description=rule['description'],
            level=rule['level'],
            metric_name=rule['metric'],
            threshold=rule['threshold'],
            current_value=current_value
        )
        
        self.alerts[rule_name] = alert
        self.performance_stats['alerts_triggered'] += 1
        
        self.logger.warning(f"Alert triggered: {rule_name} - {rule['description']}")
        
        # Call alert handlers
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                self.logger.error(f"Error calling alert handler: {e}")
    
    def _check_alert_resolution(self, rule_name: str, current_value: float):
        """Check if an alert should be resolved."""
        
        alert = self.alerts.get(rule_name)
        if not alert or alert.resolved:
            return
        
        rule = self.alert_rules[rule_name]
        condition = rule['condition']
        threshold = rule['threshold']
        
        # Check if condition is no longer met
        resolved = False
        
        if condition == 'greater_than' and current_value <= threshold:
            resolved = True
        elif condition == 'less_than' and current_value >= threshold:
            resolved = True
        elif condition == 'equals' and current_value != threshold:
            resolved = True
        
        if resolved:
            alert.resolved = True
            self.logger.info(f"Alert resolved: {rule_name}")
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active (unresolved) alerts."""
        
        return [
            alert for alert in self.alerts.values()
            if not alert.resolved
        ]
    
    def acknowledge_alert(self, rule_name: str) -> bool:
        """Acknowledge an alert."""
        
        alert = self.alerts.get(rule_name)
        if alert:
            alert.acknowledged = True
            self.logger.info(f"Alert acknowledged: {rule_name}")
            return True
        
        return False
    
    def add_alert_handler(self, handler: Callable[[Alert], None]):
        """Add an alert handler function."""
        self.alert_handlers.append(handler)
    
    # ==============================================
    # HEALTH MONITORING
    # ==============================================
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get overall system health status."""
        
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'checks': {}
        }
        
        # Check system resources
        cpu_metric = self.get_latest_metric('system_cpu_percent')
        if cpu_metric and cpu_metric.value > 90:
            health_status['status'] = 'unhealthy'
            health_status['checks']['cpu'] = {'status': 'critical', 'value': cpu_metric.value}
        else:
            health_status['checks']['cpu'] = {'status': 'healthy', 'value': cpu_metric.value if cpu_metric else 0}
        
        memory_metric = self.get_latest_metric('system_memory_percent')
        if memory_metric and memory_metric.value > 95:
            health_status['status'] = 'unhealthy'
            health_status['checks']['memory'] = {'status': 'critical', 'value': memory_metric.value}
        else:
            health_status['checks']['memory'] = {'status': 'healthy', 'value': memory_metric.value if memory_metric else 0}
        
        disk_metric = self.get_latest_metric('system_disk_percent')
        if disk_metric and disk_metric.value > 95:
            health_status['status'] = 'unhealthy'
            health_status['checks']['disk'] = {'status': 'critical', 'value': disk_metric.value}
        else:
            health_status['checks']['disk'] = {'status': 'healthy', 'value': disk_metric.value if disk_metric else 0}
        
        # Check active alerts
        active_alerts = self.get_active_alerts()
        critical_alerts = [a for a in active_alerts if a.level == AlertLevel.CRITICAL]
        
        if critical_alerts:
            health_status['status'] = 'unhealthy'
        
        health_status['checks']['alerts'] = {
            'status': 'healthy' if not critical_alerts else 'critical',
            'active_count': len(active_alerts),
            'critical_count': len(critical_alerts)
        }
        
        return health_status
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get metrics collector performance statistics."""
        
        return {
            **self.performance_stats,
            'metrics_types_count': len(self.metrics),
            'alert_rules_count': len(self.alert_rules),
            'active_alerts_count': len(self.get_active_alerts()),
            'collection_active': self.collection_active
        }
    
    # ==============================================
    # DATA MANAGEMENT
    # ==============================================
    
    def _cleanup_old_metrics(self):
        """Remove old metrics beyond retention period."""
        
        cutoff_time = datetime.now() - timedelta(hours=self.retention_hours)
        
        for metric_name, metrics_deque in self.metrics.items():
            # Convert to list, filter, and convert back
            filtered_metrics = [
                metric for metric in metrics_deque 
                if metric.timestamp >= cutoff_time
            ]
            
            # Clear and repopulate deque
            metrics_deque.clear()
            metrics_deque.extend(filtered_metrics)
    
    def export_metrics(self, hours: int = 24) -> Dict[str, Any]:
        """
        Export metrics data for external analysis.
        
        Args:
            hours: Number of hours of data to export
            
        Returns:
            Exported metrics data
        """
        
        export_data = {
            'timestamp': datetime.now().isoformat(),
            'retention_hours': hours,
            'metrics': {}
        }
        
        for metric_name in self.metrics:
            history = self.get_metric_history(metric_name, hours)
            export_data['metrics'][metric_name] = [
                {
                    'value': metric.value,
                    'timestamp': metric.timestamp.isoformat(),
                    'labels': metric.labels,
                    'type': metric.metric_type.value
                }
                for metric in history
            ]
        
        return export_data
    
    def save_metrics_to_file(self, filename: str = None):
        """Save current metrics to file."""
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"metrics_export_{timestamp}.json"
        
        filepath = self.storage_path / filename
        
        export_data = self.export_metrics()
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        self.logger.info(f"Metrics saved to {filepath}")
        
        return str(filepath)

# ==============================================
# ALERT HANDLERS
# ==============================================

def console_alert_handler(alert: Alert):
    """Simple console alert handler."""
    print(f"ALERT [{alert.level.value.upper()}]: {alert.name} - {alert.description}")
    print(f"  Metric: {alert.metric_name} = {alert.current_value} (threshold: {alert.threshold})")

def log_alert_handler(alert: Alert):
    """Log-based alert handler."""
    logger = logging.getLogger("alerts")
    logger.warning(f"Alert triggered: {alert.name} - {alert.description} "
                  f"(metric: {alert.metric_name} = {alert.current_value}, threshold: {alert.threshold})")

# ==============================================
# UTILITY FUNCTIONS
# ==============================================

def create_metrics_collector(
    collection_interval: int = 10,
    storage_path: str = "monitoring_data"
) -> MetricsCollector:
    """Create a metrics collector instance."""
    
    collector = MetricsCollector(
        collection_interval=collection_interval,
        storage_path=storage_path
    )
    
    # Add default alert handlers
    collector.add_alert_handler(console_alert_handler)
    collector.add_alert_handler(log_alert_handler)
    
    return collector