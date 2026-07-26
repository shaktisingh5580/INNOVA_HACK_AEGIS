import pytest
from aegis.core.decision_router import route_decision

def test_route_execute():
    assert route_decision(0.10) == "EXECUTE"
    assert route_decision(0.29) == "EXECUTE"
    assert route_decision(0.0) == "EXECUTE"

def test_route_human_review():
    assert route_decision(0.30) == "HUMAN_REVIEW"
    assert route_decision(0.50) == "HUMAN_REVIEW"
    assert route_decision(0.74) == "HUMAN_REVIEW"

def test_route_block():
    assert route_decision(0.75) == "BLOCK"
    assert route_decision(0.90) == "BLOCK"
    assert route_decision(1.0) == "BLOCK"
