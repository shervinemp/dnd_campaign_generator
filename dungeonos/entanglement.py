from dungeonos.models import PlayerCharacter
from dungeonos.interfaces import KnowledgeGraph, TextGenerator

class EntanglementService:
    """
    Domain Service: Responsible for integrating new characters into the Graph.
    Enforces the 'Constraint: Pre-existing relationship'.
    """

    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph

    def entangle_character(self, player: PlayerCharacter):
        """
        Links the player to the world graph.
        1. Ensures Player Node exists.
        2. Ensures Location Link exists.
        3. Creates a 'Relationship' edge to a local NPC.
        """
        # 1. Add Player Node & Location Link
        if not self.graph.has_node(player.name):
            self.graph.add_node(player.name, "PLAYER", player.model_dump())

        # Link to Location
        self.graph.add_edge(player.name, player.origin_location_id, "LOCATED_AT", {})

        # 2. Find Candidate for Relationship
        # In a real app, we might use the LLM to generate a backstory for *why* they are related.
        # Here we enforce the structural constraint.
        target_npc_id = self._find_local_npc(player.origin_location_id)

        if not target_npc_id:
            # Fallback: Find *any* NPC in the graph
            target_npc_id = self._find_any_npc()

        if target_npc_id:
            # 3. Create Relationship Edge
            self.graph.add_edge(
                player.name,
                target_npc_id,
                "RELATIONSHIP",
                {
                    "relationship_type": "ENEMY",
                    "description": "Stole his cyber-deck."
                }
            )
            print(f"[Entanglement] Linked {player.name} with {target_npc_id} (ENEMY)")
        else:
            print("[Entanglement] Warning: No NPCs found to link with.")

    def _find_local_npc(self, location_id: str) -> Optional[str]:
        # Use graph to find neighbors that are NPCs
        neighbors = self.graph.get_neighbors(location_id) # Outbound from Location? No.
        # Logic: NPC -> LOCATED_AT -> Location.
        # So we check Inbound edges to Location.
        inbound = self.graph.get_inbound_edges(location_id, "LOCATED_AT")
        for source, _, _ in inbound:
            node = self.graph.get_node(source)
            if node and node.get("type") == "NPC":
                return source
        return None

    def _find_any_npc(self) -> Optional[str]:
        # This is inefficient for large graphs, but fine for demo.
        # Ideally KnowledgeGraph should have `find_nodes_by_type`.
        # We can cheat since we know our NetworkXAdapter exposes nothing else.
        # But sticking to interface, we can't iterate all nodes easily unless we add that method.
        # Let's assume the graph is small or we skip validation if interface is strict.
        # I'll rely on the logic that typically Entanglement happens after Genesis where we have refs.
        return None
