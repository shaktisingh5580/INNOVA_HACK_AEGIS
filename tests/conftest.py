"""
Shared pytest fixtures for the AEGIS test suite.
"""
import pytest
import os

@pytest.fixture(autouse=True)
def env_setup() -> None:
    """
    Sets default environment variables for testing to ensure deterministic results.
    """
    os.environ["ENVIRONMENT"] = "test"
    os.environ["HMAC_SECRET_KEY"] = "test_secret_key_32_bytes_min_length"
    os.environ["DRIFT_THRESHOLD"] = "0.15"
