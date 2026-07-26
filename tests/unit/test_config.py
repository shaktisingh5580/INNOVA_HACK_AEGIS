"""
Unit tests for the configuration module.
"""
import os
import pytest
from pydantic import ValidationError

from aegis.config import Settings
from aegis.main import app

def test_config_loads_from_env() -> None:
    """Test that configuration properly loads from environment variables."""
    os.environ["PORT"] = "9000"
    os.environ["ENVIRONMENT"] = "staging"
    os.environ["HMAC_SECRET_KEY"] = "my_custom_secret_key"
    
    settings = Settings()
    
    assert settings.port == 9000
    assert settings.environment == "staging"
    assert settings.hmac_secret_key == "my_custom_secret_key"
    
    # Cleanup
    del os.environ["PORT"]
    del os.environ["ENVIRONMENT"]
    del os.environ["HMAC_SECRET_KEY"]

def test_config_type_validation() -> None:
    """Test that pydantic catches invalid types."""
    os.environ["PORT"] = "not_a_number"
    
    with pytest.raises(ValidationError):
        Settings()
        
    del os.environ["PORT"]

def test_config_defaults() -> None:
    """Test that default values are applied when env vars are missing."""
    settings = Settings()
    assert settings.port == 8000
    assert settings.host == "0.0.0.0"
    assert settings.environment == "test" # set by conftest.py
    assert settings.drift_threshold == 0.15

def test_fastapi_app_initialization() -> None:
    """Test that the FastAPI app initializes properly with defaults."""
    assert app.title == "AEGIS Security Control Plane"
    assert app.version == "3.1.0"
    
    # Verify CORS middleware is present
    middleware_classes = [m.cls.__name__ for m in app.user_middleware]
    assert "CORSMiddleware" in middleware_classes
