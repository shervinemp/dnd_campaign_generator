import random
from typing import Dict, Any, List
from dungeonos.models import PlayerCharacter
from dungeonos.graph import GraphManager
from dungeonos.state import StateManager
from dungeonos.vector import VectorStoreManager
from dungeonos.llm import LLMInterface
from dungeonos.tools import TOOL_REGISTRY

class DMRuntime:
    """
    Module 3: The DM Runtime (The Loop)
    Manage the live game with high coherence.
    """

    def __init__(self,
                 llm: LLMInterface,
                 graph_manager: GraphManager,
                 state_manager: StateManager,
                 vector_store: VectorStoreManager):
        self.llm = llm
        self.graph_manager = graph_manager
        self.state_manager = state_manager
        self.vector_store = vector_store
        self.active_player_id = None
        self.current_location_id = None
        self.turn_counter = 0

    def initialize_session(self, player: PlayerCharacter):
        self.active_player_id = player.name # using name as ID for simplicity
        self.current_location_id = player.origin_location_id
        self.state_manager.register_player(self.active_player_id, player.stats, player.inventory)
        # Add player to graph
        self.graph_manager.add_player(self.active_player_id, self.current_location_id)
        print(f"Session Initialized for {player.name} at {self.current_location_id}")

    def game_loop_step(self, user_input: str) -> str:
        self.turn_counter += 1
        self._check_summarization()

        # Step 1: Intent Classification (LLM Driven)
        intent = self.llm.determine_intent(user_input)
        print(f"Detected Intent: {intent}")

        # Step 2: GraphRAG Retrieval
        context = self._retrieve_context(user_input)

        # Step 3: The Adjudicator (Rule Engine)
        result = None
        if intent == "MECHANICAL":
            result = self._adjudicate(user_input)
            context += f"\n[Tool Result]: {result}"

        # Step 4: State Mutation (simplified)
        # In a real app, the Tool Result object would carry mutation instructions.
        # For this demo, we can assume result string might contain clues,
        # or we rely on the LLM to narrate it.
        # The 'damage' check is a bit naive, but we'll leave it or improve if tool data is available.
        # Since we switched to structured tool results, we can check data.
        # For now, let's just log it.

        # Step 5: The Narrator
        response = self.llm.generate_text(
            f"Context: {context}\nAction: {user_input}\nResult: {result}\nNarrate what happens."
        )
        return response

    def _retrieve_context(self, query: str) -> str:
        # Vector search
        vector_docs = self.vector_store.search(query)

        # Graph search (contextual)
        # Get current location info
        loc_node = self.graph_manager.get_node(self.current_location_id)
        loc_desc = loc_node['data']['sensory_description'] if loc_node else "Unknown location"

        # Get nearby NPCs (basic check)
        neighbors = self.graph_manager.get_neighbors(self.current_location_id)

        # GraphRAG Logic: Check relationships
        logic_context = self.graph_manager.get_relevant_logic(self.active_player_id, self.current_location_id)

        return f"Current Location: {loc_desc}. Nearby: {neighbors}. Relationships: {logic_context}. Lore: {vector_docs}"

    def _check_summarization(self):
        """
        The 'Summarizer' Cron Job: Every 10 turns, summarize.
        """
        if self.turn_counter > 0 and self.turn_counter % 10 == 0:
            print(f"*** SYSTEM: Running Summarizer Cron Job (Turn {self.turn_counter}) ***")
            summary = f"Summary of turns {self.turn_counter-9}-{self.turn_counter}"
            self.vector_store.add_texts([summary], [{"source": "session_summary", "turn": self.turn_counter}])

    def _adjudicate(self, user_input: str) -> str:
        """
        Uses the LLM to select a tool, then executes it via the Registry.
        """
        print("[Adjudicator] Determining necessary tools...")
        tool_call = self.llm.select_tool(user_input)

        if tool_call:
            tool_name = tool_call.get("tool")
            params = tool_call.get("params", {})
            print(f"[Adjudicator] Invoking Tool: {tool_name} with {params}")

            # Execute in Sandbox (Registry)
            result = TOOL_REGISTRY.execute_tool(tool_name, **params)

            if result.success:
                return result.output
            else:
                return f"Tool Execution Failed: {result.output}"
        else:
            return "No specific mechanic required. The DM decides."
