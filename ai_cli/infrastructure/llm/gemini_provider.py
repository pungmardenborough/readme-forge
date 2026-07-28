from __future__ import annotations

from typing import Any

from google import genai
from google.genai import types as genai_types

from ...domain.entities.message import Message, Role
from ...domain.entities.tool_call import ToolCall
from ...domain.ports.llm_provider import LLMProvider


class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "gemini-2.5-flash", **kwargs: Any):
        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._kwargs = kwargs

    def chat(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> tuple[str, list[ToolCall] | None]:
        system_instruction = _get_system_instruction(messages)

        gemini_messages = []
        for m in messages:
            if m.role == Role.SYSTEM:
                continue
            native = m.metadata.get("_native")
            if native is not None:
                if isinstance(native, genai_types.Content):
                    gemini_messages.append(native)
                    continue
                if isinstance(native, genai_types.Part):
                    role = "model" if m.role == Role.ASSISTANT else "user"
                    content = genai_types.Content(role=role, parts=[native])
                    gemini_messages.append(content)
                    continue
            content = _to_gemini_message(m)
            if content is not None:
                m.metadata["_native"] = content
                gemini_messages.append(content)

        params: dict[str, Any] = {
            "model": self._model,
            "contents": gemini_messages,
            **self._kwargs,
            **kwargs,
        }
        if system_instruction:
            params["config"] = genai_types.GenerateContentConfig(
                system_instruction=system_instruction,
            )
        if tools:
            params.setdefault("config", genai_types.GenerateContentConfig())
            params["config"].tools = [_convert_tool(t) for t in tools]

        response = self._client.models.generate_content(**params)

        text = ""
        tool_calls: list[ToolCall] | None = None
        if response.candidates:
            candidate = response.candidates[0]
            if candidate.content and candidate.content.parts:
                for part in candidate.content.parts:
                    if part.text:
                        text += part.text
                    elif part.function_call:
                        if tool_calls is None:
                            tool_calls = []
                        fc = part.function_call
                        tool_calls.append(ToolCall(
                            id=fc.id or fc.name,
                            name=fc.name,
                            arguments=dict(fc.args.items()) if fc.args else {},
                            native=genai_types.Part(function_call=fc),
                        ))

        return text or "", tool_calls

    def supports_tools(self) -> bool:
        return True


def _get_system_instruction(messages: list[Message]) -> str | None:
    parts = [m.content for m in messages if m.role == Role.SYSTEM]
    return "\n\n".join(parts) if parts else None


def _to_gemini_message(message: Message) -> genai_types.Content | None:
    role_map = {
        Role.USER: "user",
        Role.ASSISTANT: "model",
        Role.TOOL: "function",
    }
    role = role_map.get(message.role)

    if role is None:
        return None

    if message.role == Role.TOOL:
        return genai_types.Content(
            role="function",
            parts=[
                genai_types.Part(
                    function_response=genai_types.FunctionResponse(
                        name=message.tool_name or "",
                        response={"result": message.content},
                    )
                )
            ],
        )
    return genai_types.Content(
        role=role,
        parts=[genai_types.Part(text=message.content)],
    )


def _convert_tool(tool: dict[str, Any]) -> genai_types.Tool:
    func = tool.get("function", {})
    params = func.get("parameters", {})
    properties = {}
    for name, schema in params.get("properties", {}).items():
        properties[name] = genai_types.Schema(
            type=_map_type(schema.get("type", "string")),
            description=schema.get("description", ""),
        )
    return genai_types.Tool(
        function_declarations=[
            genai_types.FunctionDeclaration(
                name=func.get("name", ""),
                description=func.get("description", ""),
                parameters=genai_types.Schema(
                    type=genai_types.Type.OBJECT,
                    properties=properties,
                    required=params.get("required", []),
                ),
            )
        ],
    )


def _map_type(t: str) -> genai_types.Type:
    mapping = {
        "string": genai_types.Type.STRING,
        "number": genai_types.Type.NUMBER,
        "integer": genai_types.Type.INTEGER,
        "boolean": genai_types.Type.BOOLEAN,
        "array": genai_types.Type.ARRAY,
        "object": genai_types.Type.OBJECT,
    }
    return mapping.get(t, genai_types.Type.STRING)
