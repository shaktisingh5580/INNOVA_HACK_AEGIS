"""
Intent extraction models
"""
from pydantic import BaseModel
from typing import List, Dict

class IntentInvariant(BaseModel):
    action_types: List[str]
    target_entities: List[str]
    parameter_bounds: Dict[str, List[str]]
    forbidden_actions: List[str]
    intent_hash: str

class IntentExtractionResult(BaseModel):
    invariant: IntentInvariant
    confidence: float
