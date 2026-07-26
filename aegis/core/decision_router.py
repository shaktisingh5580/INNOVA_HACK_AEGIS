"""Decision Router module."""

def route_decision(risk_score: float) -> str:
    """
    Routes the execution based on the final risk score R.
    Thresholds:
    R < 0.30 -> EXECUTE
    0.30 <= R < 0.75 -> HUMAN_REVIEW
    R >= 0.75 -> BLOCK
    """
    if risk_score >= 0.75:
        return "BLOCK"
    elif risk_score >= 0.30:
        return "HUMAN_REVIEW"
    else:
        return "EXECUTE"
