from dungeonos.llm import MockLLM
from dungeonos.graph import GraphManager
from dungeonos.state import StateManager, WorldState
from dungeonos.vector import VectorStoreManager
from dungeonos.genesis import GenesisEngine
from dungeonos.soul_forge import SoulForge
from dungeonos.runtime import DMRuntime

def main():
    print("Initializing DungeonOS...")

    # 1. Setup Infrastructure
    llm = MockLLM()
    graph_manager = GraphManager()

    # Initial World State
    initial_state = WorldState(
        global_flags={"king_dead": False},
        chaos_level=10,
        current_date="2099-01-01"
    )
    state_manager = StateManager(initial_state)
    vector_store = VectorStoreManager()

    # 2. Genesis Phase
    print("\n--- PHASE 1: GENESIS (DAG PIPELINE) ---")
    genesis = GenesisEngine(llm, graph_manager)
    # The prompt initiates the pipeline
    world_settings = genesis.run("Cyberpunk Noir city with high magic")
    print(f"\n[System] World Bible Generated: {world_settings.description}")

    # Index generated content into Vector Store (Mock)
    vector_store.add_texts(
        texts=[world_settings.description, "The slums are dangerous.", "Corpo Plaza is safe."],
        metadatas=[{"source": "genesis"}, {}, {}]
    )

    # 3. Soul Forge Phase
    print("\n--- PHASE 2: SOUL FORGE (ENTANGLEMENT) ---")
    forge = SoulForge(llm, graph_manager)
    # This process would be interactive in a real app
    player_char = forge.create_character(["I want to be a hacker", "I hate corps", "I grew up poor"])
    print(f"[System] Character Ready: {player_char.name} ({player_char.class_type}) @ {player_char.origin_location_id}")

    # 4. DM Runtime Phase
    print("\n--- PHASE 3: RUNTIME (INTERACTIVE) ---")
    print("Type 'exit' to quit.")
    dm = DMRuntime(llm, graph_manager, state_manager, vector_store)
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
