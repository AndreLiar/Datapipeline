"""
Alert Manager Service
Handles alerting rules, notifications, and escalation policies
"""

import asyncio
import logging
import smtplib
import json
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import aiohttp
import os

logger = logging.getLogger(__name__)

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error" 
    CRITICAL = "critical"

class AlertState(Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"
    ACKNOWLEDGED = "acknowledged"

@dataclass
class AlertRule:
    id: str
    name: str
    description: str
    query: str  # Metrics query or condition
    severity: AlertSeverity
    threshold: float
    duration: int  # seconds
    enabled: bool = True
    tags: Dict[str, str] = field(default_factory=dict)
    
@dataclass
class Alert:
    id: str
    rule_id: str
    name: str
    description: str
    severity: AlertSeverity
    state: AlertState
    value: float
    threshold: float
    started_at: datetime
    resolved_at: Optional[datetime] = None
    acknowledged_at: Optional[datetime] = None
    acknowledged_by: Optional[str] = None
    tags: Dict[str, str] = field(default_factory=dict)
    annotations: Dict[str, str] = field(default_factory=dict)

@dataclass
class NotificationChannel:
    id: str
    name: str
    type: str  # email, slack, webhook, pagerduty
    config: Dict[str, Any]
    enabled: bool = True

@dataclass
class EscalationPolicy:
    id: str
    name: str
    steps: List[Dict[str, Any]]  # List of escalation steps
    repeat_interval: int = 3600  # seconds

class NotificationService:
    def __init__(self):
        self.channels: Dict[str, NotificationChannel] = {}
        
    def add_channel(self, channel: NotificationChannel):
        """Add notification channel"""
        self.channels[channel.id] = channel
        logger.info(f"Added notification channel: {channel.name} ({channel.type})")
    
    async def send_notification(self, channel_id: str, alert: Alert, template: str = "default") -> bool:
        """Send notification through specified channel"""
        if channel_id not in self.channels:
            logger.error(f"Notification channel {channel_id} not found")
            return False
        
        channel = self.channels[channel_id]
        if not channel.enabled:
            logger.info(f"Notification channel {channel_id} is disabled")
            return False
        
        try:
            if channel.type == "email":
                return await self._send_email(channel, alert, template)
            elif channel.type == "slack":
                return await self._send_slack(channel, alert, template)
            elif channel.type == "webhook":
                return await self._send_webhook(channel, alert, template)
            elif channel.type == "pagerduty":
                return await self._send_pagerduty(channel, alert, template)
            else:
                logger.error(f"Unsupported notification type: {channel.type}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to send notification via {channel.type}: {e}")
            return False
    
    async def _send_email(self, channel: NotificationChannel, alert: Alert, template: str) -> bool:
        """Send email notification"""
        config = channel.config
        
        subject = f"[{alert.severity.value.upper()}] {alert.name}"
        body = self._format_alert_message(alert, template)
        
        try:
            msg = MimeMultipart()
            msg['From'] = config['from_email']
            msg['To'] = config['to_email']
            msg['Subject'] = subject
            
            msg.attach(MimeText(body, 'html'))
            
            # Send email
            server = smtplib.SMTP(config['smtp_host'], config.get('smtp_port', 587))
            if config.get('use_tls', True):
                server.starttls()
            if config.get('username') and config.get('password'):
                server.login(config['username'], config['password'])
            
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email notification sent for alert {alert.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
            return False
    
    async def _send_slack(self, channel: NotificationChannel, alert: Alert, template: str) -> bool:
        """Send Slack notification"""
        config = channel.config
        webhook_url = config['webhook_url']
        
        # Format message for Slack
        color = {
            AlertSeverity.INFO: "#36a64f",
            AlertSeverity.WARNING: "#ff9800",
            AlertSeverity.ERROR: "#f44336",
            AlertSeverity.CRITICAL: "#9c27b0"
        }.get(alert.severity, "#36a64f")
        
        payload = {
            "attachments": [{
                "color": color,
                "title": f"{alert.severity.value.upper()}: {alert.name}",
                "text": alert.description,
                "fields": [
                    {"title": "Value", "value": str(alert.value), "short": True},
                    {"title": "Threshold", "value": str(alert.threshold), "short": True},
                    {"title": "Started", "value": alert.started_at.strftime("%Y-%m-%d %H:%M:%S"), "short": True},
                    {"title": "State", "value": alert.state.value, "short": True}
                ],
                "timestamp": int(alert.started_at.timestamp())
            }]
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(webhook_url, json=payload) as response:
                    if response.status == 200:
                        logger.info(f"Slack notification sent for alert {alert.id}")
                        return True
                    else:
                        logger.error(f"Slack notification failed with status {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Failed to send Slack notification: {e}")
            return False
    
    async def _send_webhook(self, channel: NotificationChannel, alert: Alert, template: str) -> bool:
        """Send webhook notification"""
        config = channel.config
        webhook_url = config['url']
        
        payload = {
            "alert_id": alert.id,
            "rule_id": alert.rule_id,
            "name": alert.name,
            "description": alert.description,
            "severity": alert.severity.value,
            "state": alert.state.value,
            "value": alert.value,
            "threshold": alert.threshold,
            "started_at": alert.started_at.isoformat(),
            "tags": alert.tags,
            "annotations": alert.annotations
        }
        
        try:
            headers = config.get('headers', {})
            async with aiohttp.ClientSession() as session:
                async with session.post(webhook_url, json=payload, headers=headers) as response:
                    if response.status in [200, 201, 202]:
                        logger.info(f"Webhook notification sent for alert {alert.id}")
                        return True
                    else:
                        logger.error(f"Webhook notification failed with status {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Failed to send webhook notification: {e}")
            return False
    
    async def _send_pagerduty(self, channel: NotificationChannel, alert: Alert, template: str) -> bool:
        """Send PagerDuty notification"""
        config = channel.config
        
        payload = {
            "routing_key": config['integration_key'],
            "event_action": "trigger",
            "dedup_key": alert.id,
            "payload": {
                "summary": f"{alert.severity.value.upper()}: {alert.name}",
                "source": "data-pipeline-agents",
                "severity": alert.severity.value,
                "component": "monitoring",
                "group": "production",
                "custom_details": {
                    "description": alert.description,
                    "value": alert.value,
                    "threshold": alert.threshold,
                    "tags": alert.tags
                }
            }
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "https://events.pagerduty.com/v2/enqueue",
                    json=payload
                ) as response:
                    if response.status == 202:
                        logger.info(f"PagerDuty notification sent for alert {alert.id}")
                        return True
                    else:
                        logger.error(f"PagerDuty notification failed with status {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Failed to send PagerDuty notification: {e}")
            return False
    
    def _format_alert_message(self, alert: Alert, template: str) -> str:
        """Format alert message based on template"""
        if template == "email":
            return f"""
            <html>
            <body>
                <h2 style="color: {'red' if alert.severity in [AlertSeverity.ERROR, AlertSeverity.CRITICAL] else 'orange' if alert.severity == AlertSeverity.WARNING else 'blue'}">
                    {alert.severity.value.upper()}: {alert.name}
                </h2>
                <p><strong>Description:</strong> {alert.description}</p>
                <p><strong>Current Value:</strong> {alert.value}</p>
                <p><strong>Threshold:</strong> {alert.threshold}</p>
                <p><strong>Started At:</strong> {alert.started_at.strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>State:</strong> {alert.state.value}</p>
                
                {f'<p><strong>Tags:</strong> {", ".join([f"{k}={v}" for k, v in alert.tags.items()])}</p>' if alert.tags else ''}
                {f'<p><strong>Annotations:</strong> {", ".join([f"{k}={v}" for k, v in alert.annotations.items()])}</p>' if alert.annotations else ''}
            </body>
            </html>
            """
        else:
            return f"{alert.severity.value.upper()}: {alert.name}\n{alert.description}\nValue: {alert.value}, Threshold: {alert.threshold}"

class AlertManager:
    def __init__(self):
        self.rules: Dict[str, AlertRule] = {}
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: List[Alert] = []
        self.notification_service = NotificationService()
        self.escalation_policies: Dict[str, EscalationPolicy] = {}
        self.running = False
        
        # Initialize default notification channels
        self._setup_default_channels()
        self._setup_default_rules()
    
    def _setup_default_channels(self):
        """Setup default notification channels"""
        # Email channel
        if os.getenv('SMTP_HOST'):
            email_channel = NotificationChannel(
                id="default_email",
                name="Default Email",
                type="email",
                config={
                    'smtp_host': os.getenv('SMTP_HOST'),
                    'smtp_port': int(os.getenv('SMTP_PORT', '587')),
                    'from_email': os.getenv('FROM_EMAIL'),
                    'to_email': os.getenv('TO_EMAIL'),
                    'username': os.getenv('SMTP_USERNAME'),
                    'password': os.getenv('SMTP_PASSWORD'),
                    'use_tls': True
                }
            )
            self.notification_service.add_channel(email_channel)
        
        # Slack channel
        if os.getenv('SLACK_WEBHOOK_URL'):
            slack_channel = NotificationChannel(
                id="default_slack",
                name="Default Slack",
                type="slack",
                config={'webhook_url': os.getenv('SLACK_WEBHOOK_URL')}
            )
            self.notification_service.add_channel(slack_channel)
    
    def _setup_default_rules(self):
        """Setup default alert rules"""
        default_rules = [
            AlertRule(
                id="high_cpu_usage",
                name="High CPU Usage",
                description="CPU usage is above 85%",
                query="cpu_percent",
                severity=AlertSeverity.WARNING,
                threshold=85.0,
                duration=300  # 5 minutes
            ),
            AlertRule(
                id="high_memory_usage",
                name="High Memory Usage", 
                description="Memory usage is above 90%",
                query="memory_percent",
                severity=AlertSeverity.ERROR,
                threshold=90.0,
                duration=300
            ),
            AlertRule(
                id="workflow_failure_rate",
                name="High Workflow Failure Rate",
                description="Workflow failure rate is above 10%",
                query="workflow_failure_rate",
                severity=AlertSeverity.ERROR,
                threshold=0.10,
                duration=600  # 10 minutes
            ),
            AlertRule(
                id="api_response_time",
                name="High API Response Time",
                description="Average API response time is above 1000ms",
                query="api_response_time_avg",
                severity=AlertSeverity.WARNING,
                threshold=1000.0,
                duration=300
            ),
            AlertRule(
                id="agent_offline",
                name="Agent Offline",
                description="Agent has been offline for more than 5 minutes",
                query="agent_offline_duration",
                severity=AlertSeverity.CRITICAL,
                threshold=300.0,
                duration=60
            )
        ]
        
        for rule in default_rules:
            self.add_rule(rule)
    
    async def start(self):
        """Start the alert manager"""
        self.running = True
        # Start background task for alert evaluation
        asyncio.create_task(self._alert_evaluation_loop())
        logger.info("Alert manager started")
    
    async def stop(self):
        """Stop the alert manager"""
        self.running = False
        logger.info("Alert manager stopped")
    
    def add_rule(self, rule: AlertRule):
        """Add alert rule"""
        self.rules[rule.id] = rule
        logger.info(f"Added alert rule: {rule.name}")
    
    def remove_rule(self, rule_id: str):
        """Remove alert rule"""
        if rule_id in self.rules:
            del self.rules[rule_id]
            logger.info(f"Removed alert rule: {rule_id}")
    
    def add_escalation_policy(self, policy: EscalationPolicy):
        """Add escalation policy"""
        self.escalation_policies[policy.id] = policy
        logger.info(f"Added escalation policy: {policy.name}")
    
    async def evaluate_rules(self, metrics: Dict[str, float]):
        """Evaluate all alert rules against current metrics"""
        for rule in self.rules.values():
            if not rule.enabled:
                continue
                
            try:
                await self._evaluate_rule(rule, metrics)
            except Exception as e:
                logger.error(f"Error evaluating rule {rule.id}: {e}")
    
    async def _evaluate_rule(self, rule: AlertRule, metrics: Dict[str, float]):
        """Evaluate a single alert rule"""
        # Get metric value
        metric_value = metrics.get(rule.query, 0.0)
        
        # Check if threshold is exceeded
        threshold_exceeded = metric_value > rule.threshold
        
        # Check if alert already exists
        existing_alert = None
        for alert in self.active_alerts.values():
            if alert.rule_id == rule.id and alert.state == AlertState.ACTIVE:
                existing_alert = alert
                break
        
        if threshold_exceeded:
            if existing_alert:
                # Update existing alert
                existing_alert.value = metric_value
            else:
                # Create new alert
                alert = Alert(
                    id=f"{rule.id}_{int(datetime.now().timestamp())}",
                    rule_id=rule.id,
                    name=rule.name,
                    description=rule.description,
                    severity=rule.severity,
                    state=AlertState.ACTIVE,
                    value=metric_value,
                    threshold=rule.threshold,
                    started_at=datetime.now(),
                    tags=rule.tags.copy()
                )
                
                await self._fire_alert(alert)
        else:
            if existing_alert and existing_alert.state == AlertState.ACTIVE:
                # Resolve existing alert
                await self._resolve_alert(existing_alert)
    
    async def _fire_alert(self, alert: Alert):
        """Fire a new alert"""
        self.active_alerts[alert.id] = alert
        self.alert_history.append(alert)
        
        logger.warning(f"Alert fired: {alert.name} (value: {alert.value}, threshold: {alert.threshold})")
        
        # Send notifications
        await self._send_alert_notifications(alert)
    
    async def _resolve_alert(self, alert: Alert):
        """Resolve an active alert"""
        alert.state = AlertState.RESOLVED
        alert.resolved_at = datetime.now()
        
        if alert.id in self.active_alerts:
            del self.active_alerts[alert.id]
        
        logger.info(f"Alert resolved: {alert.name}")
        
        # Send resolution notifications
        await self._send_alert_notifications(alert)
    
    async def _send_alert_notifications(self, alert: Alert):
        """Send notifications for alert"""
        # Send to all configured channels
        for channel_id in self.notification_service.channels:
            try:
                await self.notification_service.send_notification(channel_id, alert)
            except Exception as e:
                logger.error(f"Failed to send notification to {channel_id}: {e}")
    
    async def acknowledge_alert(self, alert_id: str, acknowledged_by: str):
        """Acknowledge an alert"""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.state = AlertState.ACKNOWLEDGED
            alert.acknowledged_at = datetime.now()
            alert.acknowledged_by = acknowledged_by
            
            logger.info(f"Alert acknowledged: {alert.name} by {acknowledged_by}")
    
    async def suppress_alert(self, alert_id: str, duration: int = 3600):
        """Suppress an alert for specified duration"""
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            alert.state = AlertState.SUPPRESSED
            
            # Schedule automatic unsuppression
            asyncio.create_task(self._unsuppress_alert_after_delay(alert_id, duration))
            
            logger.info(f"Alert suppressed: {alert.name} for {duration} seconds")
    
    async def _unsuppress_alert_after_delay(self, alert_id: str, delay: int):
        """Unsuppress alert after delay"""
        await asyncio.sleep(delay)
        
        if alert_id in self.active_alerts:
            alert = self.active_alerts[alert_id]
            if alert.state == AlertState.SUPPRESSED:
                alert.state = AlertState.ACTIVE
                logger.info(f"Alert unsuppressed: {alert.name}")
    
    async def _alert_evaluation_loop(self):
        """Main alert evaluation loop"""
        while self.running:
            try:
                # This would normally get metrics from the metrics collector
                # For now, we'll use a placeholder
                metrics = await self._get_current_metrics()
                await self.evaluate_rules(metrics)
                
                # Wait before next evaluation
                await asyncio.sleep(30)  # Evaluate every 30 seconds
                
            except Exception as e:
                logger.error(f"Alert evaluation loop error: {e}")
                await asyncio.sleep(5)
    
    async def _get_current_metrics(self) -> Dict[str, float]:
        """Get current metrics from monitoring system"""
        # This would normally query the metrics collector
        # For now, return placeholder metrics
        return {
            "cpu_percent": 75.0,
            "memory_percent": 80.0,
            "workflow_failure_rate": 0.05,
            "api_response_time_avg": 250.0,
            "agent_offline_duration": 0.0
        }
    
    def get_alert_stats(self) -> Dict[str, Any]:
        """Get alert statistics"""
        total_alerts = len(self.alert_history)
        active_count = len(self.active_alerts)
        
        # Count by severity
        severity_counts = {}
        for alert in self.active_alerts.values():
            severity = alert.severity.value
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Count by state
        state_counts = {}
        for alert in self.active_alerts.values():
            state = alert.state.value
            state_counts[state] = state_counts.get(state, 0) + 1
        
        return {
            "total_alerts": total_alerts,
            "active_alerts": active_count,
            "severity_breakdown": severity_counts,
            "state_breakdown": state_counts,
            "total_rules": len(self.rules),
            "enabled_rules": len([r for r in self.rules.values() if r.enabled])
        }
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get list of active alerts"""
        return [
            {
                "id": alert.id,
                "rule_id": alert.rule_id,
                "name": alert.name,
                "description": alert.description,
                "severity": alert.severity.value,
                "state": alert.state.value,
                "value": alert.value,
                "threshold": alert.threshold,
                "started_at": alert.started_at.isoformat(),
                "acknowledged_at": alert.acknowledged_at.isoformat() if alert.acknowledged_at else None,
                "acknowledged_by": alert.acknowledged_by,
                "tags": alert.tags
            }
            for alert in self.active_alerts.values()
        ]

# Global alert manager instance
alert_manager = AlertManager()