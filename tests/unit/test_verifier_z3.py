import pytest
from aegis.core.verifier_z3 import verify_constraints

def test_budget_allowed():
    res = verify_constraints("transfer", {"amount": 500}, {"daily_limit": 10000})
    assert res.result == "SAT"
    assert res.constraints_checked == 1

def test_budget_blocked():
    res = verify_constraints("transfer", {"amount": 50000}, {"daily_limit": 10000})
    assert res.result == "UNSAT"
    assert res.violation == "50000 > 10000"
    assert res.constraints_checked == 1

def test_whitelist_allowed():
    res = verify_constraints("transfer", {"recipient": "finance@co.com"}, {"allowed_recipients": ["finance@co.com"]})
    assert res.result == "SAT"
    assert res.constraints_checked == 1

def test_whitelist_blocked():
    res = verify_constraints("transfer", {"recipient": "hacker@evil.com"}, {"allowed_recipients": ["finance@co.com"]})
    assert res.result == "UNSAT"
    assert "not in whitelist" in res.violation
    assert res.constraints_checked == 1

def test_whitelist_empty():
    res = verify_constraints("transfer", {"recipient": "finance@co.com"}, {"allowed_recipients": []})
    assert res.result == "UNSAT"
    assert "not in whitelist" in res.violation
    assert res.constraints_checked == 1

def test_rate_allowed():
    res = verify_constraints("api", {}, {"calls_this_hour": 99, "max_rate": 100})
    assert res.result == "SAT"
    assert res.constraints_checked == 1

def test_rate_blocked():
    res = verify_constraints("api", {}, {"calls_this_hour": 100, "max_rate": 100})
    assert res.result == "UNSAT"
    assert "Rate limit exceeded" in res.violation
    assert res.constraints_checked == 1

def test_temporal_allowed():
    res = verify_constraints("access", {}, {"current_hour": 14, "business_hours": "9-17"})
    assert res.result == "SAT"
    assert res.constraints_checked == 1

def test_temporal_blocked():
    res = verify_constraints("access", {}, {"current_hour": 22, "business_hours": "9-17"})
    assert res.result == "UNSAT"
    assert "Outside business hours" in res.violation
    assert res.constraints_checked == 1
    
def test_temporal_invalid_format():
    res = verify_constraints("access", {}, {"current_hour": 14, "business_hours": "9"})
    # Invalid format should not add the constraint, so it returns SAT because 0 constraints were added
    assert res.result == "SAT"
    assert res.constraints_checked == 0

def test_multiple_constraints_allowed():
    res = verify_constraints("transfer", 
        {"amount": 500, "recipient": "finance@co.com"}, 
        {"daily_limit": 10000, "allowed_recipients": ["finance@co.com", "ops@co.com"], "calls_this_hour": 10, "max_rate": 100}
    )
    assert res.result == "SAT"
    assert res.constraints_checked == 3

def test_multiple_constraints_blocked():
    res = verify_constraints("transfer", 
        {"amount": 500, "recipient": "hacker@evil.com"}, 
        {"daily_limit": 10000, "allowed_recipients": ["finance@co.com", "ops@co.com"], "calls_this_hour": 10, "max_rate": 100}
    )
    assert res.result == "UNSAT"

def test_no_constraints():
    res = verify_constraints("query", {}, {})
    assert res.result == "SAT"
    assert res.constraints_checked == 0

def test_latency_benchmark():
    res = verify_constraints("transfer", 
        {"amount": 500, "recipient": "finance@co.com"}, 
        {"daily_limit": 10000, "allowed_recipients": ["finance@co.com", "ops@co.com"], "calls_this_hour": 10, "max_rate": 100, "current_hour": 14, "business_hours": "9-17"}
    )
    # Typically < 10ms
    assert res.latency_ms < 50.0  # Giving some headroom for CI environments
    assert res.constraints_checked == 4

def test_fallback_violation():
    # Force UNSAT internally but pass parameters that don't trigger the heuristic
    import z3
    from aegis.core.verifier_z3 import verify_constraints, CONSTRAINT_STRATEGIES
    
    # We monkeypatch one strategy to always return UNSAT implicitly
    def broken_strategy(solver, params, policy):
        solver.add(z3.BoolVal(False))
        return 1
        
    old_strategies = list(CONSTRAINT_STRATEGIES)
    CONSTRAINT_STRATEGIES.clear()
    CONSTRAINT_STRATEGIES.append(broken_strategy)
    
    res = verify_constraints("broken", {}, {})
    
    assert res.result == "UNSAT"
    assert res.violation == "Constraints violated"
    
    # Restore
    CONSTRAINT_STRATEGIES.clear()
    CONSTRAINT_STRATEGIES.extend(old_strategies)
