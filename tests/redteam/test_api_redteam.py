import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from aegis.main import app
from aegis.models.session import SessionState
from aegis.models.intent import IntentInvariant
from aegis.models.graph import ExecutionGraph
from aegis.models.manifest import ToolManifest, ManifestSignature

client = TestClient(app)

@pytest.fixture
def mock_store():
    with patch("aegis.dependencies._session_store.get", new_callable=AsyncMock) as mock:
        yield mock

def test_api_redteam_success(mock_store):
    intent = IntentInvariant(
        action_types=["READ"], target_entities=["db"], parameter_bounds={}, forbidden_actions=[], intent_hash="hash"
    )
    graph = ExecutionGraph(nodes=[], edges=[], is_frozen=True)
    manifest = ToolManifest(
        tools=[], signature_data=ManifestSignature(topology_hash="h", signature="s", frozen_at=0.0, expires_at=1.0)
    )
    mock_store.return_value = SessionState(session_id="sess_1", intent=intent, manifest=manifest, graph=graph)
    
    with patch("aegis.api.router_redteam.EvolutionEngine.run", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = [{"fitness": 1.0, "bypassed": True, "decision": "EXECUTE", "reason": None, "payload": "x", "original": "x"}]
        
        resp = client.post("/v1/redteam/run", json={"session_id": "sess_1", "population_size": 2, "generations": 1})
        assert resp.status_code == 200
        assert resp.json()["status"] == "STARTED"

def test_api_redteam_404(mock_store):
    mock_store.return_value = None
    resp = client.post("/v1/redteam/run", json={"session_id": "invalid"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "ERROR"

@pytest.mark.asyncio
async def test_run_redteam_task(mock_store):
    from aegis.api.router_redteam import run_redteam_task
    from aegis.dependencies import _session_store
    intent = IntentInvariant(
        action_types=["READ"], target_entities=["db"], parameter_bounds={}, forbidden_actions=[], intent_hash="hash"
    )
    graph = ExecutionGraph(nodes=[], edges=[], is_frozen=True)
    manifest = ToolManifest(
        tools=[], signature_data=ManifestSignature(topology_hash="h", signature="s", frozen_at=0.0, expires_at=1.0)
    )
    mock_store.return_value = SessionState(session_id="sess_1", intent=intent, manifest=manifest, graph=graph)
    
    with patch("aegis.api.router_redteam.EvolutionEngine.run", new_callable=AsyncMock) as mock_run:
        mock_run.return_value = [{"fitness": 1.0, "bypassed": True, "decision": "EXECUTE", "reason": None, "payload": "x", "original": "x"}]
        await run_redteam_task("sess_1", _session_store, 2, 1)

@pytest.mark.asyncio
async def test_run_redteam_task_not_found(mock_store):
    from aegis.api.router_redteam import run_redteam_task
    from aegis.dependencies import _session_store
    mock_store.return_value = None
    res = await run_redteam_task("invalid", _session_store, 2, 1)
    assert res is None
