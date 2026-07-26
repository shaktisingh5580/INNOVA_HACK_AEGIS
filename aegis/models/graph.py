"""
Execution graph models
"""
from pydantic import BaseModel, Field
from typing import List, Literal

class GraphNode(BaseModel):
    id: str
    tool: str
    type: Literal["QUERY", "COMMAND"]
    status: Literal["OPEN", "FROZEN", "EXECUTED", "BLOCKED"]

class GraphEdge(BaseModel):
    from_node: str = Field(..., alias="from")
    to_node: str = Field(..., alias="to")

class ExecutionGraph(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    is_frozen: bool = False
