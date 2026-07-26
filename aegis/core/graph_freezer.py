"""Execution graph topology freezer."""
import hashlib
import json
from aegis.models.graph import ExecutionGraph

class FrozenError(Exception):
    """Raised when attempting to freeze an already frozen graph."""
    pass

def freeze_graph(graph: ExecutionGraph) -> str:
    """
    Computes the SHA-256 hash of the COMMAND nodes in the graph to freeze its topology.
    Also sets the graph's is_frozen flag to True.
    
    @param graph {ExecutionGraph} The execution graph to freeze.
    @returns {str} The SHA-256 hash of the frozen topology.
    """
    if graph.is_frozen:
        raise FrozenError("Graph is already frozen")
        
    command_nodes = [n for n in graph.nodes if n.type == "COMMAND"]
    command_ids = {n.id for n in command_nodes}
    
    subgraph = {
        "nodes": sorted([n.model_dump() for n in command_nodes], key=lambda x: x["id"]),
        "edges": sorted(
            [e.model_dump(by_alias=True) for e in graph.edges if e.from_node in command_ids or e.to_node in command_ids],
            key=lambda x: (x["from"], x["to"])
        )
    }
    
    serialized = json.dumps(subgraph, sort_keys=True, separators=(',', ':'))
    topology_hash = f"sha256:{hashlib.sha256(serialized.encode('utf-8')).hexdigest()}"
    
    graph.is_frozen = True
    return topology_hash
