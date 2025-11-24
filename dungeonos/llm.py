from typing import Any, Dict, Type, Optional
from pydantic import BaseModel
import json

class LLMInterface:
    """Interface for LLM calls."""

    def generate_structured(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        """Generates a structured response matching the Pydantic model."""
        raise NotImplementedError

    def generate_text(self, prompt: str) -> str:
        """Generates raw text."""
        raise NotImplementedError

class MockLLM(LLMInterface):
    """Mock implementation for testing/demo without API keys."""

    def generate_structured(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        # Simple heuristic based on model type to return valid mock data
        model_name = response_model.__name__

        if model_name == "WorldSettings":
            return response_model(
                tech_level="Cyberpunk",
                magic_rules="High Magic, tech-integrated spells.",
                tone_guidelines="Noir, Gritty, Neon-soaked despair.",
                description="A world where corporations allow dragons to serve on boards."
            )
        elif model_name == "LocationNode":
            # This is tricky because usually we return a LIST of locations or iterate.
            # The Genesis engine might expect a list.
            # For this mock, we'll just return one generic node if asked for one.
            return response_model(
                id="loc_001",
                name="Neon Market",
                biome_type="Urban",
                sensory_description="Smell of ozone and fried noodles.",
                connected_location_ids=[],
                hidden_secrets=["The vendor sells illegal chips."]
            )
        elif model_name == "NPC":
            return response_model(
                id="npc_001",
                name="Jax",
                role="Fixer",
                stats={"CHA": 16, "INT": 14},
                voice_tone="Raspy, quick-witted.",
                motivations=["Money", "Survival"],
                relationships=[]
            )
        elif model_name == "PlayerCharacter":
             return response_model(
                name="Vora",
                class_type="Hacker-Mage",
                origin_location_id="loc_001",
                enemy_faction_id="Corp_X",
                inventory=["Deck", "Pistol"],
                stats={"HP": 20, "INT": 18}
            )

        # Fallback: try to construct with defaults if possible (will likely fail for complex models)
        return response_model()

    def generate_text(self, prompt: str) -> str:
        # Improved mock response for demo clarity
        return f"[MOCK NARRATION] Based on the context provided, the system generates a description. (Prompt: {prompt[:50]}...)"

    def determine_intent(self, user_input: str) -> str:
        # Improved heuristic for mock intent
        user_input_lower = user_input.lower()
        if any(word in user_input_lower for word in ["attack", "roll", "check", "jump", "steal", "pick", "climb"]):
            return "MECHANICAL"
        if any(word in user_input_lower for word in ["who", "what is", "remind me", "history"]):
            return "META"
        return "NARRATIVE"

    def select_tool(self, user_input: str) -> Optional[Dict[str, Any]]:
        # Mock logic to select a tool
        if "pick" in user_input.lower() or "lock" in user_input.lower():
            return {"tool": "execute_skill_check", "params": {"skill": "Dexterity (Sleight of Hand)", "dc": 15}}
        if "jump" in user_input.lower():
            return {"tool": "execute_skill_check", "params": {"skill": "Strength (Athletics)", "dc": 12}}
        return None
