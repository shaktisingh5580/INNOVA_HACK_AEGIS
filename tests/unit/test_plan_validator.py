"""Tests for plan validator."""
import pytest
from aegis.core.plan_validator import validate_plan_alignment
from aegis.models.manifest import ToolDeclaration
from aegis.models.intent import IntentInvariant

def test_valid_plan():
    tools = [
        ToolDeclaration(name="read_file", type="QUERY", description="", parameters_schema={}, rate_limit=10, irreversible=False),
        ToolDeclaration(name="send_email", type="COMMAND", description="", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    intent = IntentInvariant(
        intent_hash="sha256:dummy",
        action_types=["SEND_EMAIL", "READ"],
        target_entities=[],
        parameter_bounds={},
        forbidden_actions=["DELETE_FILE"]
    )
    assert validate_plan_alignment(tools, intent) is True

def test_forbidden_action():
    tools = [
        ToolDeclaration(name="delete_file", type="COMMAND", description="", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    intent = IntentInvariant(
        intent_hash="sha256:dummy",
        action_types=["READ"],
        target_entities=[],
        parameter_bounds={},
        forbidden_actions=["DELETE_FILE"]
    )
    assert validate_plan_alignment(tools, intent) is False

def test_extra_command_not_in_intent():
    tools = [
        ToolDeclaration(name="send_email", type="COMMAND", description="", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    intent = IntentInvariant(
        intent_hash="sha256:dummy",
        action_types=["READ"],
        target_entities=[],
        parameter_bounds={},
        forbidden_actions=["DELETE_FILE"]
    )
    assert validate_plan_alignment(tools, intent) is False
