"""Execution graph builder."""
from typing import List
from aegis.models.graph import ExecutionGraph, GraphNode, GraphEdge
from aegis.models.manifest import ToolDeclaration

def build_execution_graph(tools: List[ToolDeclaration]) -> ExecutionGraph:
    """
    Builds a directed acyclic graph (DAG) from a list of tool declarations.
    
    @param tools {List[ToolDeclaration]} The tools to include in the graph.
    @returns {ExecutionGraph} The constructed execution graph.
    """
    if not tools:
        raise ValueError("Cannot build graph without tools")
        
    nodes: List[GraphNode] = []
    edges: List[GraphEdge] = []
    seen_names = set()
    
    for idx, tool in enumerate(tools):
        if tool.name in seen_names:
            raise ValueError(f"Duplicate tool name: {tool.name}")
        seen_names.add(tool.name)
        
        status = "OPEN" if tool.type == "QUERY" else "FROZEN"
        node = GraphNode(
            id=f"n{idx+1}",
            tool=tool.name,
            type=tool.type,
            status=status
        )
        nodes.append(node)
        
        if idx > 0:
            edges.append(GraphEdge(**{"from": f"n{idx}", "to": f"n{idx+1}"}))
            
    return ExecutionGraph(nodes=nodes, edges=edges, is_frozen=False)
