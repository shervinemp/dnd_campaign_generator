from typing import Optional, Dict, Any
from dungeonos.interfaces import ReasoningEngine
from dungeonos.tools import TOOL_REGISTRY

class AdjudicationEngine:
    """
    Domain Service: Handles the 'Rule Logic' of the game.
    Process: Intent -> Tool Selection -> Execution -> Result.
    """

    def __init__(self, reasoner: ReasoningEngine):
        self.reasoner = reasoner

    def adjudicate(self, user_input: str) -> str:
        """
        Determines the outcome of a mechanical action.
        """
        # 1. Tool Selection (LLM Decision)
        print("[Adjudicator] Determining necessary tools...")
        tool_call = self.reasoner.select_tool(user_input)

        if not tool_call:
            return "No specific rule invocation required. The Narrator decides."

        # 2. Tool Execution (Sandbox)
        tool_name = tool_call.get("tool")
        params = tool_call.get("params", {})
        print(f"[Adjudicator] Invoking Tool: {tool_name} with {params}")

        result = TOOL_REGISTRY.execute_tool(tool_name, **params)

        if result.success:
            return result.output
        else:
            return f"Tool Execution Failed: {result.output}"

    def determine_intent(self, user_input: str) -> str:
        return self.reasoner.determine_intent(user_input)
