from dungeonos.models import PlayerCharacter, LocationNode
from dungeonos.llm import LLMInterface
from dungeonos.graph import GraphManager
from typing import List

class SoulForge:
    """
    Module 2: The Soul Forge (Entangled Builder)
    Creates characters that feel native to the generated world.
    """

    def __init__(self, llm: LLMInterface, graph_manager: GraphManager):
        self.llm = llm
        self.graph_manager = graph_manager

    def create_character(self, user_answers: List[str]) -> PlayerCharacter:
        """
        Synthesizes a PlayerCharacter based on user answers and world context.
        """
        # 1. Context Injection: Query Neo4j/Graph for conflicts/locations
        # We'd fetch available locations to anchor the player.
        # For now, we assume the graph has data.

        # 2. Synthesis via LLM
        # In a real scenario: prompt = f"User said {user_answers}. Available locs: {locs}. Create char."
        # pc = self.llm.generate_structured(prompt, PlayerCharacter)

        # Mocking the result to ensure it links to our existing mock world data
        # We need a valid location ID from the Genesis run (loc_central, loc_slums, loc_corpo)

        pc = PlayerCharacter(
            name="Cipher",
            class_type="Netrunner",
            origin_location_id="loc_slums", # Matches genesis mock
            enemy_faction_id="Corp_X",
            inventory=["Deck", "Stun Gun"],
            stats={"HP": 10, "INT": 16}
        )

        # 3. Validation
        node = self.graph_manager.get_node(pc.origin_location_id)
        if not node:
            raise ValueError(f"Generated Origin ID {pc.origin_location_id} does not exist in graph.")

        # 4. Entanglement: Create relationship to an existing NPC
        # TSD Requirement: "The character must have at least one pre-existing relationship (Edge) to an NPC in the graph."

        # In a real system, the LLM would decide this based on the generated backstory.
        # Here we mock it by finding an NPC in the starting location.
        npcs_at_loc = []
        # Find NPCs at the location
        for n_id in self.graph_manager.get_neighbors(pc.origin_location_id):
            node_data = self.graph_manager.get_node(n_id)
            if node_data and node_data.get("type") == "NPC":
                npcs_at_loc.append(n_id)

        if not npcs_at_loc:
             # If no NPC at location, pick any NPC from graph for the relationship
             all_nodes = list(self.graph_manager.graph.nodes(data=True))
             npcs_at_loc = [nid for nid, data in all_nodes if data.get("type") == "NPC"]

        if npcs_at_loc:
            target_npc_id = npcs_at_loc[0]
            # Add relationship edge to graph.
            # We check if player node exists, if not, we add it.
            # Note: The ID should match what will be used in runtime (pc.name).
            # This is a bit tight coupling, but necessary for the graph consistency.
            if not self.graph_manager.graph.has_node(pc.name):
                 self.graph_manager.add_player(pc.name, pc.origin_location_id)

            # Now add the entangled relationship
            self.graph_manager.graph.add_edge(
                pc.name,
                target_npc_id,
                type="RELATIONSHIP",
                relationship_type="ENEMY", # Mocking an enemy relationship
                description="Stole his cyber-deck."
            )
            print(f"SoulForge: Entangled {pc.name} with {target_npc_id} (ENEMY)")

        return pc

    def entangle_player(self, player_id: str):
        """
        Creates the mandatory relationship edge in the graph for the player.
        """
        # Find an NPC to relate to (Mock logic)
        # In real app, LLM decides "Brother of X".
        all_nodes = list(self.graph_manager.graph.nodes(data=True))
        npcs = [nid for nid, data in all_nodes if data.get("type") == "NPC"]

        if npcs:
            target_npc = npcs[0]
            # Add edge
            self.graph_manager.graph.add_edge(
                player_id,
                target_npc,
                type="RELATIONSHIP",
                relationship_type="ENEMY",
                description="Stole his bike."
            )
            print(f"SoulForge: Entangled {player_id} with {target_npc} (ENEMY)")
