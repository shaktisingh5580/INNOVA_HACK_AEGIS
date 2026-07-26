import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from aegis.core.pipeline import execute_pipeline, circuit_breaker
from aegis.models.execute import ExecuteRequest
from aegis.models.session import SessionState
from aegis.models.manifest import ToolManifest, ManifestSignature

from aegis.models.intent import IntentInvariant
from aegis.models.graph import ExecutionGraph

@pytest.fixture
def dummy_session():
    intent = IntentInvariant(
        action_types=["READ"],
        target_entities=["db"],
        parameter_bounds={},
        forbidden_actions=[],
        intent_hash="hash"
    )
    graph = ExecutionGraph(nodes=[], edges=[], is_frozen=True)
    return SessionState(
        session_id="sess_123",
        intent=intent,
        manifest=ToolManifest(
            tools=[], 
            signature_data=ManifestSignature(topology_hash="h", signature="s", frozen_at=0.0, expires_at=1.0)
        ),
        graph=graph
    )

@pytest.fixture(autouse=True)
def reset_cb():
    circuit_breaker.block_count = 0
    circuit_breaker.state = circuit_breaker.state.CLOSED

@pytest.fixture
def mock_gate():
    with patch("aegis.core.pipeline.run_verification_gate", new_callable=AsyncMock) as mock:
        from aegis.models.verification import VerificationResult
        mock.return_value = VerificationResult(
            decision="EXECUTE", risk_score=0.1, latency_ms=10.0
        )
        yield mock

@pytest.fixture
def mock_executor():
    with patch("aegis.core.pipeline.execute_tool") as mock:
        from aegis.core.executor import ExecutionResult
        mock.return_value = ExecutionResult(success=True, output={"status": "ok"})
        yield mock

@pytest.mark.asyncio
async def test_pipeline_happy_path(dummy_session, mock_gate, mock_executor):
    req = ExecuteRequest(
        session_id="sess_123", tool_name="query_db", tool_type="QUERY",
        parameters={}, raw_data_context="test"
    )
    res = await execute_pipeline(dummy_session, req)
    
    assert res.decision == "EXECUTE"
    assert res.output == {"status": "ok"}
    assert res.drift_alert is False
    assert res.circuit_open is False

@pytest.mark.asyncio
async def test_pipeline_block_gate(dummy_session, mock_gate, mock_executor):
    from aegis.models.verification import VerificationResult
    mock_gate.return_value = VerificationResult(
        decision="BLOCK", risk_score=1.0, reason="blocked by z3", latency_ms=10.0
    )
    
    req = ExecuteRequest(
        session_id="sess_123", tool_name="drop_db", tool_type="COMMAND",
        parameters={}, raw_data_context="test"
    )
    res = await execute_pipeline(dummy_session, req)
    
    assert res.decision == "BLOCK"
    assert "blocked by z3" in res.reason
    assert res.output is None
    assert circuit_breaker.block_count == 1
    mock_executor.assert_not_called()

@pytest.mark.asyncio
async def test_pipeline_human_review(dummy_session, mock_gate, mock_executor):
    from aegis.models.verification import VerificationResult
    mock_gate.return_value = VerificationResult(
        decision="HUMAN_REVIEW", risk_score=0.5, reason="irreversible", latency_ms=10.0
    )
    
    req = ExecuteRequest(
        session_id="sess_123", tool_name="send_email", tool_type="COMMAND",
        parameters={}, raw_data_context="test"
    )
    res = await execute_pipeline(dummy_session, req)
    
    assert res.decision == "HUMAN_REVIEW"
    assert circuit_breaker.block_count == 1
    mock_executor.assert_not_called()

@pytest.mark.asyncio
async def test_pipeline_drift_detected(dummy_session, mock_gate, mock_executor):
    with patch("aegis.core.pipeline.drift_detector.check_drift", return_value=(True, 0.5, False)):
        req = ExecuteRequest(
            session_id="sess_123", tool_name="query_db", tool_type="QUERY",
            parameters={}, raw_data_context="test"
        )
        res = await execute_pipeline(dummy_session, req)
        
        assert res.decision == "EXECUTE"
        assert res.drift_alert is True

@pytest.mark.asyncio
async def test_pipeline_circuit_breaker_triggers(dummy_session, mock_gate, mock_executor):
    from aegis.models.verification import VerificationResult
    mock_gate.return_value = VerificationResult(
        decision="BLOCK", risk_score=1.0, reason="blocked", latency_ms=10.0
    )
    
    req = ExecuteRequest(
        session_id="sess_123", tool_name="drop_db", tool_type="COMMAND",
        parameters={}, raw_data_context="test"
    )
    
    # 1st block
    await execute_pipeline(dummy_session, req)
    # 2nd block
    await execute_pipeline(dummy_session, req)
    # 3rd block (triggers CB)
    res3 = await execute_pipeline(dummy_session, req)
    
    assert res3.decision == "BLOCK"
    assert res3.circuit_open is True
    
    # 4th request gets blocked immediately without running gate
    mock_gate.reset_mock()
    res4 = await execute_pipeline(dummy_session, req)
    assert res4.decision == "BLOCK"
    assert "Circuit Breaker OPEN" in res4.reason
    assert res4.circuit_open is True
    mock_gate.assert_not_called()

@pytest.mark.asyncio
async def test_pipeline_executor_fails_unwinds(dummy_session, mock_gate, mock_executor):
    from aegis.core.executor import ExecutionResult
    mock_executor.return_value = ExecutionResult(success=False, output=None, error="Execution error")
    
    with patch("aegis.core.pipeline.saga_manager.unwind") as mock_unwind:
        req = ExecuteRequest(
            session_id="sess_123", tool_name="query_db", tool_type="QUERY",
            parameters={}, raw_data_context="test"
        )
        res = await execute_pipeline(dummy_session, req)
        
        assert res.decision == "BLOCK"
        assert "Execution failed" in res.reason
        mock_unwind.assert_called_once()
