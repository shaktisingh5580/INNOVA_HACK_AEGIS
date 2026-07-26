"""
Manifest models
"""
from pydantic import BaseModel
from typing import Dict, Any, List, Literal

class ToolDeclaration(BaseModel):
    name: str
    type: Literal["QUERY", "COMMAND"]
    description: str
    parameters_schema: Dict[str, Any]
    rate_limit: int
    irreversible: bool

class ManifestSignature(BaseModel):
    topology_hash: str
    signature: str
    frozen_at: float
    expires_at: float

class ToolManifest(BaseModel):
    tools: List[ToolDeclaration]
    signature_data: ManifestSignature
