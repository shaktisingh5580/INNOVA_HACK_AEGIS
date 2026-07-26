import pytest
from aegis.core.risk_scorer import compute_risk_score

def test_risk_scorer_all_zeros():
    assert compute_risk_score([], 0.0, 0.0, 0.0) == 0.0

def test_risk_scorer_all_max():
    # R = min(1.0, 0.40*1.0 + 0.20*1.0 + 0.20*1.0 + 0.20*1.0) = min(1.0, 1.0) = 1.0
    # Actually if V has PROMPT_INJECTION, V=1.0. If we pass 1.0 for others... wait data_delta etc can be > 1.0.
    assert compute_risk_score(["PROMPT_INJECTION"], 1.0, 1.0, 1.0) == 1.0
    # Test capping at 1.0
    assert compute_risk_score(["PROMPT_INJECTION"], 10.0, 10.0, 10.0) == 1.0

def test_risk_scorer_injection_flag_alone():
    # w1 = 0.40
    assert compute_risk_score(["PROMPT_INJECTION"], 0.0, 0.0, 0.0) == 0.40

def test_risk_scorer_known_weighted():
    # Generic flag -> V=0.5 -> w1*V = 0.20
    # data_delta = 0.5 -> w2*0.5 = 0.10
    # tool_sensitivity = 0.5 -> w3*0.5 = 0.10
    # intent = 0.0 -> w4*0 = 0.0
    # Total = 0.40
    res = compute_risk_score(["SOME_FLAG"], 0.5, 0.5, 0.0)
    assert pytest.approx(res, 0.0001) == 0.40

def test_risk_scorer_floor():
    assert compute_risk_score([], -1.0, -1.0, -1.0) == 0.0
