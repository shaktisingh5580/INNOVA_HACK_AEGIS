"""Tests for graph freezer."""
import pytest
from aegis.core.graph_builder import build_execution_graph
from aegis.core.graph_freezer import freeze_graph, FrozenError
from aegis.models.manifest import ToolDeclaration

def test_freeze_graph():
    tools = [
        ToolDeclaration(name="read_file", type="QUERY", description="read", parameters_schema={}, rate_limit=10, irreversible=False),
        ToolDeclaration(name="write_file", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    graph = build_execution_graph(tools)
    hash_val = freeze_graph(graph)
    assert hash_val.startswith("sha256:")
    assert graph.is_frozen is True

def test_freeze_graph_double_freeze():
    tools = [
        ToolDeclaration(name="write_file", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    graph = build_execution_graph(tools)
    freeze_graph(graph)
    with pytest.raises(FrozenError, match="Graph is already frozen"):
        freeze_graph(graph)

def test_freeze_graph_query_change_doesnt_affect_hash():
    tools1 = [
        ToolDeclaration(name="read_file", type="QUERY", description="read", parameters_schema={}, rate_limit=10, irreversible=False),
        ToolDeclaration(name="write_file", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    hash1 = freeze_graph(build_execution_graph(tools1))
    
    tools2 = [
        ToolDeclaration(name="read_file2", type="QUERY", description="read", parameters_schema={}, rate_limit=10, irreversible=False),
        ToolDeclaration(name="write_file", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    hash2 = freeze_graph(build_execution_graph(tools2))
    assert hash1 == hash2

def test_freeze_graph_command_change_affects_hash():
    tools1 = [
        ToolDeclaration(name="write_file1", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    hash1 = freeze_graph(build_execution_graph(tools1))
    
    tools2 = [
        ToolDeclaration(name="write_file2", type="COMMAND", description="write", parameters_schema={}, rate_limit=10, irreversible=True)
    ]
    hash2 = freeze_graph(build_execution_graph(tools2))
    assert hash1 != hash2
