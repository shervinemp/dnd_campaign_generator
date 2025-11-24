from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Type
from pydantic import BaseModel

# --- LLM / AI Interfaces (ISP) ---

class TextGenerator(ABC):
    @abstractmethod
    def generate_text(self, prompt: str) -> str:
        pass

    @abstractmethod
    def generate_structured(self, prompt: str, response_model: Type[BaseModel]) -> BaseModel:
        pass

class ReasoningEngine(ABC):
    @abstractmethod
    def determine_intent(self, user_input: str) -> str:
        """Returns 'NARRATIVE', 'MECHANICAL', or 'META'."""
        pass

    @abstractmethod
    def select_tool(self, user_input: str) -> Optional[Dict[str, Any]]:
        """Analyzes input and returns a tool call definition or None."""
        pass

# --- Data Store Interfaces (DIP) ---

class KnowledgeGraph(ABC):
    @abstractmethod
    def add_node(self, node_id: str, label: str, data: Dict[str, Any]):
        pass

    @abstractmethod
    def add_edge(self, source_id: str, target_id: str, relation_type: str, data: Dict[str, Any]):
        pass

    @abstractmethod
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_neighbors(self, node_id: str) -> List[str]:
        pass

    @abstractmethod
    def get_edges(self, source: str, target: str) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def get_inbound_edges(self, target_id: str, relation_type: Optional[str] = None) -> List[tuple[str, str, Dict[str, Any]]]:
        """Needed for finding who is at a location (NPC -> LOCATED_AT -> Location)."""
        pass

    @abstractmethod
    def has_node(self, node_id: str) -> bool:
        pass

class StateRepository(ABC):
    @abstractmethod
    def get_global_flag(self, flag: str) -> bool:
        pass

    @abstractmethod
    def update_global_flag(self, flag: str, value: bool):
        pass

    @abstractmethod
    def register_player(self, player_id: str, stats: Dict[str, int], inventory: List[str]):
        pass

    @abstractmethod
    def update_player_hp(self, player_id: str, delta: int) -> Optional[int]:
        pass

class VectorDatabase(ABC):
    @abstractmethod
    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]]):
        pass

    @abstractmethod
    def search(self, query: str, k: int = 3, filter_metadata: Dict[str, Any] = None) -> List[str]:
        pass
