from dungeonos.models import PlayerCharacter
from dungeonos.interfaces import TextGenerator, StateRepository, VectorDatabase
from dungeonos.retrieval import ContextAssembler
from dungeonos.rules import AdjudicationEngine
from dungeonos.prompts import RuntimePrompts

class DMRuntime:
    """
    Module 3: The DM Runtime (The Loop)
    Orchestrator pattern. Delegates specialized logic to services.
    """

    def __init__(self,
                 generator: TextGenerator,
                 state_repo: StateRepository,
                 vector_db: VectorDatabase,
                 context_assembler: ContextAssembler,
                 rule_engine: AdjudicationEngine):
        self.generator = generator
        self.state_repo = state_repo
        self.vector_db = vector_db
        self.context_assembler = context_assembler
        self.rule_engine = rule_engine

        self.active_player_id = None
        self.current_location_id = None
        self.turn_counter = 0
        self.turn_history = []  # Buffer for summarization

    def initialize_session(self, player: PlayerCharacter):
        self.active_player_id = player.name
        self.current_location_id = player.origin_location_id
        self.state_repo.register_player(self.active_player_id, player.stats, player.inventory)
        print(f"Session Initialized for {player.name} at {self.current_location_id}")

    def game_loop_step(self, user_input: str) -> str:
        # Step 0: Ambient Handling (Empty Input)
        if not user_input or not user_input.strip():
            # Treat as "Wait/Listen"
            # We skip standard mechanics and just do a narrative beat
            try:
                context = self.context_assembler.build_context(
                    self.active_player_id, self.current_location_id, "Wait and listen"
                )
            except:
                context = "Silence."

            prompt = RuntimePrompts.AMBIENT_SCENE.format(context=context)
            response = self.generator.generate_text(prompt)
            return response

        self.turn_counter += 1

        # Step 1: Intent Classification (via Rule Engine)
        intent = self.rule_engine.determine_intent(user_input)
        print(f"Detected Intent: {intent}")

        # Step 2: Context Retrieval (via ContextAssembler)
        try:
            context = self.context_assembler.build_context(
                self.active_player_id,
                self.current_location_id,
                user_input
            )
        except Exception as e:
            print(f"[Runtime] Error building context: {e}")
            context = "Context unavailable due to interference."

        # Step 3: Adjudication (via Rule Engine)
        result = None
        narrative_context = ""

        if intent == "MECHANICAL":
            # result is now AdjudicationResult
            result = self.rule_engine.adjudicate(user_input)
            narrative_context = result.narrative_outcome
            context += f"\n[System Result]: {narrative_context}"

            # Step 4: State Mutation (Structured)
            if result.state_updates:
                hp_change = result.state_updates.get("hp_change")
                if hp_change:
                     self.state_repo.update_player_hp(self.active_player_id, hp_change)
                     print(f"[Runtime] Applied HP Change: {hp_change}")

        # Step 5: Narration (via Generator)
        prompt = RuntimePrompts.NARRATE_SCENE.format(
            context=context,
            user_input=user_input,
            narrative_context=narrative_context
        )
        response = self.generator.generate_text(prompt)

        # Store turn for summarization
        self.turn_history.append(f"Player: {user_input}\nDM: {response}")

        # Summarize if needed
        if self._check_summarization():
            # Diegetic indicator (optional: append to response or just log)
            # To make it "smooth", we don't interrupt the player, but we might log it.
            print("[System] The Scribe records the recent events...")

        return response

    def _check_summarization(self) -> bool:
        if self.turn_counter > 0 and self.turn_counter % 10 == 0:
            print(f"*** SYSTEM: Running Summarizer Cron Job (Turn {self.turn_counter}) ***")

            # Use LLM to summarize the buffer
            history_text = "\n".join(self.turn_history)
            prompt = RuntimePrompts.SUMMARIZE_SESSION.format(history_text=history_text)
            summary = self.generator.generate_text(prompt)

            self.vector_db.add_texts([summary], [{"source": "session_summary", "turn": self.turn_counter}])
            self.turn_history = []  # Clear buffer after summarization
            return True
        return False
