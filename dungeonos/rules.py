from typing import Optional, Dict, Any
from pydantic import BaseModel
from dungeonos.interfaces import ReasoningEngine
from dungeonos.tools import TOOL_REGISTRY, ToolResult

class AdjudicationResult(BaseModel):
    narrative_outcome: str
    state_updates: Dict[str, Any] = {} # e.g. {"hp_change": -5}
    success: bool

class AdjudicationEngine:
    """
    Domain Service: Handles the 'Rule Logic' of the game.
    Process: Intent -> Tool Selection -> Execution -> Result.
    """

    def __init__(self, reasoner: ReasoningEngine):
        self.reasoner = reasoner

    def adjudicate(self, user_input: str) -> AdjudicationResult:
        """
        Determines the outcome of a mechanical action.
        """
        # 1. Tool Selection (LLM Decision)
        print("[Adjudicator] Determining necessary tools...")
        tool_call = self.reasoner.select_tool(user_input)

        if not tool_call:
            return AdjudicationResult(narrative_outcome="No specific rule invocation required.", success=True)

        # 2. Tool Execution (Sandbox)
        tool_name = tool_call.get("tool")
        params = tool_call.get("params", {})
        print(f"[Adjudicator] Invoking Tool: {tool_name} with {params}")

        try:
            result: ToolResult = TOOL_REGISTRY.execute_tool(tool_name, **params)
        except Exception as e:
            print(f"[Adjudicator] Error executing tool {tool_name}: {e}")
            return AdjudicationResult(
                narrative_outcome=f"The attempt fumbles due to an unforeseen cosmic error. (System Error: {e})",
                success=False,
                state_updates={"hp_change": 0}
            )

        # 3. Interpret Result into State Updates
        # In a real system, the tool result would contain explicit state diffs.
        # Here we infer from data or use a helper logic.
        updates = {}
        if not result.success:
            updates["hp_change"] = -2 # Generic penalty for failure in this mocked logic

        return AdjudicationResult(
            narrative_outcome=result.output,
            state_updates=updates,
            success=result.success
        )

    def determine_intent(self, user_input: str) -> str:
        return self.reasoner.determine_intent(user_input)
