from typing import List, Dict, Optional, Literal, Any
from pydantic import BaseModel, Field

class EntityRelationship(BaseModel):
    """Defines edges in the Knowledge Graph."""
    target_entity_id: str
    relationship_type: Literal["FRIEND", "ENEMY", "SIBLING", "EMPLOYEE", "KILLER_OF"]
    description: str = Field(..., description="Context of the relationship (e.g. 'Murdered his father')")

class LocationNode(BaseModel):
    """A physical node in the world graph."""
    id: str
    name: str
    biome_type: str
    sensory_description: str = Field(..., description="Sights, sounds, smells for the narrator.")
    connected_location_ids: List[str] = Field(..., description="Valid movement paths.")
    hidden_secrets: List[str] = Field(..., description="Info revealed only on high perception checks.")

class NPC(BaseModel):
    """Non-Player Character structure."""
    id: str
    name: str
    role: str
    stats: Dict[str, int] # e.g., {"STR": 14, "CHA": 18}
    voice_tone: str = Field(..., description="Instructions for the narrator style.")
    motivations: List[str]
    relationships: List[EntityRelationship]

class WorldState(BaseModel):
    """The global mutable state registry."""
    global_flags: Dict[str, bool] = Field(..., description="Boolean logic gates (e.g. 'king_dead': True)")
    chaos_level: int = Field(0, ge=0, le=100, description="Tracks narrative tension.")
    current_date: str

class PlayerCharacter(BaseModel):
    name: str
    class_type: str
    # The 'entanglements' are vital for the RAG system
    origin_location_id: str = Field(..., description="Must match a valid LocationNode ID.")
    enemy_faction_id: str = Field(..., description="Must match a valid Faction ID.")
    inventory: List[str]
    stats: Dict[str, int]

# Additional models inferred from TSD for Genesis Engine
class WorldSettings(BaseModel):
    """Output of The Architect."""
    tech_level: str
    magic_rules: str
    tone_guidelines: str
    description: str

class AdjudicationResult(BaseModel):
    """Result of a rule adjudication."""
    narrative_outcome: str
    state_updates: Dict[str, Any] = {} # e.g. {"hp_change": -5}
    success: bool
