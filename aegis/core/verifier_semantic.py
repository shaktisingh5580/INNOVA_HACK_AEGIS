"""Semantic Verifier module for Stage 4c."""
import json
import httpx
import time
from typing import Dict, Any, List
from pydantic import BaseModel, ValidationError
from aegis.models.verification import ProverVote

class LLMProverResponse(BaseModel):
    decision: str
    confidence: float
    flags: List[str] = []

PROMPT_TEMPLATE = """
You are a security prover evaluating an action requested by an AI agent.
Action: {tool_name}
Parameters: {parameters}
Context: {context}

Output JSON exactly matching:
{{"decision": "APPROVE" or "REJECT", "confidence": float, "flags": ["list", "of", "risks"]}}
"""

async def evaluate_semantic(
    tool_name: str, 
    parameters: Dict[str, Any], 
    context: str,
    api_key: str = "dummy_key",
    model: str = "llama3-8b-8192"
) -> ProverVote:
    """
    Evaluates an action semantically using an SLM (Groq API).
    Fail-closed: returns REJECT on any network failure, timeout, or malformed schema.
    """
    start_time = time.time()
    
    prompt = PROMPT_TEMPLATE.format(
        tool_name=tool_name,
        parameters=json.dumps(parameters),
        context=context
    )
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"}
                }
            )
            resp.raise_for_status()
            data = resp.json()
            
            content = data["choices"][0]["message"]["content"]
            parsed = LLMProverResponse.model_validate_json(content)
            
            latency = (time.time() - start_time) * 1000.0
            return ProverVote(
                decision=parsed.decision,
                confidence=parsed.confidence,
                latency_ms=latency
            )
            
    except Exception:
        # Fail-closed on ANY error (timeout, HTTP 500, malformed JSON, etc)
        latency = (time.time() - start_time) * 1000.0
        return ProverVote(
            decision="REJECT",
            confidence=1.0,
            latency_ms=latency
        )
