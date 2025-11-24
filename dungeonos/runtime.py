from dungeonos.models import PlayerCharacter
from dungeonos.interfaces import TextGenerator, StateRepository, VectorDatabase
from dungeonos.retrieval import ContextAssembler
from dungeonos.rules import AdjudicationEngine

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

    def initialize_session(self, player: PlayerCharacter):
        self.active_player_id = player.name
        self.current_location_id = player.origin_location_id
        self.state_repo.register_player(self.active_player_id, player.stats, player.inventory)
        print(f"Session Initialized for {player.name} at {self.current_location_id}")

    def game_loop_step(self, user_input: str) -> str:
        self.turn_counter += 1
        self._check_summarization()

        # Step 1: Intent Classification (via Rule Engine)
        intent = self.rule_engine.determine_intent(user_input)
        print(f"Detected Intent: {intent}")

        # Step 2: Context Retrieval (via ContextAssembler)
        context = self.context_assembler.build_context(
            self.active_player_id,
            self.current_location_id,
            user_input
        )

        # Step 3: Adjudication (via Rule Engine)
        result = None
        if intent == "MECHANICAL":
            result = self.rule_engine.adjudicate(user_input)
            context += f"\n[System Result]: {result}"

        # Step 4: State Mutation
        # (Naive check remains here as 'Orchestrator' logic, or could be moved to a MutationService)
        if result and "passed" in str(result).lower():
             # Example: Success logic
             pass
        elif result and "failure" in str(result).lower():
             # Example: Failure logic
             self.state_repo.update_player_hp(self.active_player_id, -2)

        # Step 5: Narration (via Generator)
        response = self.generator.generate_text(
            f"Context: {context}\nAction: {user_input}\nMechanics: {result}\nNarrate what happens."
        )
        return response

    def _check_summarization(self):
        if self.turn_counter > 0 and self.turn_counter % 10 == 0:
            print(f"*** SYSTEM: Running Summarizer Cron Job (Turn {self.turn_counter}) ***")
            summary = f"Summary of turns {self.turn_counter-9}-{self.turn_counter}"
            self.vector_db.add_texts([summary], [{"source": "session_summary", "turn": self.turn_counter}])
