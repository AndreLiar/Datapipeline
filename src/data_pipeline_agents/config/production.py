"""
Production configuration for Data Pipeline Agents
Unified configuration management with environment-based settings
"""

import os
from typing import Optional, List
from pathlib import Path

try:
    from pydantic_settings import BaseSettings
    from pydantic import field_validator
except ImportError:
    # Fallback for older pydantic versions
    from pydantic import BaseSettings
    field_validator = None

class ProductionSettings(BaseSettings):
    """Production configuration settings"""
    
    # Application
    app_name: str = "Data Pipeline Agents"
    app_version: str = "4.0.0"
    debug: bool = False
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Database
    database_url: str = "sqlite:///./data/production.db"
    database_pool_size: int = 10
    database_max_overflow: int = 20
    
    # Cache (Redis)
    cache_enabled: bool = True
    cache_host: str = "localhost"
    cache_port: int = 6379
    cache_password: Optional[str] = None
    cache_db: int = 0
    cache_ttl: int = 3600
    
    # Monitoring
    metrics_enabled: bool = True
    metrics_port: int = 9090
    log_level: str = "INFO"
    
    # Scaling
    auto_scaling_enabled: bool = True
    auto_scaling_min_instances: int = 2
    auto_scaling_max_instances: int = 10
    auto_scaling_cpu_target: float = 70.0
    auto_scaling_memory_target: float = 80.0
    
    # Load Balancing
    load_balancer_strategy: str = "least_connections"
    health_check_interval: int = 30
    
    # Email (for alerts)
    smtp_host: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_use_tls: bool = True
    admin_email: Optional[str] = None
    
    # Slack (for alerts)
    slack_webhook_url: Optional[str] = None
    
    # CORS
    cors_origins: List[str] = ["*"]
    
    # @validator('secret_key')
    # def validate_secret_key(cls, v):
    #     if v == "your-secret-key-change-in-production":
    #         raise ValueError("Secret key must be changed for production")
    #     return v
    
    # @validator('database_url') 
    # def validate_database_url(cls, v):
    #     if v.startswith('sqlite:') and 'production' in v:
    #         # Ensure SQLite database directory exists
    #         db_path = Path(v.replace('sqlite:///', '').replace('sqlite:', ''))
    #         db_path.parent.mkdir(parents=True, exist_ok=True)
    #     return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

class DevelopmentSettings(ProductionSettings):
    """Development configuration settings"""
    
    debug: bool = True
    log_level: str = "DEBUG"
    database_url: str = "sqlite:///./data/development.db"
    auto_scaling_enabled: bool = False
    secret_key: str = "dev-secret-key-not-for-production"
    
    class Config:
        env_file = ".env.dev"

class TestSettings(ProductionSettings):
    """Test configuration settings"""
    
    debug: bool = True
    database_url: str = "sqlite:///./data/test.db"
    cache_enabled: bool = False
    auto_scaling_enabled: bool = False
    secret_key: str = "test-secret-key"
    
    class Config:
        env_file = ".env.test"

def get_settings() -> ProductionSettings:
    """Get configuration settings based on environment"""
    
    environment = os.getenv("ENVIRONMENT", "development").lower()
    
    if environment == "production":
        return ProductionSettings()
    elif environment == "test":
        return TestSettings()
    else:
        return DevelopmentSettings()

# Global settings instance
settings = get_settings()