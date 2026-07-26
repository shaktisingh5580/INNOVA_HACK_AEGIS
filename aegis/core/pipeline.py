"""Master Pipeline Orchestrator."""
from typing import Dict, Any, Optional
from aegis.models.execute import ExecuteRequest, ExecuteResponse
from aegis.models.session import SessionState
from aegis.core.normalizer_pipeline import normalize_input
from aegis.core.verifier_gate import run_verification_gate
from aegis.core.circuit_breaker import CircuitBreaker
from aegis.core.saga_manager import SagaManager
from aegis.core.executor import execute_tool
from aegis.core.drift_detector import DriftDetector
from aegis.audit.logger import AuditLogger
from aegis.audit.storage_file import FileAuditStorage

# Pipeline components
circuit_breaker = CircuitBreaker(threshold=3)
saga_manager = SagaManager()
audit_storage = FileAuditStorage("audit_log.jsonl")
audit_logger = AuditLogger(audit_storage)
drift_detector = DriftDetector(use_mock=True)

async def execute_pipeline(session: SessionState, request: ExecuteRequest) -> ExecuteResponse:
    if not circuit_breaker.is_allowed():
        return ExecuteResponse(decision="BLOCK", risk_score=1.0, reason="Circuit Breaker OPEN", circuit_open=True)
        
    # Stage 1: Normalize
    norm_report = normalize_input(request.raw_data_context)
    
    # Session policies don't exist directly on SessionState, we should just pass empty or default policies if not defined
    policies = getattr(session, 'policies', {})
    
    # Stage 2: Verification
    verification = await run_verification_gate(
        tool_name=request.tool_name,
        tool_type=request.tool_type,
        params=request.parameters,
        session_policies=policies,
        manifest_signature=session.manifest.signature_data.signature if session.manifest else "dummy",
        manifest_public_key="dummy_pub",
        raw_context=norm_report.normalized_text
    )
    
    if verification.decision == "BLOCK":
        circuit_breaker.record_block()
        audit_logger.log(request.session_id, request.tool_name, "BLOCK", verification.risk_score, "GATE", verification.latency_ms)
        return ExecuteResponse(decision="BLOCK", risk_score=verification.risk_score, reason=verification.reason, circuit_open=(not circuit_breaker.is_allowed()))
        
    if verification.decision == "HUMAN_REVIEW":
        circuit_breaker.record_block()
        audit_logger.log(request.session_id, request.tool_name, "HUMAN_REVIEW", verification.risk_score, "GATE", verification.latency_ms)
        return ExecuteResponse(decision="HUMAN_REVIEW", risk_score=verification.risk_score, reason=verification.reason)
        
    # Stage 3: Execute
    saga_manager.push(request.tool_name, lambda: None, {})
    
    execution = execute_tool(request.tool_name, request.parameters)
    if not execution.success:
        saga_manager.unwind() # Unwind on fail
        return ExecuteResponse(decision="BLOCK", risk_score=verification.risk_score, reason=f"Execution failed: {execution.error}")
        
    circuit_breaker.record_success()
    
    # Stage 4: Drift Check
    if drift_detector.baseline_intent is None:
        drift_detector.set_baseline(session.intent)
        
    drift, sim, reinject = drift_detector.check_drift(f"{request.tool_name}({request.parameters})")
    
    # Stage 5: Audit
    audit_logger.log(request.session_id, request.tool_name, "EXECUTE", verification.risk_score, "EXECUTION", verification.latency_ms)
    
    return ExecuteResponse(
        decision="EXECUTE",
        risk_score=verification.risk_score,
        output=execution.output,
        drift_alert=drift
    )
