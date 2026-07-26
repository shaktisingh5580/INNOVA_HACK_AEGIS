"""Tests for intent hasher."""
from aegis.core.intent_hasher import hash_intent

def test_deterministic_hash():
    dict1 = {"action_types": ["READ"], "target_entities": ["file"]}
    dict2 = {"target_entities": ["file"], "action_types": ["READ"]}
    
    hash1 = hash_intent(dict1)
    hash2 = hash_intent(dict2)
    
    assert hash1 == hash2
    assert hash1.startswith("sha256:")

def test_different_hash():
    dict1 = {"action_types": ["READ"]}
    dict2 = {"action_types": ["WRITE"]}
    
    assert hash_intent(dict1) != hash_intent(dict2)
