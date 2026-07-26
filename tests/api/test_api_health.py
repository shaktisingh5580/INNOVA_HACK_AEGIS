"""Tests for health API."""
import pytest
from fastapi.testclient import TestClient
from aegis.main import app

client = TestClient(app)

def test_get_health():
    response = client.get("/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_health_deep():
    response = client.get("/v1/health/deep")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "components" in response.json()
