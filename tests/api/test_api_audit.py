import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from aegis.main import app
from aegis.models.session import SessionState
from aegis.models.audit import AuditRecord

client = TestClient(app)

@pytest.fixture
def mock_store():
    with patch("aegis.dependencies._session_store.get", new_callable=AsyncMock) as mock:
        yield mock

def test_api_audit_success(mock_store):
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
    
    with patch("aegis.api.router_audit.audit_storage.query") as mock_query:
        mock_query.return_value = [
            AuditRecord(audit_id="1", timestamp="ts", session_id="sess_1", tool="t1", decision="EXECUTE", risk_score=0.0, stage_reached="EXECUTION", latency_ms=10.0)
        ]
        
        resp = client.get("/v1/audit/sess_1")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["audit_id"] == "1"

def test_api_audit_empty(mock_store):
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
    
    with patch("aegis.api.router_audit.audit_storage.query") as mock_query:
        mock_query.return_value = []
        
        resp = client.get("/v1/audit/sess_1")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 0

def test_api_audit_404(mock_store):
    mock_store.return_value = None
    
    resp = client.get("/v1/audit/sess_invalid")
    assert resp.status_code == 404
