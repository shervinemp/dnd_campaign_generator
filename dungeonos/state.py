from typing import Dict, Any, List, Optional
from dungeonos.models import WorldState
from dungeonos.interfaces import StateRepository

class InMemoryStateAdapter(StateRepository):
    """Manages the mutable state in memory."""

    def __init__(self, initial_world_state: WorldState):
        self.world_state = initial_world_state
        self.player_states: Dict[str, Dict[str, Any]] = {}

    def update_global_flag(self, flag: str, value: bool):
        self.world_state.global_flags[flag] = value

    def get_global_flag(self, flag: str) -> bool:
        return self.world_state.global_flags.get(flag, False)

    def register_player(self, player_id: str, stats: Dict[str, int], inventory: List[str]):
        self.player_states[player_id] = {
            "stats": stats,
            "inventory": inventory,
            "hp": stats.get("HP", 10), # Default if not present
            "max_hp": stats.get("HP", 10)
        }

    def update_player_hp(self, player_id: str, delta: int) -> Optional[int]:
        if player_id in self.player_states:
            current = self.player_states[player_id]["hp"]
            max_hp = self.player_states[player_id]["max_hp"]
            new_hp = max(0, min(max_hp, current + delta))
            self.player_states[player_id]["hp"] = new_hp
            return new_hp
        return None

    def get_player_state(self, player_id: str):
        return self.player_states.get(player_id)
