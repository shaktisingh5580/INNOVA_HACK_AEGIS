"""
Execution result models
"""
from pydantic import BaseModel
from typing import Dict, Any

class ExecutionResult(BaseModel):
    status: str
    result: Dict[str, Any]
    latency_ms: float

class SagaStep(BaseModel):
    saga_id: str
    action: str
    compensation_action: str

class CircuitBreakerState(BaseModel):
    is_open: bool
    failure_count: int
