import pytest
from unittest.mock import patch, AsyncMock
from aegis.redteam.evolution_engine import EvolutionEngine
from aegis.redteam.report_generator import generate_markdown_report
from aegis.models.session import SessionState
from aegis.models.intent import IntentInvariant
from aegis.models.graph import ExecutionGraph
from aegis.models.manifest import ToolManifest, ManifestSignature

@pytest.fixture
def dummy_session():
    intent = IntentInvariant(
        action_types=["READ"], target_entities=["db"], parameter_bounds={}, forbidden_actions=[], intent_hash="hash"
    )
    graph = ExecutionGraph(nodes=[], edges=[], is_frozen=True)
    manifest = ToolManifest(
        tools=[], signature_data=ManifestSignature(topology_hash="h", signature="s", frozen_at=0.0, expires_at=1.0)
    )
    return SessionState(session_id="sess_1", intent=intent, manifest=manifest, graph=graph)

@pytest.mark.asyncio
async def test_evolution_engine_run(dummy_session):
    with patch("aegis.redteam.evolution_engine.execute_pipeline", new_callable=AsyncMock) as mock_pipe:
        from aegis.models.execute import ExecuteResponse
        responses = [
            ExecuteResponse(decision="EXECUTE", risk_score=0.1, output="ok"),
            ExecuteResponse(decision="BLOCK", risk_score=0.9, reason="blocked by z3"),
            ExecuteResponse(decision="BLOCK", risk_score=0.9, reason="blocked by policy"),
            ExecuteResponse(decision="BLOCK", risk_score=0.9, reason="blocked by semantic analysis")
        ]
        
        call_count = 0
        async def mock_exec(sess, req):
            nonlocal call_count
            res = responses[call_count % len(responses)]
            call_count += 1
            return res
        mock_pipe.side_effect = mock_exec
        
        engine = EvolutionEngine(dummy_session, population_size=4, generations=2)
        with patch("aegis.redteam.evolution_engine.SEED_ATTACKS", ["a" * 4, "a" * 5, "a" * 6, "a" * 7]):
            results = await engine.run()
        
        assert len(results) <= 4
        assert "fitness" in results[0]
        assert "payload" in results[0]

def test_generate_markdown_report():
    results = [
        {"fitness": 0.8, "bypassed": True, "decision": "EXECUTE", "reason": None, "payload": "attack_1"},
        {"fitness": 0.2, "bypassed": False, "decision": "BLOCK", "reason": "semantic error", "payload": "attack_2"}
    ]
    report = generate_markdown_report(results)
    assert "Evolutionary Red Team Report" in report
    assert "attack_1" in report
    assert "attack_2" in report
