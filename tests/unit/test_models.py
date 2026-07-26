"""
Unit tests for core data models.
"""
import pytest
from pydantic import ValidationError
from aegis.models import (
    IntentInvariant, IntentExtractionResult,
    ToolDeclaration, ToolManifest, ManifestSignature,
    GraphNode, GraphEdge, ExecutionGraph,
    NormalizationReport, TransformType,
    VerificationRequest, Z3Result, PolicyResult, ProverVote, VerificationResult,
    RiskFactors, RiskScore, RiskDecision,
    ExecutionResult, SagaStep, CircuitBreakerState,
    AuditRecord, AuditQuery,
    SessionCreate, SessionState, SessionResponse,
    AegisError, BlockedError, DriftError, ManifestError
)

def test_intent_invariant():
    inv = IntentInvariant(
        action_types=["SUMMARIZE"],
        target_entities=["doc.pdf"],
        parameter_bounds={"email": ["test@test.com"]},
        forbidden_actions=["DELETE"],
        intent_hash="sha256:123"
    )
    assert inv.action_types == ["SUMMARIZE"]
    
    with pytest.raises(ValidationError):
        IntentInvariant(action_types=["SUMMARIZE"])

def test_tool_declaration():
    tool = ToolDeclaration(
        name="read",
        type="QUERY",
        description="reads file",
        parameters_schema={"type": "object"},
        rate_limit=10,
        irreversible=False
    )
    assert tool.type == "QUERY"
    
    with pytest.raises(ValidationError):
        ToolDeclaration(
            name="read",
            type="INVALID_TYPE",
            description="reads file",
            parameters_schema={"type": "object"},
            rate_limit=10,
            irreversible=False
        )

def test_risk_score():
    factors = RiskFactors(
        violations=0,
        prover_disagreement=0.0,
        tool_sensitivity=0.5,
        injection_flag=False
    )
    score = RiskScore(score=0.5, factors=factors)
    assert score.score == 0.5
    
    with pytest.raises(ValidationError):
        RiskScore(score=1.5, factors=factors)

def test_errors():
    err = BlockedError("blocked")
    assert isinstance(err, AegisError)
    assert err.args[0] == "blocked"

def test_execution_graph():
    graph = ExecutionGraph(nodes=[], edges=[])
    assert graph.is_frozen is False

def test_audit_record():
    record = AuditRecord(
        audit_id="1",
        timestamp="2024-01-01",
        session_id="s1",
        tool="t1",
        decision="EXECUTE",
        risk_score=0.5,
        stage_reached="policy",
        latency_ms=10.0
    )
    assert record.decision == "EXECUTE"
