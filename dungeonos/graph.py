import networkx as nx
from typing import List, Dict, Any, Optional
from dungeonos.models import LocationNode, NPC, EntityRelationship

class GraphManager:
    """Wrapper around NetworkX to manage the World Knowledge Graph."""

    def __init__(self):
        self.graph = nx.Graph() # Undirected graph for location connections? Or Directed? TSD implies general graph.
        # Locations might be undirected connections, but relationships are directed.
        # It's better to use MultiDiGraph to handle both or just DiGraph.
        self.graph = nx.MultiDiGraph()

    def add_location(self, location: LocationNode):
        """Adds a location node to the graph."""
        self.graph.add_node(location.id, type="LOCATION", data=location.model_dump())
        # We don't add edges here immediately unless we process the list.
        # Usually easier to add nodes first, then edges.

    def add_location_connections(self, location: LocationNode):
        """Adds edges for location connections."""
        for target_id in location.connected_location_ids:
            # Assuming bidirectional for now, but strictly it is directed in the model
            self.graph.add_edge(location.id, target_id, type="PATHWAY")
            # If we want bidirectional movement, we might need to ensure the other node also has it in its list
            # or add the reverse edge here. Pydantic model implies 'connected_location_ids' is what this node connects to.
            # So directed edge is appropriate.

    def add_npc(self, npc: NPC, location_id: str):
        """Adds an NPC node and links it to a location."""
        self.graph.add_node(npc.id, type="NPC", data=npc.model_dump())

        # Link NPC to Location (NPC is AT Location)
        self.graph.add_edge(npc.id, location_id, type="LOCATED_AT")

        # Add relationships
        for rel in npc.relationships:
            self.graph.add_edge(
                npc.id,
                rel.target_entity_id,
                type="RELATIONSHIP",
                relationship_type=rel.relationship_type,
                description=rel.description
            )

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        if self.graph.has_node(node_id):
            return self.graph.nodes[node_id]
        return None

    def get_neighbors(self, node_id: str) -> List[str]:
        if self.graph.has_node(node_id):
            return list(self.graph.neighbors(node_id))
        return []

    def get_relationships(self, entity_id: str) -> List[Dict[str, Any]]:
        """Finds relationships starting from this entity."""
        relationships = []
        if self.graph.has_node(entity_id):
            for _, target, data in self.graph.out_edges(entity_id, data=True):
                if data.get("type") == "RELATIONSHIP":
                    relationships.append({
                        "target": target,
                        "type": data.get("relationship_type"),
                        "description": data.get("description")
                    })
        return relationships

    def get_relevant_logic(self, player_id: str, current_location_id: str):
        """
        Implements the GraphRAG retrieval logic.
        Finds relationships between the player and NPCs at the current location.
        TSD Query: MATCH (p:Player)-[r]-(n:NPC) WHERE n.location = current_location RETURN r
        """
        results = []
        if not self.graph.has_node(player_id):
            return results

        # 1. Find NPCs at the current location
        npcs_at_location = []
        # In our graph, NPC -> LOCATED_AT -> Location.
        # So we look for nodes pointing to current_location_id with type LOCATED_AT.
        # Or look at inbound edges to current_location_id.
        if self.graph.has_node(current_location_id):
            for u, v, data in self.graph.in_edges(current_location_id, data=True):
                if data.get("type") == "LOCATED_AT":
                    # Check if 'u' is an NPC
                    if self.graph.nodes[u].get("type") == "NPC":
                        npcs_at_location.append(u)

        # 2. Check for relationships between Player and these NPCs
        # Relationships can be Player -> NPC or NPC -> Player.
        # Since we use MultiDiGraph, we check both directions or treat it as undirected for this query.

        for npc_id in npcs_at_location:
            # Check Outbound: Player -> NPC
            if self.graph.has_edge(player_id, npc_id):
                # There might be multiple edges
                edges = self.graph.get_edge_data(player_id, npc_id)
                # edges is a dict keyed by key (since MultiGraph)
                for key, data in edges.items():
                    if data.get("type") == "RELATIONSHIP":
                        results.append(f"You have a relationship with {npc_id}: {data.get('relationship_type')} - {data.get('description')}")

            # Check Inbound: NPC -> Player
            if self.graph.has_edge(npc_id, player_id):
                edges = self.graph.get_edge_data(npc_id, player_id)
                for key, data in edges.items():
                     if data.get("type") == "RELATIONSHIP":
                        results.append(f"{npc_id} has a relationship with you: {data.get('relationship_type')} - {data.get('description')}")

        return results

    def add_player(self, player_id: str, location_id: str):
        self.graph.add_node(player_id, type="PLAYER")
        self.graph.add_edge(player_id, location_id, type="LOCATED_AT")
