from __future__ import annotations

import json
from typing import Any

from anthropic import Anthropic

from ...domain.entities.message import Message, Role
from ...domain.entities.tool_call import ToolCall
from ...domain.ports.llm_provider import LLMProvider


class AnthropicProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514", **kwargs: Any):
        self._client = Anthropic(api_key=api_key)
        self._model = model
        self._kwargs = kwargs

    def chat(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> tuple[str, list[ToolCall] | None]:
        system, converted = _split_system_messages(messages)
        anthropic_messages = [_to_anthropic_message(m) for m in converted]

        params: dict[str, Any] = {
            "model": self._model,
            "messages": anthropic_messages,
            "max_tokens": self._kwargs.get("max_tokens", 4096),
            **{k: v for k, v in kwargs.items() if k != "max_tokens"},
        }
        if system:
            params["system"] = system
        if tools:
            params["tools"] = tools

        response = self._client.messages.create(**params)

        text = ""
        tool_calls: list[ToolCall] | None = None
        for block in response.content:
            if block.type == "text":
                text += block.text
            elif block.type == "tool_use":
                if tool_calls is None:
                    tool_calls = []
                tool_calls.append(ToolCall(
                    id=block.id,
                    name=block.name,
                    arguments=block.input if isinstance(block.input, dict) else {},
                ))

        return text, tool_calls

    def supports_tools(self) -> bool:
        return True


def _split_system_messages(messages: list[Message]) -> tuple[str | None, list[Message]]:
    system_parts = [m.content for m in messages if m.role == Role.SYSTEM]
    system = "\n\n".join(system_parts) if system_parts else None
    rest = [m for m in messages if m.role != Role.SYSTEM]
    return system, rest


def _to_anthropic_message(message: Message) -> dict[str, Any]:
    if message.role == Role.USER:
        return {"role": "user", "content": message.content}
    if message.role == Role.TOOL:
        return {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": message.tool_call_id,
                    "content": message.content,
                }
            ],
        }
    if message.tool_call_id:
        try:
            args = json.loads(message.metadata.get("arguments", "{}"))
        except (json.JSONDecodeError, TypeError):
            args = {}
        return {
            "role": "assistant",
            "content": [
                {
                    "type": "tool_use",
                    "id": message.tool_call_id,
                    "name": message.tool_name or "",
                    "input": args,
                }
            ],
        }
    return {"role": "assistant", "content": message.content}
