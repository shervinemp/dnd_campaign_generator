from typing import Any, Dict, Callable
from pydantic import BaseModel, Field
import random

class ToolResult(BaseModel):
    success: bool
    output: str
    data: Dict[str, Any] = {}

class GameTool(BaseModel):
    name: str
    description: str
    parameters: Dict[str, Any]

    def execute(self, **kwargs) -> ToolResult:
        raise NotImplementedError

class SkillCheckTool(GameTool):
    name: str = "execute_skill_check"
    description: str = "Rolls a d20 against a Difficulty Class (DC)."
    parameters: Dict[str, Any] = {
        "properties": {
            "skill": {"type": "string"},
            "dc": {"type": "integer"},
            "bonus": {"type": "integer"}
        },
        "required": ["skill", "dc"]
    }

    def execute(self, skill: str, dc: int, bonus: int = 0) -> ToolResult:
        roll = random.randint(1, 20)
        total = roll + bonus
        success = total >= dc
        outcome = "SUCCESS" if success else "FAILURE"
        return ToolResult(
            success=success,
            output=f"[System] {skill} Check (DC {dc}): Rolled {roll} + {bonus} = {total}. Result: {outcome}",
            data={"roll": roll, "total": total, "passed": success}
        )

class Registry:
    def __init__(self):
        self.tools: Dict[str, GameTool] = {}
        self.register(SkillCheckTool())

    def register(self, tool: GameTool):
        self.tools[tool.name] = tool

    def execute_tool(self, tool_name: str, **kwargs) -> ToolResult:
        if tool_name not in self.tools:
            return ToolResult(success=False, output=f"Tool {tool_name} not found.")
        return self.tools[tool_name].execute(**kwargs)

# Global registry instance
TOOL_REGISTRY = Registry()
