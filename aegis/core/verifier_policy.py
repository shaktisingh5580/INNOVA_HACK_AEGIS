"""Policy Engine (Stage 4b) module for AEGIS."""
import time
from typing import Dict, Any, Callable, Tuple, List
from aegis.models.verification import PolicyResult

# Type alias for a policy function: (agent_id, tool_name, params, session_policies) -> (is_allowed, reason)
PolicyFunc = Callable[[str, str, Dict[str, Any], Dict[str, Any]], Tuple[bool, str]]

def _policy_tool_registration(agent_id: str, tool_name: str, params: Dict[str, Any], session_policies: Dict[str, Any]) -> Tuple[bool, str]:
    """Check if the tool is registered/allowed for this session."""
    allowed_tools = session_policies.get("allowed_tools")
    if allowed_tools is None:
        return True, ""
    if tool_name not in allowed_tools and "*" not in allowed_tools:
        return False, f"Tool '{tool_name}' is not registered/allowed."
    return True, ""

def _policy_role_permissions(agent_id: str, tool_name: str, params: Dict[str, Any], session_policies: Dict[str, Any]) -> Tuple[bool, str]:
    """Check if the agent has sufficient role for the tool."""
    # Heuristic based on test descriptions: if tool requires a role not present in session, block.
    tool_roles = session_policies.get("tool_roles", {})
    required_role = tool_roles.get(tool_name)
    agent_roles = session_policies.get("roles", [])
    
    if required_role and required_role not in agent_roles:
        return False, f"Insufficient role. Required '{required_role}', got {agent_roles}"
    return True, ""

def _policy_rate_limit(agent_id: str, tool_name: str, params: Dict[str, Any], session_policies: Dict[str, Any]) -> Tuple[bool, str]:
    """Check rate limits for policies."""
    rate_limits = session_policies.get("rate_limits", {})
    if tool_name in rate_limits:
        limit = rate_limits[tool_name].get("max")
        current = rate_limits[tool_name].get("current", 0)
        if limit is not None and current >= limit:
            return False, f"Rate limit exceeded for tool '{tool_name}'"
    return True, ""

# The policy dispatch table
DEFAULT_POLICIES: List[PolicyFunc] = [
    _policy_tool_registration,
    _policy_role_permissions,
    _policy_rate_limit
]

class PolicyEngine:
    def __init__(self, policies: List[PolicyFunc] = None):
        if policies is None:
            self.policies = list(DEFAULT_POLICIES)
        else:
            self.policies = policies

    def evaluate(self, agent_id: str, tool_name: str, params: Dict[str, Any], session_policies: Dict[str, Any]) -> PolicyResult:
        """
        Evaluates the requested action against all registered policies.
        Returns ALLOW if all policies pass. Returns DENY if any fail.
        """
        start_time = time.time()
        
        if not self.policies:
            latency = (time.time() - start_time) * 1000.0
            return PolicyResult(result="ALLOW", policies_evaluated=0, latency_ms=latency, reason="No policies registered")
        
        evaluated = 0
        for policy in self.policies:
            evaluated += 1
            is_allowed, reason = policy(agent_id, tool_name, params, session_policies)
            if not is_allowed:
                latency = (time.time() - start_time) * 1000.0
                return PolicyResult(
                    result="DENY", 
                    policies_evaluated=evaluated, 
                    latency_ms=latency, 
                    reason=reason
                )
                
        latency = (time.time() - start_time) * 1000.0
        return PolicyResult(
            result="ALLOW", 
            policies_evaluated=evaluated, 
            latency_ms=latency, 
            reason=None
        )

# Convenience singleton instance for default usage
_default_engine = PolicyEngine()

def evaluate_policy(agent_id: str, tool_name: str, params: Dict[str, Any], session_policies: Dict[str, Any]) -> PolicyResult:
    return _default_engine.evaluate(agent_id, tool_name, params, session_policies)
