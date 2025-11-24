import pytest
from dungeonos.genesis import GenesisEngine
from dungeonos.runtime import DMRuntime
from dungeonos.llm import MockLLMAdapter
from dungeonos.vector import VectorStoreManager
from dungeonos.graph import NetworkXAdapter
from dungeonos.state import InMemoryStateAdapter, WorldState
from dungeonos.models import PlayerCharacter, WorldSettings
from dungeonos.rules import AdjudicationEngine
from dungeonos.ingestion import IngestionService
from typing import Type
from pydantic import BaseModel

class ErrorMockLLM(MockLLMAdapter):
    """Simulates failures in LLM generation."""

    def generate_structured(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        if "CartographerList" in str(response_model):
            # Simulate failure to generate locations
            raise ValueError("Context window exceeded")
        return super().generate_structured(prompt, response_model)

def test_ingestion_edge_cases():
    vector_db = VectorStoreManager()
    service = IngestionService(vector_db)

    # Empty list
    service.ingest_documents([])
    assert len(vector_db.documents) == 0

    # Empty strings
    service.ingest_documents(["", "   ", "Valid"])
    assert len(vector_db.documents) == 1
    assert "Valid" in vector_db.documents[0].text

def test_genesis_fallback():
    # Test that fallback works when generation fails
    generator = ErrorMockLLM()
    graph = NetworkXAdapter()
    vector_db = VectorStoreManager()

    genesis = GenesisEngine(generator, graph, vector_db)

    print("\n--- Running Genesis Fallback Test ---")
    settings = genesis.run("Test Prompt")

    # Check if fallback location was created
    nodes = []
    # Currently NetworkXAdapter doesn't expose list_nodes easily but we can try getting the fallback id
    # Genesis logic commits to graph.

    # We can inspect the graph internal storage if we are using the adapter or check logic
    # NetworkXAdapter uses nx.Graph but stores it where?
    # Let's check graph.py content later if needed, but for now we trust the Genesis run returns settings
    # and we can check if it didn't crash.

    assert settings is not None

    # We can also check if the graph has the fallback node
    # The default fallback ID in Genesis is "loc_origin" or "loc_emergency" depending on where it failed.
    # ErrorMockLLM fails Cartographer, so "loc_origin" should be there.

    node = graph.get_node("loc_origin")
    # If Cartographer fails, it returns [fallback].
    # Then Sociologist runs.
    # Then Validator runs.
    assert node is not None
    assert node['data']['name'] == "The Void"

def test_runtime_empty_input():
    generator = MockLLMAdapter()
    graph = NetworkXAdapter()
    vector_db = VectorStoreManager()
    state_repo = InMemoryStateAdapter(WorldState(global_flags={}, chaos_level=0, current_date="2024"))

    # Setup graph manually
    graph.add_node("loc_1", "LOCATION", {"name": "Test", "sensory_description": "Desc"})

    from dungeonos.retrieval import ContextAssembler
    context_assembler = ContextAssembler(graph, vector_db)
    rule_engine = AdjudicationEngine(generator)
    runtime = DMRuntime(generator, state_repo, vector_db, context_assembler, rule_engine)

    player = PlayerCharacter(name="P1", class_type="F", origin_location_id="loc_1", enemy_faction_id="E", inventory=[], stats={})
    runtime.initialize_session(player)

    response = runtime.game_loop_step("")
    # It now returns narration for ambient scene
    assert "NARRATION" in response

    response = runtime.game_loop_step("   ")
    assert "NARRATION" in response
