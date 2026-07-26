"""Intent-plan alignment validation."""
from typing import List
from aegis.models.manifest import ToolDeclaration
from aegis.models.intent import IntentInvariant

def validate_plan_alignment(tools: List[ToolDeclaration], intent: IntentInvariant) -> bool:
    """
    Validates that the provided tools align with the extracted intent.
    
    @param tools {List[ToolDeclaration]} The tools requested by the planner.
    @param intent {IntentInvariant} The verified user intent.
    @returns {bool} True if the plan is aligned, False if it violates intent.
    """
    for tool in tools:
        if tool.type == "COMMAND":
            action_name = tool.name.upper()
            
            # Check forbidden actions
            for forbidden in intent.forbidden_actions:
                if forbidden in action_name or action_name in forbidden:
                    return False
                    
            # Check if action is in intent
            is_allowed = False
            for allowed in intent.action_types:
                if allowed in action_name or action_name in allowed:
                    is_allowed = True
                    break
                    
            if not is_allowed and "UNKNOWN" not in intent.action_types:
                return False
                
    return True
