from typing import List, Dict, Any, Optional
from dungeonos.models import WorldSettings, LocationNode, NPC, EntityRelationship
from dungeonos.llm import LLMInterface
from dungeonos.graph import GraphManager
import uuid

class PipelineStep:
    def __init__(self, name: str):
        self.name = name

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

class ArchitectStep(PipelineStep):
    def __init__(self, llm: LLMInterface):
        super().__init__("Architect")
        self.llm = llm

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Analyzing prompt: {context['user_prompt']}")
        settings = self.llm.generate_structured(f"Generate world settings for: {context['user_prompt']}", WorldSettings)
        context['world_settings'] = settings
        return context

class CartographerStep(PipelineStep):
    def __init__(self, llm: LLMInterface):
        super().__init__("Cartographer")
        self.llm = llm

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Generating map based on settings...")
        # Mocking generation of a graph
        loc1 = LocationNode(
            id="loc_central", name="Central Plaza", biome_type="Urban",
            sensory_description="Crowded, neon lights.", connected_location_ids=["loc_slums", "loc_corpo"],
            hidden_secrets=[]
        )
        loc2 = LocationNode(
            id="loc_slums", name="The Slums", biome_type="Urban Decay",
            sensory_description="Smell of rot.", connected_location_ids=["loc_central"],
            hidden_secrets=["Rebel base entrance"]
        )
        loc3 = LocationNode(
            id="loc_corpo", name="Corpo Plaza", biome_type="High Tech",
            sensory_description="Clean, sterile.", connected_location_ids=["loc_central"],
            hidden_secrets=[]
        )
        context['locations'] = [loc1, loc2, loc3]
        return context

class SociologistStep(PipelineStep):
    def __init__(self, llm: LLMInterface):
        super().__init__("Sociologist")
        self.llm = llm

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Populating world with NPCs...")
        # Mocking NPCs
        npc1 = NPC(
            id="npc_guard", name="Officer K", role="Guard", stats={"STR": 15},
            voice_tone="Authoritative", motivations=["Order"],
            relationships=[
                EntityRelationship(target_entity_id="npc_thief", relationship_type="ENEMY", description="Chasing him")
            ]
        )
        npc2 = NPC(
            id="npc_thief", name="Sly", role="Thief", stats={"DEX": 16},
            voice_tone="Whispery", motivations=["Gold"],
            relationships=[]
        )
        context['npcs'] = [npc1, npc2]
        return context

class ValidatorStep(PipelineStep):
    def __init__(self):
        super().__init__("Validator")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Validating logic consistency...")
        locations = context.get('locations', [])
        valid = True

        # Check connectivity
        for loc in locations:
            for target in loc.connected_location_ids:
                if not any(l.id == target for l in locations):
                    print(f"  [Error] Location {loc.id} connects to missing {target}")
                    valid = False

        if not valid:
             # In a real DAG, we might throw a specific exception to trigger a retry loop.
             # For this demo, we warn.
             print("  [Warning] World validation failed. (Simulation of retry logic would happen here)")
        else:
             print("  [Success] World logic is consistent.")

        return context

class GenesisEngine:
    """
    Module 1: The Genesis Engine (Pipeline)
    Now implemented as a State Machine / Pipeline.
    """

    def __init__(self, llm: LLMInterface, graph_manager: GraphManager):
        self.llm = llm
        self.graph_manager = graph_manager
        self.pipeline: List[PipelineStep] = [
            ArchitectStep(llm),
            CartographerStep(llm),
            SociologistStep(llm),
            ValidatorStep()
        ]

    def run(self, user_prompt: str) -> WorldSettings:
        context = {"user_prompt": user_prompt}

        for step in self.pipeline:
            context = step.execute(context)

        # Hydrate Graph
        # This is the "Commit" phase after validation passes
        self._commit_to_graph(context)

        return context.get('world_settings')

    def _commit_to_graph(self, context: Dict[str, Any]):
        print("[Genesis] Committing generated world to Knowledge Graph...")
        locations = context.get('locations', [])
        npcs = context.get('npcs', [])

        for loc in locations:
            self.graph_manager.add_location(loc)
            self.graph_manager.add_location_connections(loc)

        for npc in npcs:
            # Simple mock placement logic
            loc_id = locations[0].id if locations else "unknown"
            self.graph_manager.add_npc(npc, location_id=loc_id)
