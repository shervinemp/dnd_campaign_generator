from dungeonos.llm import MockLLMAdapter
from dungeonos.graph import NetworkXAdapter
from dungeonos.state import InMemoryStateAdapter, WorldState
from dungeonos.vector import VectorStoreManager

from dungeonos.genesis import GenesisEngine
from dungeonos.soul_forge import SoulForge
from dungeonos.runtime import DMRuntime

from dungeonos.retrieval import ContextAssembler
from dungeonos.rules import AdjudicationEngine
from dungeonos.entanglement import EntanglementService

def main():
    print("Initializing DungeonOS with Specialized Services...")

    # 1. Setup Adapters (Infrastructure Layer)
    llm_adapter = MockLLMAdapter() # Implements TextGenerator and ReasoningEngine
    graph_adapter = NetworkXAdapter() # Implements KnowledgeGraph

    initial_state = WorldState(
        global_flags={"king_dead": False},
        chaos_level=10,
        current_date="2099-01-01"
    )
    state_adapter = InMemoryStateAdapter(initial_state) # Implements StateRepository
    vector_adapter = VectorStoreManager() # Implements VectorDatabase

    # 2. Setup Domain Services (Application Layer)
    context_service = ContextAssembler(graph_adapter, vector_adapter)
    rule_engine = AdjudicationEngine(llm_adapter)
    entanglement_service = EntanglementService(graph_adapter)

    # 3. Genesis Phase
    print("\n--- PHASE 1: GENESIS (DAG PIPELINE) ---")
    genesis = GenesisEngine(llm_adapter, graph_adapter)
    world_settings = genesis.run("Cyberpunk Noir city with high magic")
    print(f"\n[System] World Bible Generated: {world_settings.description}")

    # Index generated content
    vector_adapter.add_texts(
        texts=[world_settings.description, "The slums are dangerous.", "Corpo Plaza is safe."],
        metadatas=[{"source": "genesis"}, {}, {}]
    )

    # 4. Soul Forge Phase
    print("\n--- PHASE 2: SOUL FORGE (ENTANGLEMENT) ---")
    forge = SoulForge(llm_adapter, entanglement_service)
    player_char = forge.create_character(["I want to be a hacker", "I hate corps", "I grew up poor"])
    print(f"[System] Character Ready: {player_char.name} ({player_char.class_type}) @ {player_char.origin_location_id}")

    # 5. DM Runtime Phase
    print("\n--- PHASE 3: RUNTIME (INTERACTIVE) ---")
    print("Type 'exit' to quit.")

    # Injection of dependencies
    dm = DMRuntime(
        generator=llm_adapter,
        state_repo=state_adapter,
        vector_db=vector_adapter,
        context_assembler=context_service,
        rule_engine=rule_engine
    )

    dm.initialize_session(player_char)

    while True:
        try:
            user_input = input("\nPlayer > ")
            if user_input.lower() in ["exit", "quit"]:
                break

            if not user_input.strip():
                continue

            response = dm.game_loop_step(user_input)
            print(f"DM > {response}")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

    print("\nSession Terminated.")

if __name__ == "__main__":
    main()
