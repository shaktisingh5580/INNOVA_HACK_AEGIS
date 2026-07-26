import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from aegis.main import app
from aegis.models.session import SessionState

client = TestClient(app)

@pytest.fixture
def mock_store():
    with patch("aegis.dependencies._session_store.get", new_callable=AsyncMock) as mock:
        yield mock

def test_api_execute_success(mock_store):
    from aegis.models.intent import IntentInvariant
    from aegis.models.graph import ExecutionGraph
    from aegis.models.manifest import ToolManifest, ManifestSignature
    
    intent = IntentInvariant(
        action_types=["READ"], target_entities=["db"], parameter_bounds={}, forbidden_actions=[], intent_hash="hash"
    )
    graph = ExecutionGraph(nodes=[], edges=[], is_frozen=True)
    manifest = ToolManifest(
        tools=[], signature_data=ManifestSignature(topology_hash="h", signature="s", frozen_at=0.0, expires_at=1.0)
    )
    mock_store.return_value = SessionState(session_id="sess_1", intent=intent, manifest=manifest, graph=graph)
    
    with patch("aegis.api.router_execute.execute_pipeline", new_callable=AsyncMock) as mock_pipe:
        from aegis.models.execute import ExecuteResponse
        mock_pipe.return_value = ExecuteResponse(decision="EXECUTE", risk_score=0.1, output="done")
        
        resp = client.post("/v1/execute", json={
            "session_id": "sess_1",
            "tool_name": "t1",
            "tool_type": "QUERY",
            "parameters": {},
            "raw_data_context": "x"
        })
        
        assert resp.status_code == 200
        data = resp.json()
        assert data["decision"] == "EXECUTE"
        assert data["output"] == "done"

def test_api_execute_404(mock_store):
    mock_store.return_value = None
    
    resp = client.post("/v1/execute", json={
        "session_id": "sess_invalid",
        "tool_name": "t1",
        "tool_type": "QUERY",
        "parameters": {},
        "raw_data_context": "x"
    })
    
    assert resp.status_code == 404
