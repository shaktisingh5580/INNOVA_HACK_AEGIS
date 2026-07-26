"""
Verification models
"""
from pydantic import BaseModel
from typing import Dict, Any, Optional

class VerificationRequest(BaseModel):
    session_id: str
    tool_name: str
    parameters: Dict[str, Any]
    raw_data_context: str

class Z3Result(BaseModel):
    result: str
    constraints_checked: int
    latency_ms: float
    violation: Optional[str] = None

class PolicyResult(BaseModel):
    result: str
    policies_evaluated: int
    latency_ms: float
    reason: Optional[str] = None

class ProverVote(BaseModel):
    decision: str
    confidence: float
    latency_ms: float

class VerificationResult(BaseModel):
    decision: str
    reason: Optional[str] = None
    risk_score: float
    latency_ms: float
    z3_proof: Optional[Z3Result] = None
    policy_check: Optional[PolicyResult] = None
    semantic_prover: Optional[ProverVote] = None
