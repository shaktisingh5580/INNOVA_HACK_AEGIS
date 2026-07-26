"""Tests for graph builder."""
import pytest
from aegis.core.graph_builder import build_execution_graph
from aegis.models.manifest import ToolDeclaration

def test_build_execution_graph():
    tools = [
        ToolDeclaration(name="read_file", type="QUERY", description="read", parameters_schema={}, rate_limit=10, irreversible=False),
        ToolDeclaration(name="write_file", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    graph = build_execution_graph(tools)
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1
    
    assert graph.nodes[0].status == "OPEN"
    assert graph.nodes[1].status == "FROZEN"
    assert graph.nodes[0].tool == "read_file"
    assert graph.nodes[1].tool == "write_file"
    
def test_build_graph_no_tools():
    with pytest.raises(ValueError, match="Cannot build graph without tools"):
        build_execution_graph([])
        
def test_build_graph_duplicate_tools():
    tools = [
        ToolDeclaration(name="read_file", type="QUERY", description="read", parameters_schema={}, rate_limit=10, irreversible=False),
        ToolDeclaration(name="read_file", type="QUERY", description="read2", parameters_schema={}, rate_limit=10, irreversible=False)
    ]
    with pytest.raises(ValueError, match="Duplicate tool name: read_file"):
        build_execution_graph(tools)
