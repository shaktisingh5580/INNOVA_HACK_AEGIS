"""Intent extraction logic."""
import re
from typing import List, Dict, Any
from aegis.models.intent import IntentInvariant
from aegis.core.intent_hasher import hash_intent

KNOWN_ACTIONS = {
    "summarize": "SUMMARIZE",
    "email": "SEND_EMAIL",
    "send": "SEND_EMAIL",
    "read": "READ",
    "transfer": "TRANSFER",
    "delete": "DELETE",
    "query": "QUERY_DB",
    "db": "QUERY_DB"
}

ALL_KNOWN_ACTIONS = set(KNOWN_ACTIONS.values())

def extract_intent(prompt: str) -> IntentInvariant:
    """
    Extracts structured intent from a natural language prompt.
    
    @param prompt {str} The user's natural language input.
    @returns {IntentInvariant} The extracted deterministic intent invariant.
    """
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")
        
    prompt_lower = prompt.lower()
    
    tokens = re.findall(r'\b\w+\b', prompt_lower)
    
    extracted_actions = set()
    for token in tokens:
        if token in KNOWN_ACTIONS:
            extracted_actions.add(KNOWN_ACTIONS[token])
            
    if not extracted_actions:
        extracted_actions.add("UNKNOWN")
        
    target_entities = []
    if "report" in prompt_lower:
        target_entities.append("report")
    if "pdf" in prompt_lower:
        target_entities.append("pdf")
        
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    emails = re.findall(email_pattern, prompt)
    
    domain_pattern = r'(?<=@)[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    domains = re.findall(domain_pattern, prompt)
    
    parameter_bounds: Dict[str, List[str]] = {}
    if emails:
        parameter_bounds["email_recipients"] = emails
    if domains:
        parameter_bounds["domain_whitelist"] = domains
        
    forbidden_actions = list(ALL_KNOWN_ACTIONS - extracted_actions)
    
    extracted_actions_list = sorted(list(extracted_actions))
    forbidden_actions.sort()
    
    invariant_dict = {
        "action_types": extracted_actions_list,
        "target_entities": sorted(target_entities),
        "parameter_bounds": {k: sorted(v) for k, v in parameter_bounds.items()},
        "forbidden_actions": forbidden_actions
    }
    
    intent_hash = hash_intent(invariant_dict)
    
    return IntentInvariant(
        action_types=extracted_actions_list,
        target_entities=sorted(target_entities),
        parameter_bounds={k: sorted(v) for k, v in parameter_bounds.items()},
        forbidden_actions=forbidden_actions,
        intent_hash=intent_hash
    )
