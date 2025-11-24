from typing import List
from dungeonos.models import PlayerCharacter
from dungeonos.interfaces import TextGenerator
from dungeonos.entanglement import EntanglementService

class SoulForge:
    """
    Module 2: The Soul Forge (Entangled Builder)
    Uses EntanglementService to strictly handle graph integration.
    """

    def __init__(self, generator: TextGenerator, entanglement_service: EntanglementService):
        self.generator = generator
        self.entanglement = entanglement_service

    def create_character(self, user_answers: List[str]) -> PlayerCharacter:
        # 1. Synthesis via LLM (Mocked)
        pc = PlayerCharacter(
            name="Cipher",
            class_type="Netrunner",
            origin_location_id="loc_slums",
            enemy_faction_id="Corp_X",
            inventory=["Deck", "Stun Gun"],
            stats={"HP": 10, "INT": 16}
        )

        # 2. Entanglement (Domain Logic)
        # Delegates the complex graph constraints to the specialized service.
        self.entanglement.entangle_character(pc)

        return pc
