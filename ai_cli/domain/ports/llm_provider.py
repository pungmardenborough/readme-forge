from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..entities.message import Message
from ..entities.tool_call import ToolCall


class LLMProvider(ABC):
    @abstractmethod
    def chat(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> tuple[str, list[ToolCall] | None]:
        ...

    @abstractmethod
    def supports_tools(self) -> bool:
        ...
