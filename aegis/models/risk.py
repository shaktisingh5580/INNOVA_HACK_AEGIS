"""
Risk assessment models
"""
from pydantic import BaseModel, Field

class RiskFactors(BaseModel):
    violations: int
    prover_disagreement: float
    tool_sensitivity: float
    injection_flag: bool

class RiskScore(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    factors: RiskFactors

class RiskDecision(BaseModel):
    decision: str
    risk: RiskScore
