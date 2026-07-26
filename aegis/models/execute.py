from pydantic import BaseModel
from typing import Dict, Any, Optional

class ExecuteRequest(BaseModel):
    session_id: str
    tool_name: str
    tool_type: str  # "COMMAND" or "QUERY"
    parameters: Dict[str, Any]
    raw_data_context: str
    
class ExecuteResponse(BaseModel):
    decision: str  # "EXECUTE", "BLOCK", "HUMAN_REVIEW"
    risk_score: float
    output: Optional[Any] = None
    reason: Optional[str] = None
    drift_alert: bool = False
    circuit_open: bool = False
