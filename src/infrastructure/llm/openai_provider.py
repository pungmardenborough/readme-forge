from __future__ import annotations

from typing import Any

from openai import OpenAI

from ...domain.entities.message import Message, Role
from ...domain.entities.tool_call import ToolCall
from ...domain.ports.llm_provider import LLMProvider


class OpenAIProvider(LLMProvider):
    MODELS_WITHOUT_TOOLS = {"o1", "o1-mini", "o3-mini"}

    def __init__(self, api_key: str, model: str = "gpt-4o", **kwargs: Any):
        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._kwargs = kwargs

    def chat(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> tuple[str, list[ToolCall] | None]:
        openai_messages = [_to_openai_message(m) for m in messages]

        params: dict[str, Any] = {
            "model": self._model,
            "messages": openai_messages,
            **self._kwargs,
            **kwargs,
        }
        if tools and self.supports_tools():
            params["tools"] = tools

        response = self._client.chat.completions.create(**params)
        choice = response.choices[0]
        msg = choice.message

        tool_calls: list[ToolCall] | None = None
        if msg.tool_calls:
            tool_calls = [
                ToolCall(
                    id=tc.id,
                    name=tc.function.name,
                    arguments=tc.function.arguments,
                )
                for tc in msg.tool_calls
            ]

        return msg.content or "", tool_calls

    def supports_tools(self) -> bool:
        return self._model not in self.MODELS_WITHOUT_TOOLS


def _to_openai_message(message: Message) -> dict[str, Any]:
    role = message.role.value
    if role == "tool":
        return {
            "role": "tool",
            "content": message.content,
            "tool_call_id": message.tool_call_id,
        }
    return {
        "role": role,
        "content": message.content,
    }
