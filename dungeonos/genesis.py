from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from dungeonos.models import WorldSettings, LocationNode, NPC, EntityRelationship
from dungeonos.interfaces import TextGenerator, KnowledgeGraph, VectorDatabase
from dungeonos.ingestion import IngestionService
from dungeonos.prompts import GenesisPrompts
import uuid

class PipelineStep:
    def __init__(self, name: str):
        self.name = name

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

class IngestStep(PipelineStep):
    def __init__(self, vector_db: VectorDatabase):
        super().__init__("Ingest")
        self.ingestion_service = IngestionService(vector_db)

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        documents = context.get('documents', [])
        if documents:
            print(f"[{self.name}] Ingesting {len(documents)} provided documents...")
            self.ingestion_service.ingest_documents(documents, source_name="genesis_upload")
            context['has_docs'] = True
        return context

class ArchitectStep(PipelineStep):
    def __init__(self, generator: TextGenerator, vector_db: VectorDatabase):
        super().__init__("Architect")
        self.generator = generator
        self.vector_db = vector_db

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Analyzing prompt: {context['user_prompt']}")

        prompt = GenesisPrompts.ARCHITECT_BASE.format(user_prompt=context['user_prompt'])

        if context.get('has_docs'):
            # RAG Augmentation
            print(f"[{self.name}] Retrieving context from ingested docs...")
            # Query for general themes or the prompt itself
            related_docs = self.vector_db.search(context['user_prompt'], k=3, filter_metadata={"source": "genesis_upload"})
            doc_context = "\n".join(related_docs)
            prompt += GenesisPrompts.ARCHITECT_RAG_SUFFIX.format(doc_context=doc_context)

        settings = self.generator.generate_structured(prompt, WorldSettings)
        context['world_settings'] = settings
        return context

class CartographerList(BaseModel):
    locations: List[LocationNode]

class CartographerStep(PipelineStep):
    def __init__(self, generator: TextGenerator):
        super().__init__("Cartographer")
        self.generator = generator

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Generating map based on settings...")
        settings: WorldSettings = context['world_settings']

        prompt = GenesisPrompts.CARTOGRAPHER_PROMPT.format(
            description=settings.description,
            tone=settings.tone_guidelines,
            tech=settings.tech_level
        )

        try:
            result = self.generator.generate_structured(prompt, CartographerList)
            context['locations'] = result.locations
        except Exception as e:
            print(f"[{self.name}] Error in generation: {e}")
            context['locations'] = []

        if not context['locations']:
             print(f"[{self.name}] Warning: No locations generated. Using fallback.")
             # Dynamic Fallback based on description (Mock-ish logic for now)
             name = "The Void"
             desc = "A gray, misty expanse where new worlds begin."

             if "forest" in settings.description.lower():
                 name = "Misty Clearing"
                 desc = "A quiet clearing surrounded by ancient trees."
             elif "city" in settings.description.lower() or "urban" in settings.description.lower():
                 name = "Dark Alley"
                 desc = "A rain-slicked alleyway smelling of ozone."

             fallback = LocationNode(
                 id="loc_origin", name=name, biome_type="Fallback",
                 sensory_description=desc,
                 connected_location_ids=[], hidden_secrets=[]
             )
             context['locations'] = [fallback]

        return context

class NPCList(BaseModel):
    npcs: List[NPC]

class SociologistStep(PipelineStep):
    def __init__(self, generator: TextGenerator):
        super().__init__("Sociologist")
        self.generator = generator

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Populating world with NPCs...")
        locations: List[LocationNode] = context.get('locations', [])

        # If locations is somehow empty (should be caught by CartographerStep but for safety), default to "Unknown"
        location_names = ", ".join([l.name for l in locations]) if locations else "Unknown Lands"
        settings: WorldSettings = context['world_settings']

        prompt = GenesisPrompts.SOCIOLOGIST_PROMPT.format(
            description=settings.description,
            location_names=location_names
        )

        try:
            result = self.generator.generate_structured(prompt, NPCList)
            context['npcs'] = result.npcs
        except Exception as e:
             print(f"[{self.name}] Error generating NPCs: {e}")
             context['npcs'] = []

        return context

class ValidatorStep(PipelineStep):
    def __init__(self):
        super().__init__("Validator")

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        print(f"[{self.name}] Validating logic consistency...")
        locations = context.get('locations', [])

        # Double check fallback (in case Cartographer completely failed without triggering its own fallback)
        if not locations:
            print("  [Error] No locations generated. Injecting Emergency Node.")
            fallback = LocationNode(
                 id="loc_emergency", name="Emergency Shelter", biome_type="Bunker",
                 sensory_description="Safety lights blink in the dark.",
                 connected_location_ids=[], hidden_secrets=[]
             )
            locations.append(fallback)
            context['locations'] = locations

        # Check connectivity
        for loc in locations:
            # Filter out invalid connections
            valid_targets = [target for target in loc.connected_location_ids if any(l.id == target for l in locations)]
            if len(valid_targets) != len(loc.connected_location_ids):
                 print(f"  [Fixing] Location {loc.id} had invalid connections. Pruning.")
                 loc.connected_location_ids = valid_targets

        # Ensure at least one connection per node (Graph Connectivity)
        # Simple fix: connect isolated nodes to the first node
        if locations:
             hub_id = locations[0].id
             for loc in locations[1:]:
                 if not loc.connected_location_ids and loc.id != hub_id:
                     print(f"  [Fixing] Connecting isolated node {loc.id} to Hub {hub_id}")
                     loc.connected_location_ids.append(hub_id)
                     # Bidirectional
                     locations[0].connected_location_ids.append(loc.id)

        print("  [Success] World logic validated and patched.")
        return context

class GenesisEngine:
    """
    Module 1: The Genesis Engine (Pipeline)
    """

    def __init__(self, generator: TextGenerator, graph: KnowledgeGraph, vector_db: VectorDatabase):
        self.generator = generator
        self.graph = graph
        self.vector_db = vector_db

        self.pipeline: List[PipelineStep] = [
            IngestStep(vector_db),
            ArchitectStep(generator, vector_db),
            CartographerStep(generator),
            SociologistStep(generator),
            ValidatorStep()
        ]

    def run(self, user_prompt: str, documents: List[str] = None) -> WorldSettings:
        context = {
            "user_prompt": user_prompt,
            "documents": documents or []
        }

        for step in self.pipeline:
            context = step.execute(context)

        self._commit_to_graph(context)
        return context.get('world_settings')

    def _commit_to_graph(self, context: Dict[str, Any]):
        print("[Genesis] Committing generated world to Knowledge Graph...")
        locations = context.get('locations', [])
        npcs = context.get('npcs', [])

        # We need to manually add helper methods since we are using raw KnowledgeGraph interface
        # or we cast it to NetworkXAdapter if we knew, but that violates DIP.
        # Alternatively, we just add nodes/edges using the interface primitives.

        for loc in locations:
            self.graph.add_node(loc.id, "LOCATION", loc.model_dump())
            # Connections
            for target in loc.connected_location_ids:
                self.graph.add_edge(loc.id, target, "PATHWAY", {})

        for npc in npcs:
            loc_id = locations[0].id if locations else "unknown"
            self.graph.add_node(npc.id, "NPC", npc.model_dump())
            self.graph.add_edge(npc.id, loc_id, "LOCATED_AT", {})

            for rel in npc.relationships:
                 self.graph.add_edge(npc.id, rel.target_entity_id, "RELATIONSHIP", {
                     "relationship_type": rel.relationship_type,
                     "description": rel.description
                 })
