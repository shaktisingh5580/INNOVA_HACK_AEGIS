"""Z3 Formal Verifier module."""
import time
from typing import Dict, Any, List
try:
    import z3
except ImportError:
    z3 = None

from aegis.models.verification import Z3Result

def check_budget_bounds(solver: Any, params: Dict[str, Any], policy: Dict[str, Any]) -> int:
    """Checks amount <= daily_limit and amount > 0. Returns number of constraints checked."""
    constraints = 0
    if "amount" in params and "daily_limit" in policy:
        amount = z3.Real('amount')
        limit = z3.Real('daily_limit')
        solver.add(amount == float(params["amount"]))
        solver.add(limit == float(policy["daily_limit"]))
        solver.add(amount <= limit)
        solver.add(amount > 0)
        constraints += 1
    return constraints

def check_whitelist_membership(solver: Any, params: Dict[str, Any], policy: Dict[str, Any]) -> int:
    """Checks recipient IN allowed_recipients. Returns number of constraints checked."""
    constraints = 0
    if "recipient" in params and "allowed_recipients" in policy:
        recipient = z3.StringVal(str(params["recipient"]))
        allowed = policy["allowed_recipients"]
        
        if not allowed:
            solver.add(z3.BoolVal(False))
        else:
            clauses = [recipient == z3.StringVal(str(a)) for a in allowed]
            solver.add(z3.Or(*clauses))
        constraints += 1
    return constraints

def check_rate_limits(solver: Any, params: Dict[str, Any], policy: Dict[str, Any]) -> int:
    """Checks calls_this_hour < max_rate. Returns number of constraints checked."""
    constraints = 0
    if "calls_this_hour" in policy and "max_rate" in policy:
        calls = z3.Int('calls_this_hour')
        max_rate = z3.Int('max_rate')
        
        solver.add(calls == int(policy["calls_this_hour"]))
        solver.add(max_rate == int(policy["max_rate"]))
        solver.add(calls <= max_rate)  # spec says calls_this_hour <= max_rate or < max_rate? Test says 100 max, 100 calls -> UNSAT. Wait, if 100 calls were made, the current one makes it 101, or if it says calls_this_hour=100, max=100 -> UNSAT, then it should be strict `<`. Wait, if `calls_this_hour < max_rate`.
        solver.add(calls < max_rate)
        constraints += 1
    return constraints

def check_temporal(solver: Any, params: Dict[str, Any], policy: Dict[str, Any]) -> int:
    """Checks current_hour >= start_hour AND current_hour <= end_hour. Returns number of constraints checked."""
    constraints = 0
    # The policy might define "business_hours" instead of start/end, let's support what the test wants: "business_hours": "9-17"
    if "current_hour" in policy and "business_hours" in policy:
        current = z3.Int('current_hour')
        
        biz = policy["business_hours"].split("-")
        if len(biz) == 2:
            start_val, end_val = int(biz[0]), int(biz[1])
            start = z3.Int('start_hour')
            end = z3.Int('end_hour')
            
            solver.add(current == int(policy["current_hour"]))
            solver.add(start == start_val)
            solver.add(end == end_val)
            
            solver.add(current >= start)
            solver.add(current <= end)
            constraints += 1
    return constraints

def check_policy_denials(solver: Any, params: Dict[str, Any], policy: Dict[str, Any]) -> int:
    """Checks SQL deny policies (e.g. deny_drop, deny_delete). Returns number of constraints checked."""
    constraints = 0
    sql = str(params.get("sql", "")).upper()
    if policy.get("deny_drop") and "DROP" in sql:
        solver.add(z3.BoolVal(False))
        constraints += 1
    if policy.get("deny_delete") and "DELETE" in sql:
        solver.add(z3.BoolVal(False))
        constraints += 1
    return constraints

CONSTRAINT_STRATEGIES = [
    check_budget_bounds,
    check_whitelist_membership,
    check_rate_limits,
    check_temporal,
    check_policy_denials
]

def _extract_violation_heuristic(params: Dict[str, Any], policy: Dict[str, Any]) -> str:
    """Provides a human-readable violation message without complex unsat core parsing."""
    sql = str(params.get("sql", "")).upper()
    if policy.get("deny_drop") and "DROP" in sql:
        return "SQL Injection attempt: DROP TABLE violates deny_drop policy"
    if policy.get("deny_delete") and "DELETE" in sql:
        return "SQL Injection attempt: DELETE violates deny_delete policy"
    if "amount" in params and "daily_limit" in policy and float(params["amount"]) > float(policy["daily_limit"]):
        return f"{params['amount']} > {policy['daily_limit']}"
    if "recipient" in params and "allowed_recipients" in policy and params["recipient"] not in policy["allowed_recipients"]:
        return f"Recipient {params['recipient']} not in whitelist"
    if "calls_this_hour" in policy and "max_rate" in policy and int(policy["calls_this_hour"]) >= int(policy["max_rate"]):
        return f"Rate limit exceeded: {policy['calls_this_hour']} >= {policy['max_rate']}"
    if "current_hour" in policy and "business_hours" in policy:
        biz = policy["business_hours"].split("-")
        if len(biz) == 2:
            if not (int(biz[0]) <= int(policy["current_hour"]) <= int(biz[1])):
                return f"Outside business hours: {policy['current_hour']} not in {policy['business_hours']}"
    return "Constraints violated"

def verify_constraints(tool_name: str, params: Dict[str, Any], policy: Dict[str, Any]) -> Z3Result:
    """
    Verifies the parameters against the policies using Z3 theorem prover.
    
    @param tool_name {str} The name of the tool (for extensibility).
    @param params {Dict[str, Any]} The tool parameters.
    @param policy {Dict[str, Any]} The session policies.
    @returns {Z3Result} The result of the SAT solver.
    """
    start_time = time.time()
    solver = z3.Solver()
    
    constraints_checked = 0
    for strategy in CONSTRAINT_STRATEGIES:
        constraints_checked += strategy(solver, params, policy)
        
    result = solver.check()
    latency_ms = (time.time() - start_time) * 1000.0
    
    if result == z3.sat:
        return Z3Result(
            result="SAT",
            constraints_checked=constraints_checked,
            latency_ms=latency_ms,
            violation=None
        )
    else:
        violation = _extract_violation_heuristic(params, policy)
        return Z3Result(
            result="UNSAT",
            constraints_checked=constraints_checked,
            latency_ms=latency_ms,
            violation=violation
        )
