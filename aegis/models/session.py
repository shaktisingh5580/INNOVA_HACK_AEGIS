"""
Session models
"""
from pydantic import BaseModel
from typing import List, Dict, Any
from aegis.models.intent import IntentInvariant
from aegis.models.manifest import ToolManifest
from aegis.models.graph import ExecutionGraph

class SessionCreate(BaseModel):
    user_intent: str
    tools: List[Dict[str, Any]]
    ttl_seconds: int
    policies: Dict[str, Any]

class SessionState(BaseModel):
    session_id: str
    intent: IntentInvariant
    manifest: ToolManifest
    graph: ExecutionGraph
    policies: Dict[str, Any] = {}

class SessionResponse(BaseModel):
    session_id: str
    intent: IntentInvariant
    manifest: ToolManifest
    graph: ExecutionGraph
