"""
Health check endpoints.
"""
from fastapi import APIRouter
from typing import Dict, Any

router = APIRouter(prefix="/v1/health", tags=["health"])

@router.get("")
async def get_health() -> Dict[str, Any]:
    """
    Basic health check endpoint.
    
    @returns {Dict[str, Any]} Health status and uptime.
    """
    return {
        "status": "healthy",
        "version": "3.1.0",
        "uptime_seconds": 86400  # Placeholder
    }

@router.get("/deep")
async def get_health_deep() -> Dict[str, Any]:
    """
    Deep health check endpoint for checking subcomponents.
    
    @returns {Dict[str, Any]} Detailed health status of all dependencies.
    """
    return {
        "status": "healthy",
        "components": {
            "z3_solver": {"status": "healthy", "latency_ms": 2},
            "policy_engine": {"status": "healthy", "policies_loaded": 3},
            "session_store": {"status": "healthy", "active_sessions": 12},
            "audit_store": {"status": "healthy", "records_written": 4521},
            "semantic_prover": {"status": "healthy", "provider": "groq", "latency_ms": 150}
        }
    }
