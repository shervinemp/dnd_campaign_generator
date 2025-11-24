import networkx as nx
from typing import List, Dict, Any, Optional
from dungeonos.interfaces import KnowledgeGraph

class NetworkXAdapter(KnowledgeGraph):
    """
    Adapter implementation of KnowledgeGraph using NetworkX.
    Pure storage responsibility.
    """

    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def add_node(self, node_id: str, label: str, data: Dict[str, Any]):
        self.graph.add_node(node_id, type=label, data=data)

    def add_edge(self, source_id: str, target_id: str, relation_type: str, data: Dict[str, Any]):
        # data usually contains description or other props
        self.graph.add_edge(source_id, target_id, type=relation_type, **data)

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        if self.graph.has_node(node_id):
            return self.graph.nodes[node_id]
        return None

    def get_neighbors(self, node_id: str) -> List[str]:
        if self.graph.has_node(node_id):
            # For directed graph, neighbors() are successors (outbound).
            # For undirected traversal, we might want both, but let's stick to NX default.
            return list(self.graph.neighbors(node_id))
        return []

    def get_edges(self, source: str, target: str) -> List[Dict[str, Any]]:
        edges_data = []
        if self.graph.has_edge(source, target):
            # get_edge_data returns a dict of key->attr for MultiGraph
            raw_edges = self.graph.get_edge_data(source, target)
            for _, attrs in raw_edges.items():
                edges_data.append(attrs)
        return edges_data

    def get_inbound_edges(self, target_id: str, relation_type: Optional[str] = None) -> List[tuple[str, str, Dict[str, Any]]]:
        results = []
        if self.graph.has_node(target_id):
            for u, v, data in self.graph.in_edges(target_id, data=True):
                if relation_type is None or data.get("type") == relation_type:
                    results.append((u, v, data))
        return results

    def has_node(self, node_id: str) -> bool:
        return self.graph.has_node(node_id)
