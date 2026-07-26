"""
Application configuration using pydantic-settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """
    AEGIS settings model loaded from environment variables or .env file.
    """
    port: int = Field(default=8000, description="Port to listen on")
    host: str = Field(default="0.0.0.0", description="Host to bind to")
    environment: str = Field(default="development", description="Runtime environment")
    log_level: str = Field(default="info", description="Logging level")
    
    # Security parameters
    hmac_secret_key: str = Field(
        default="change_me_in_production_32_bytes_min",
        description="Secret key for signing manifest HMACs"
    )
    drift_threshold: float = Field(
        default=0.15,
        description="Cosine distance threshold for goal drift detection"
    )
    max_saga_depth: int = Field(
        default=10, 
        description="Maximum depth of the compensating transaction stack"
    )
    circuit_breaker_threshold: int = Field(
        default=3,
        description="Number of blocked actions before terminating a session"
    )

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }


# Global settings instance
settings = Settings()
