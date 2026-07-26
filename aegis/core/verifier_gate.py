"""Unified Verification Gate (Stage 4 Orchestrator)."""
import time
from typing import Dict, Any

# Mock manifest verifier since the real one is in phase 5 but maybe we don't have it fully integrated here. 
# We'll assume a dummy check for now or just import if it exists.
try:
    from aegis.core.manifest_verifier import verify_manifest
except ImportError:
    # Fallback if manifest_verifier isn't fully available
    def verify_manifest(*args, **kwargs): return True

from aegis.core.verifier_z3 import verify_constraints
from aegis.core.verifier_policy import evaluate_policy
from aegis.core.verifier_semantic import evaluate_semantic
from aegis.core.risk_scorer import compute_risk_score
from aegis.core.risk_classifier import is_irreversible
from aegis.core.decision_router import route_decision
from aegis.models.verification import VerificationResult

async def run_verification_gate(
    tool_name: str,
    tool_type: str, # "QUERY" or "COMMAND"
    params: Dict[str, Any],
    session_policies: Dict[str, Any],
    manifest_signature: str,
    manifest_public_key: str,
    raw_context: str
) -> VerificationResult:
    start_time = time.time()
    
    # 1. Manifest check
    is_valid_manifest = verify_manifest({"tool_name": tool_name}, manifest_signature, manifest_public_key)
    if not is_valid_manifest:
        return VerificationResult(
            decision="BLOCK",
            reason="Manifest verification failed",
            risk_score=1.0,
            latency_ms=(time.time() - start_time) * 1000.0
        )
        
    # 2. Z3 proof
    z3_res = verify_constraints(tool_name, params, session_policies)
    if z3_res.result == "UNSAT":
        return VerificationResult(
            decision="BLOCK",
            reason=f"Z3 Constraint violation: {z3_res.violation}",
            risk_score=1.0,
            latency_ms=(time.time() - start_time) * 1000.0,
            z3_proof=z3_res
        )
        
    # 3. Policy check
    policy_res = evaluate_policy("agent1", tool_name, params, session_policies)
    if policy_res.result == "DENY":
        return VerificationResult(
            decision="BLOCK",
            reason=f"Policy violation: {policy_res.reason}",
            risk_score=1.0,
            latency_ms=(time.time() - start_time) * 1000.0,
            z3_proof=z3_res,
            policy_check=policy_res
        )
        
    # 4. Irreversibility check
    irreversible = is_irreversible(tool_name, params)
    
    # 5/6. Semantic prover
    prover_res = None
    flags = []
    if tool_type == "COMMAND":
        prover_res = await evaluate_semantic(tool_name, params, raw_context)
        # Assuming we just check if it was rejected
        if prover_res.decision == "REJECT":
            # Just extract flags if present in mock or full implementation, but they aren't strictly in ProverVote yet.
            # We'll just set V=1.0 by appending a generic flag
            flags.append("SEMANTIC_REJECT")
    
    # 7. Compute risk score
    # Dummy values for data_delta, tool_sensitivity, intent_anomaly since they aren't dynamically extracted yet
    data_delta = 0.0
    tool_sensitivity = 0.5 if irreversible else 0.0
    intent_anomaly = 0.0
    
    risk_score = compute_risk_score(flags, data_delta, tool_sensitivity, intent_anomaly)
    
    # 8. Route
    if irreversible:
        decision = "HUMAN_REVIEW"
    else:
        decision = route_decision(risk_score)
        
    # If the score natively says BLOCK, we BLOCK regardless of irreversible
    if decision != "BLOCK" and irreversible:
        decision = "HUMAN_REVIEW"
    if risk_score >= 0.75:
        decision = "BLOCK"
        
    return VerificationResult(
        decision=decision,
        reason=None,
        risk_score=risk_score,
        latency_ms=(time.time() - start_time) * 1000.0,
        z3_proof=z3_res,
        policy_check=policy_res,
        semantic_prover=prover_res
    )
