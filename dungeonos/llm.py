from typing import Any, Dict, Type, Optional, List
from pydantic import BaseModel
from dungeonos.interfaces import TextGenerator, ReasoningEngine
from dungeonos.models import LocationNode, NPC, EntityRelationship

class MockLLMAdapter(TextGenerator, ReasoningEngine):
    """
    Mock implementation acting as both Generator and Reasoner.
    Enhanced to simulate dynamic generation based on prompts for 'smooth' testing.
    """

    def generate_structured(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        # Simple heuristic based on model type to return valid mock data
        model_name = response_model.__name__
        prompt_lower = prompt.lower()

        if model_name == "WorldSettings":
            # Check for Tutorial/Doc context keywords
            description = "A standard fantasy world."
            if "tutorial" in prompt_lower or "documentation" in prompt_lower:
                description = "A simulated training environment constructed from documentation."

            return response_model(
                tech_level="Mixed",
                magic_rules="Systematic",
                tone_guidelines="Educational yet engaging.",
                description=description
            )

        elif model_name == "CartographerList":
            # Generate connected nodes
            loc1 = LocationNode(
                id="loc_1", name="Chapter 1: Basics", biome_type="Library",
                sensory_description="Walls lined with manuals.", connected_location_ids=["loc_2"],
                hidden_secrets=[]
            )
            loc2 = LocationNode(
                id="loc_2", name="Chapter 2: Advanced", biome_type="Lab",
                sensory_description="Whirring machines.", connected_location_ids=["loc_1", "loc_3"],
                hidden_secrets=[]
            )
            loc3 = LocationNode(
                id="loc_3", name="Final Exam", biome_type="Arena",
                sensory_description="A daunting stage.", connected_location_ids=["loc_2"],
                hidden_secrets=[]
            )
            return response_model(locations=[loc1, loc2, loc3])

        elif model_name == "NPCList":
            npc1 = NPC(
                id="npc_guide", name="The Instructor", role="Guide", stats={"INT": 18},
                voice_tone="Helpful", motivations=["Teaching"],
                relationships=[EntityRelationship(target_entity_id="npc_student", relationship_type="FRIEND", description="Mentor")]
            )
            npc2 = NPC(
                id="npc_student", name="Novice", role="Student", stats={"INT": 10},
                voice_tone="Curious", motivations=["Learning"],
                relationships=[]
            )
            return response_model(npcs=[npc1, npc2])

        elif model_name == "LocationNode":
             # Fallback if single node requested
             return response_model(
                id="loc_001", name="Single Node", biome_type="Void",
                sensory_description="Empty.", connected_location_ids=[], hidden_secrets=[]
            )

        elif model_name == "PlayerCharacter":
             return response_model(
                name="Vora",
                class_type="Hacker-Mage",
                origin_location_id="loc_1",
                enemy_faction_id="Corp_X",
                inventory=["Deck", "Pistol"],
                stats={"HP": 20, "INT": 18}
            )

        # Fallback for generic models
        return response_model()

    def generate_text(self, prompt: str) -> str:
        if "Summarize" in prompt:
             return "The party explored the area, encountered an NPC, and performed a check."
        # If the input contains "Mechanics Outcome", we should reflect that in the narration
        if "Mechanics Outcome" in prompt:
            # Simple simulation of narrating the outcome
            if "SUCCESS" in prompt:
                return f"[NARRATION] You successfully execute the action. {prompt[-50:]}"
            else:
                 return f"[NARRATION] You attempt the action but struggle. {prompt[-50:]}"
        return f"[NARRATION] The system responds to: {prompt[:30]}..."

    def determine_intent(self, user_input: str) -> str:
        user_input_lower = user_input.lower()
        if any(word in user_input_lower for word in ["attack", "roll", "check", "jump", "steal", "pick", "climb"]):
            return "MECHANICAL"
        if any(word in user_input_lower for word in ["who", "what is", "remind me", "history"]):
            return "META"
        return "NARRATIVE"

    def select_tool(self, user_input: str) -> Optional[Dict[str, Any]]:
        if "pick" in user_input.lower() or "lock" in user_input.lower():
            return {"tool": "execute_skill_check", "params": {"skill": "Dexterity (Sleight of Hand)", "dc": 15}}
        if "jump" in user_input.lower():
            return {"tool": "execute_skill_check", "params": {"skill": "Strength (Athletics)", "dc": 12}}
        return None
