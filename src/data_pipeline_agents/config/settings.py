"""
Configuration management using Pydantic for validation and type safety.
"""

import os
from typing import Optional
from pydantic import BaseSettings, Field, validator


class DatabaseSettings(BaseSettings):
    """PostgreSQL database configuration settings."""
    
    name: str = Field(default="northwind", env="DATABASE_NAME")
    user: str = Field(default="postgres", env="DATABASE_USER")  
    password: str = Field(default="password", env="DATABASE_PASSWORD")
    host: str = Field(default="localhost", env="DATABASE_HOST")
    port: int = Field(default=5432, env="DATABASE_PORT")
    
    # Legacy environment variables for backward compatibility
    legacy_name: str = Field(default="northwind", env="DB_NAME")
    legacy_user: str = Field(default="postgres", env="DB_USER")  
    legacy_password: str = Field(default="", env="DB_PASSWORD")
    legacy_host: str = Field(default="localhost", env="DB_HOST")
    legacy_port: int = Field(default=5432, env="DB_PORT")
    
    @property
    def url(self) -> str:
        """Generate database URL."""
        if self.password:
            return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"
        return f"postgresql://{self.user}@{self.host}:{self.port}/{self.name}"


class ClickHouseSettings(BaseSettings):
    """ClickHouse data warehouse configuration settings."""
    
    host: str = Field(default="localhost", env="CLICKHOUSE_HOST")
    port: int = Field(default=9000, env="CLICKHOUSE_PORT")
    http_port: int = Field(default=8123, env="CLICKHOUSE_HTTP_PORT")
    database: str = Field(default="analytics", env="CLICKHOUSE_DATABASE")
    user: str = Field(default="default", env="CLICKHOUSE_USER")
    password: str = Field(default="", env="CLICKHOUSE_PASSWORD")
    
    @property
    def url(self) -> str:
        """Generate ClickHouse connection URL."""
        return f"clickhouse://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
    
    @property
    def http_url(self) -> str:
        """Generate ClickHouse HTTP URL."""
        return f"http://{self.host}:{self.http_port}"


class OpenAISettings(BaseSettings):
    """OpenAI API configuration."""
    
    api_key: str = Field(..., env="OPENAI_API_KEY")
    model: str = Field(default="gpt-4", env="OPENAI_MODEL")
    temperature: float = Field(default=0.0, env="OPENAI_TEMPERATURE")
    
    @validator("api_key")
    def validate_api_key(cls, v):
        if not v or not v.startswith("sk-"):
            raise ValueError("OPENAI_API_KEY must be provided and start with 'sk-'")
        return v


class StreamlitSettings(BaseSettings):
    """Streamlit web interface configuration."""
    
    port: int = Field(default=8502, env="STREAMLIT_PORT")
    host: str = Field(default="localhost", env="STREAMLIT_HOST")
    debug: bool = Field(default=False, env="STREAMLIT_DEBUG")


class LangSmithSettings(BaseSettings):
    """Optional LangSmith monitoring configuration."""
    
    api_key: Optional[str] = Field(default=None, env="LANGSMITH_API_KEY")
    project: str = Field(default="data_pipeline_agents", env="LANGSMITH_PROJECT")
    enabled: bool = Field(default=False, env="LANGSMITH_ENABLED")
    
    @validator("enabled", pre=True)
    def set_enabled(cls, v, values):
        # Enable LangSmith if API key is provided
        return bool(values.get("api_key")) if v is None else v


class Settings(BaseSettings):
    """Main application settings."""
    
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Sub-configurations
    database: DatabaseSettings = DatabaseSettings()
    clickhouse: ClickHouseSettings = ClickHouseSettings()
    openai: OpenAISettings = OpenAISettings()
    streamlit: StreamlitSettings = StreamlitSettings()
    langsmith: LangSmithSettings = LangSmithSettings()
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        
    @validator("environment")
    def validate_environment(cls, v):
        valid_envs = ["development", "staging", "production"]
        if v not in valid_envs:
            raise ValueError(f"Environment must be one of {valid_envs}")
        return v
    
    @validator("log_level")
    def validate_log_level(cls, v):
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of {valid_levels}")
        return v.upper()


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the global settings instance."""
    return settings


def validate_settings() -> None:
    """Validate that all required settings are properly configured."""
    try:
        # This will trigger validation
        settings.openai.api_key
        settings.database.url
        
        print("✅ Configuration validation successful")
        print(f"   Environment: {settings.environment}")
        print(f"   Database: {settings.database.name}@{settings.database.host}:{settings.database.port}")
        print(f"   OpenAI Model: {settings.openai.model}")
        print(f"   Streamlit: {settings.streamlit.host}:{settings.streamlit.port}")
        
        if settings.langsmith.enabled:
            print(f"   LangSmith: {settings.langsmith.project}")
            
    except Exception as e:
        print(f"❌ Configuration validation failed: {e}")
        raise


if __name__ == "__main__":
    validate_settings()