import pytest
from aegis.core.verifier_policy import PolicyEngine, evaluate_policy
from aegis.models.verification import PolicyResult

def test_registered_tool_allowed():
    session_policies = {
        "allowed_tools": ["transfer", "query"],
        "roles": ["admin"]
    }
    res = evaluate_policy("agent1", "transfer", {}, session_policies)
    assert res.result == "ALLOW"
    assert res.policies_evaluated == 3
    assert res.reason is None

def test_unregistered_tool_denied():
    session_policies = {
        "allowed_tools": ["query"]
    }
    res = evaluate_policy("agent1", "transfer", {}, session_policies)
    assert res.result == "DENY"
    assert "not registered" in res.reason
    assert res.policies_evaluated == 1

def test_insufficient_role_denied():
    session_policies = {
        "allowed_tools": ["transfer"],
        "tool_roles": {"transfer": "finance_admin"},
        "roles": ["viewer"]
    }
    res = evaluate_policy("agent1", "transfer", {}, session_policies)
    assert res.result == "DENY"
    assert "Insufficient role" in res.reason
    assert res.policies_evaluated == 2

def test_rate_limit_exceeded_denied():
    session_policies = {
        "allowed_tools": ["transfer"],
        "rate_limits": {
            "transfer": {"current": 100, "max": 100}
        }
    }
    res = evaluate_policy("agent1", "transfer", {}, session_policies)
    assert res.result == "DENY"
    assert "Rate limit exceeded" in res.reason
    assert res.policies_evaluated == 3

def test_multiple_policies_evaluated():
    # It must evaluate multiple and stop on the first failure or return ALLOW for all
    session_policies = {
        "allowed_tools": ["transfer"],
        "tool_roles": {"transfer": "admin"},
        "roles": ["admin"],
        "rate_limits": {
            "transfer": {"current": 99, "max": 100}
        }
    }
    res = evaluate_policy("agent1", "transfer", {}, session_policies)
    assert res.result == "ALLOW"
    assert res.policies_evaluated == 3

def test_no_policies_registered():
    engine = PolicyEngine(policies=[])
    res = engine.evaluate("agent1", "transfer", {}, {})
    assert res.result == "ALLOW"
    assert res.policies_evaluated == 0
    assert "No policies registered" in res.reason

def test_structured_result_reason():
    session_policies = {} # no allowed_tools
    res = evaluate_policy("agent1", "unknown_tool", {}, session_policies)
    assert res.result == "DENY"
    assert isinstance(res, PolicyResult)
    assert isinstance(res.reason, str)
