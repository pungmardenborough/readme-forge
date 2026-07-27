from __future__ import annotations

from typing import Any

from ..entities.tool_call import ToolCall
from ..ports.tool import Tool


class ToolExecutionUseCase:
    def __init__(self, tools: dict[str, Tool]):
        self._tools = tools

    def execute(self, tool_call: ToolCall) -> str:
        tool = self._tools.get(tool_call.name)
        if not tool:
            return f"Error: unknown tool '{tool_call.name}'"
        try:
            return tool.execute(tool_call.arguments)
        except Exception as e:
            return f"Error executing {tool_call.name}: {e}"
