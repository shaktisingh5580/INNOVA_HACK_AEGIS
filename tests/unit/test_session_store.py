"""Tests for session store."""
import pytest
import time
from aegis.session.store_memory import InMemorySessionStore
from aegis.models.session import SessionState
from aegis.models.intent import IntentInvariant
from aegis.models.manifest import ToolManifest, ManifestSignature
from aegis.models.graph import ExecutionGraph

@pytest.fixture
def store():
    return InMemorySessionStore()

@pytest.fixture
def mock_session():
    return SessionState(
        session_id="sess_test",
        intent=IntentInvariant(
            action_types=[],
            target_entities=[],
            parameter_bounds={},
            forbidden_actions=[],
            intent_hash=""
        ),
        manifest=ToolManifest(
            tools=[],
            signature_data=ManifestSignature(
                topology_hash="",
                signature="",
                frozen_at=time.time(),
                expires_at=time.time() + 3600
            )
        ),
        graph=ExecutionGraph(nodes=[], edges=[])
    )

@pytest.mark.asyncio
async def test_session_crud(store, mock_session):
    await store.create(mock_session)
    
    retrieved = await store.get(mock_session.session_id)
    assert retrieved is not None
    assert retrieved.session_id == "sess_test"
    
    active = await store.list_active()
    assert len(active) == 1
    
    deleted = await store.delete(mock_session.session_id)
    assert deleted is True
    # Get missing
    assert await store.get("missing") is None
    assert await store.get(mock_session.session_id) is None
    
    # Delete missing
    assert await store.delete("missing") is False

@pytest.mark.asyncio
async def test_session_expiration(store, mock_session):
    mock_session.manifest.signature_data.expires_at = time.time() - 10
    await store.create(mock_session)
    
    assert await store.get(mock_session.session_id) is None
    
    await store.create(mock_session)
    active = await store.list_active()
    assert len(active) == 0
