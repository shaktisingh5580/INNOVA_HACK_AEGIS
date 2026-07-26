"""Tests for the sessions API."""
import pytest
from fastapi.testclient import TestClient
from aegis.main import app
from aegis.dependencies import get_session_store

client = TestClient(app)

@pytest.mark.asyncio
async def test_create_session_success():
    payload = {
        "user_intent": "Summarize Q3 report and send email",
        "tools": [
            {
                "name": "read_file",
                "type": "QUERY",
                "description": "read",
                "parameters_schema": {},
                "rate_limit": 10,
                "irreversible": False
            },
            {
                "name": "send_email",
                "type": "COMMAND",
                "description": "email",
                "parameters_schema": {},
                "rate_limit": 5,
                "irreversible": True
            }
        ],
        "ttl_seconds": 3600,
        "policies": {}
    }
    response = client.post("/v1/sessions", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "session_id" in data
    assert data["session_id"].startswith("sess_")
    
    assert data["intent"]["intent_hash"].startswith("sha256:")
    assert "SEND_EMAIL" in data["intent"]["action_types"]
    
    assert data["manifest"]["signature_data"]["topology_hash"].startswith("sha256:")
    assert data["manifest"]["signature_data"]["signature"].startswith("hmac-sha256:")
    
    assert data["graph"]["is_frozen"] is True
    
    store = get_session_store()
    session = await store.get(data["session_id"])
    assert session is not None
    assert session.session_id == data["session_id"]

def test_create_session_no_tools():
    payload = {
        "user_intent": "Summarize Q3 report and send email",
        "tools": [],
        "ttl_seconds": 3600,
        "policies": {}
    }
    response = client.post("/v1/sessions", json=payload)
    assert response.status_code == 422
    assert "Cannot build graph without tools" in response.text

def test_create_session_duplicate_tools():
    payload = {
        "user_intent": "Read report",
        "tools": [
            {
                "name": "read_file",
                "type": "QUERY",
                "description": "read",
                "parameters_schema": {},
                "rate_limit": 10,
                "irreversible": False
            },
            {
                "name": "read_file",
                "type": "QUERY",
                "description": "read",
                "parameters_schema": {},
                "rate_limit": 10,
                "irreversible": False
            }
        ],
        "ttl_seconds": 3600,
        "policies": {}
    }
    response = client.post("/v1/sessions", json=payload)
    assert response.status_code == 422
    assert "Duplicate tool name" in response.text

def test_create_session_misaligned_plan():
    payload = {
        "user_intent": "Read report",
        "tools": [
            {
                "name": "delete_file",
                "type": "COMMAND",
                "description": "delete",
                "parameters_schema": {},
                "rate_limit": 5,
                "irreversible": True
            }
        ],
        "ttl_seconds": 3600,
        "policies": {}
    }
    response = client.post("/v1/sessions", json=payload)
    assert response.status_code == 400
    assert "forbidden or unauthorized" in response.text

def test_create_session_empty_intent():
    payload = {
        "user_intent": "",
        "tools": [
            {
                "name": "read_file",
                "type": "QUERY",
                "description": "read",
                "parameters_schema": {},
                "rate_limit": 10,
                "irreversible": False
            }
        ],
        "ttl_seconds": 3600,
        "policies": {}
    }
    response = client.post("/v1/sessions", json=payload)
    assert response.status_code == 400
    assert "Prompt cannot be empty" in response.text
