"""
Audit models
"""
from pydantic import BaseModel
from typing import Optional

class AuditRecord(BaseModel):
    audit_id: str
    timestamp: str
    session_id: str
    tool: str
    decision: str
    risk_score: float
    stage_reached: str
    latency_ms: float

class AuditQuery(BaseModel):
    session_id: Optional[str] = None
    limit: int = 100
