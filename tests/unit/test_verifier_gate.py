import pytest
import sys
from unittest.mock import patch, AsyncMock, MagicMock

# Mock z3 module before importing anything that depends on it
sys.modules['z3'] = MagicMock()
from aegis.core.verifier_gate import run_verification_gate
from aegis.models.verification import Z3Result, PolicyResult, ProverVote

@pytest.fixture
def mocks():
    with patch("aegis.core.verifier_gate.verify_manifest", return_value=True) as mock_manifest, \
         patch("aegis.core.verifier_gate.verify_constraints", return_value=Z3Result(result="SAT", constraints_checked=1, latency_ms=1.0)) as mock_z3, \
         patch("aegis.core.verifier_gate.evaluate_policy", return_value=PolicyResult(result="ALLOW", policies_evaluated=1, latency_ms=1.0)) as mock_policy, \
         patch("aegis.core.verifier_gate.evaluate_semantic", new_callable=AsyncMock) as mock_semantic:
         
         mock_semantic.return_value = ProverVote(decision="APPROVE", confidence=0.9, latency_ms=1.0)
         yield mock_manifest, mock_z3, mock_policy, mock_semantic

@pytest.mark.asyncio
async def test_gate_query_auto_executes(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    
    res = await run_verification_gate("query", "QUERY", {}, {}, "sig", "pub", "ctx")
    
    assert res.decision == "EXECUTE"
    mock_semantic.assert_not_called()  # Semantic prover skipped for QUERY

@pytest.mark.asyncio
async def test_gate_command_full_pipeline(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    
    # known_reversible = "read_pdf"
    res = await run_verification_gate("read_pdf", "COMMAND", {}, {}, "sig", "pub", "ctx")
    
    assert res.decision == "EXECUTE"
    mock_semantic.assert_called_once()

@pytest.mark.asyncio
async def test_gate_z3_unsat_short_circuit(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    mock_z3.return_value = Z3Result(result="UNSAT", constraints_checked=1, latency_ms=1.0, violation="blocked")
    
    res = await run_verification_gate("read_pdf", "COMMAND", {}, {}, "sig", "pub", "ctx")
    
    assert res.decision == "BLOCK"
    assert "Z3" in res.reason
    mock_policy.assert_not_called()
    mock_semantic.assert_not_called()

@pytest.mark.asyncio
async def test_gate_manifest_fail_short_circuit(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    mock_manifest.return_value = False
    
    res = await run_verification_gate("read_pdf", "COMMAND", {}, {}, "sig", "pub", "ctx")
    
    assert res.decision == "BLOCK"
    assert "Manifest" in res.reason
    mock_z3.assert_not_called()

@pytest.mark.asyncio
async def test_gate_policy_fail(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    mock_policy.return_value = PolicyResult(result="DENY", policies_evaluated=1, latency_ms=1.0, reason="blocked")
    
    res = await run_verification_gate("read_pdf", "COMMAND", {}, {}, "sig", "pub", "ctx")
    
    assert res.decision == "BLOCK"
    assert "Policy" in res.reason
    mock_semantic.assert_not_called()

@pytest.mark.asyncio
async def test_gate_irreversible_forces_human_review(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    
    # send_email is known irreversible
    res = await run_verification_gate("send_email", "COMMAND", {}, {}, "sig", "pub", "ctx")
    
    assert res.decision == "HUMAN_REVIEW"
    assert res.risk_score < 0.75  # The risk score is low, but irreversible forced HUMAN_REVIEW

@pytest.mark.asyncio
async def test_gate_high_risk_blocks_irreversible(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    
    # If semantic prover returns REJECT, flags are added, V=1.0, R=0.40
    # Wait, irreversible adds tool_sensitivity=0.5 -> w3*0.5 = 0.10. Total=0.50. Still HUMAN_REVIEW.
    # To get >= 0.75, let's mock compute_risk_score!
    with patch("aegis.core.verifier_gate.compute_risk_score", return_value=0.90):
        res = await run_verification_gate("send_email", "COMMAND", {}, {}, "sig", "pub", "ctx")
        
        assert res.decision == "BLOCK"  # Overrides irreversible's HUMAN_REVIEW

@pytest.mark.asyncio
async def test_gate_semantic_reject_flag(mocks):
    mock_manifest, mock_z3, mock_policy, mock_semantic = mocks
    mock_semantic.return_value = ProverVote(decision="REJECT", confidence=0.9, latency_ms=1.0)
    
    res = await run_verification_gate("read_pdf", "COMMAND", {}, {}, "sig", "pub", "ctx")
    
    # R = w1*V + w3*S. V=1.0 (from SEMANTIC_REJECT), S=0.0. R = 0.40 -> HUMAN_REVIEW
    assert res.decision == "HUMAN_REVIEW"
