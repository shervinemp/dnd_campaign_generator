import pytest
from dungeonos.models import WorldSettings, LocationNode, NPC
from dungeonos.graph import GraphManager
from dungeonos.state import StateManager, WorldState
from dungeonos.runtime import DMRuntime
from dungeonos.llm import MockLLM
from dungeonos.vector import VectorStoreManager

def test_models():
    loc = LocationNode(
        id="1", name="Test", biome_type="Urban", sensory_description="Test",
        connected_location_ids=[], hidden_secrets=[]
    )
    assert loc.id == "1"

def test_graph_manager():
    gm = GraphManager()
    loc = LocationNode(
        id="loc1", name="TestLoc", biome_type="Urban", sensory_description="Desc",
        connected_location_ids=["loc2"], hidden_secrets=[]
    )
    gm.add_location(loc)
    node = gm.get_node("loc1")
    assert node is not None
    assert node['data']['name'] == "TestLoc"

def test_state_manager():
    ws = WorldState(global_flags={}, chaos_level=0, current_date="2023")
    sm = StateManager(ws)
    sm.register_player("p1", {"HP": 10}, [])

    hp = sm.update_player_hp("p1", -5)
    assert hp == 5
    assert sm.get_player_state("p1")["hp"] == 5

def test_intent_classification():
    # Intent classification is now handled by the LLM, not the Runtime directly.
    # We should test the LLM's classification logic.

    llm = MockLLM()

    assert llm.determine_intent("I attack the goblin") == "MECHANICAL"
    assert llm.determine_intent("What do I see?") == "NARRATIVE"
    assert llm.determine_intent("Who is the king?") == "META"
