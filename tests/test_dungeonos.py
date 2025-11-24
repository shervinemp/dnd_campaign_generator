import pytest
from dungeonos.models import WorldSettings, LocationNode, NPC
from dungeonos.graph import NetworkXAdapter
from dungeonos.state import InMemoryStateAdapter, WorldState
from dungeonos.llm import MockLLMAdapter
from dungeonos.vector import VectorStoreManager

def test_models():
    loc = LocationNode(
        id="1", name="Test", biome_type="Urban", sensory_description="Test",
        connected_location_ids=[], hidden_secrets=[]
    )
    assert loc.id == "1"

def test_graph_adapter():
    # Use the specific adapter implementation
    gm = NetworkXAdapter()

    # Use interface method
    data = {"name": "TestLoc", "sensory_description": "Desc"}
    gm.add_node("loc1", "LOCATION", data)

    node = gm.get_node("loc1")
    assert node is not None
    assert node['data']['name'] == "TestLoc"

def test_state_adapter():
    ws = WorldState(global_flags={}, chaos_level=0, current_date="2023")
    sm = InMemoryStateAdapter(ws)
    sm.register_player("p1", {"HP": 10}, [])

    hp = sm.update_player_hp("p1", -5)
    assert hp == 5
    assert sm.get_player_state("p1")["hp"] == 5

def test_intent_classification():
    llm = MockLLMAdapter()

    assert llm.determine_intent("I attack the goblin") == "MECHANICAL"
    assert llm.determine_intent("What do I see?") == "NARRATIVE"
    assert llm.determine_intent("Who is the king?") == "META"
