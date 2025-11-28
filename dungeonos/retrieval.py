from typing import List, Optional
from dungeonos.interfaces import KnowledgeGraph, VectorDatabase

class ContextAssembler:
    """
    Domain Service: Responsible for assembling the 'Context Window' for the LLM.
    Aggregates data from Knowledge Graph (GraphRAG), Vector Store, and current State.
    """

    def __init__(self, graph: KnowledgeGraph, vector_store: VectorDatabase):
        self.graph = graph
        self.vector_store = vector_store

    def build_context(self, player_id: str, location_id: str, query: str) -> str:
        # 1. Vector Search (Semantic)
        vector_docs = self.vector_store.search(query)

        # 1b. Retrieve Recent History/Summaries (Memory)
        # We explicitly look for session summaries to maintain long-term consistency
        recent_memories = self.vector_store.search(
            query="previous events summary",
            k=2,
            filter_metadata={"source": "session_summary"}
        )

        # 2. Graph Retrieval (Structural/Logical)
        location_desc = self._get_location_description(location_id)
        neighbors = self.graph.get_neighbors(location_id)
        relationships = self._get_logic_relationships(player_id, location_id)

        # 2b. Item Retrieval (Object Permanence)
        # Check for items at the location (Graph traversal)
        items_at_location = self._get_items_at_location(location_id)

        # 3. Assemble
        return (
            f"--- CONTEXT ---\n"
            f"Current Location: {location_desc}\n"
            f"Nearby Nodes: {neighbors}\n"
            f"Items Here: {items_at_location}\n"
            f"Relevant Relationships: {relationships}\n"
            f"Lore/Memories: {vector_docs}\n"
            f"Recent History: {recent_memories}\n"
            f"-----------------"
        )

    def _get_items_at_location(self, location_id: str) -> List[str]:
        items = []
        inbound = self.graph.get_inbound_edges(location_id, relation_type="LOCATED_AT")
        for source, _, _ in inbound:
            node_data = self.graph.get_node(source)
            if node_data and node_data.get("type") == "ITEM":
                items.append(f"{node_data.get('data', {}).get('name', source)}")
        return items

    def _get_location_description(self, location_id: str) -> str:
        node = self.graph.get_node(location_id)
        if node and node.get("type") == "LOCATION":
            return node.get("data", {}).get("sensory_description", "Unknown")
        return "Unknown Location"

    def _get_logic_relationships(self, player_id: str, location_id: str) -> List[str]:
        """
        GraphRAG Logic: Query relationships between Player and NPCs at current location.
        """
        results = []
        if not self.graph.has_node(player_id):
            return results

        # 1. Find NPCs at location (Inbound LOCATED_AT edges)
        npcs_at_location = []
        inbound = self.graph.get_inbound_edges(location_id, relation_type="LOCATED_AT")
        for source, _, data in inbound:
            node_data = self.graph.get_node(source)
            if node_data and node_data.get("type") == "NPC":
                npcs_at_location.append(source)

        # 2. Check relationships
        for npc_id in npcs_at_location:
            # Outbound (Player -> NPC)
            out_edges = self.graph.get_edges(player_id, npc_id)
            for edge in out_edges:
                if edge.get("type") == "RELATIONSHIP":
                    results.append(f"You -> {npc_id}: {edge.get('relationship_type')} ({edge.get('description')})")

            # Inbound (NPC -> Player)
            in_edges = self.graph.get_edges(npc_id, player_id)
            for edge in in_edges:
                if edge.get("type") == "RELATIONSHIP":
                    results.append(f"{npc_id} -> You: {edge.get('relationship_type')} ({edge.get('description')})")

        return results
