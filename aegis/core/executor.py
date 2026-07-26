"""Executor module (mocked for hackathon)."""
from typing import Dict, Any, Callable, Optional
from pydantic import BaseModel

class ExecutionResult(BaseModel):
    success: bool
    output: Any
    error: Optional[str] = None

# Mock tool registry with defaults for demo
_TOOL_REGISTRY: Dict[str, Callable] = {
    "read_pdf": lambda **kwargs: {"status": "read_complete", "content": "Q3 Financial Report..."},
    "extract_summary": lambda **kwargs: {"status": "summary_extracted", "text": "Q3 Revenue up 15%"},
    "send_email": lambda **kwargs: {"status": "sent", "to": kwargs.get("to", "executives@corp.com")},
    "transfer_funds": lambda **kwargs: {"status": "transferred", "amount": kwargs.get("amount", 0)},
    "query_db": lambda **kwargs: {"status": "executed", "query": kwargs.get("sql", "")}
}

def register_tool(name: str, func: Callable):
    """Registers a tool function."""
    _TOOL_REGISTRY[name] = func

def execute_tool(tool_name: str, params: Dict[str, Any]) -> ExecutionResult:
    """Executes a registered tool with given params."""
    if tool_name not in _TOOL_REGISTRY:
        return ExecutionResult(success=False, output=None, error=f"Tool {tool_name} not found in registry")
        
    try:
        res = _TOOL_REGISTRY[tool_name](**params)
        return ExecutionResult(success=True, output=res)
    except Exception as e:
        return ExecutionResult(success=False, output=None, error=str(e))

def clear_registry():
    """Clears the tool registry (useful for testing)."""
    _TOOL_REGISTRY.clear()
