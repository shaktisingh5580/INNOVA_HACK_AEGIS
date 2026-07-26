"""Risk Scorer module."""
from typing import List

def compute_risk_score(
    vulnerability_flags: List[str],
    data_delta: float,
    tool_sensitivity: float,
    intent_anomaly: float
) -> float:
    """
    Computes a deterministic risk score.
    Formula: R = min(1.0, w1*V + w2*D_D + w3*S_tool + w4*I_flag)
    """
    w1, w2, w3, w4 = 0.40, 0.20, 0.20, 0.20
    
    # Simple heuristic for Vulnerability score (V)
    V = 0.0
    if "PROMPT_INJECTION" in vulnerability_flags or "SEMANTIC_REJECT" in vulnerability_flags:
        V = 1.0
    elif len(vulnerability_flags) > 0:
        V = 0.5
        
    R = w1 * V + w2 * data_delta + w3 * tool_sensitivity + w4 * intent_anomaly
    
    return min(1.0, max(0.0, R))
