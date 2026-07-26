"""Deterministic hashing for intent invariants."""
import hashlib
import json
from typing import Dict, Any

def hash_intent(intent_data: Dict[str, Any]) -> str:
    """
    Produces a deterministic SHA-256 hash of the intent invariant.
    Keys are sorted to ensure consistent hashing.
    
    @param intent_data {Dict[str, Any]} A dictionary representation of the intent.
    @returns {str} The computed SHA-256 hash prefixed with "sha256:".
    """
    serialized = json.dumps(intent_data, sort_keys=True, separators=(',', ':'))
    hash_obj = hashlib.sha256(serialized.encode('utf-8'))
    return f"sha256:{hash_obj.hexdigest()}"
