import os
from pathlib import Path

import pytest

from ai_cli.domain.entities.message import Message, Role
from ai_cli.infrastructure.config.settings import Settings
from ai_cli.infrastructure.llm.factory import create_provider

pytestmark = pytest.mark.integration


def _has_api_key(provider: str) -> bool:
    key_map = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY"}
    return bool(os.getenv(key_map.get(provider, "")))


@pytest.fixture
def openai_settings():
    return Settings.from_env()


@pytest.fixture
def anthropic_settings():
    s = Settings.from_env()
    s.provider = "anthropic"
    return s


@pytest.fixture
def gemini_settings():
    s = Settings.from_env()
    s.provider = "gemini"
    return s


class TestOpenAIProvider:
    @pytest.mark.skipif(not _has_api_key("openai"), reason="OPENAI_API_KEY not set")
    def test_chat(self, openai_settings):
        provider = create_provider(openai_settings)
        messages = [Message(role=Role.USER, content="Say hello in one word")]
        response, tool_calls = provider.chat(messages)
        assert response, "Expected non-empty response"
        assert tool_calls is None
        assert "hello" in response.lower() or "hi" in response.lower()

    @pytest.mark.skipif(not _has_api_key("openai"), reason="OPENAI_API_KEY not set")
    def test_tool_calling(self, openai_settings):
        provider = create_provider(openai_settings)
        messages = [Message(role=Role.USER, content="What is 2+2? Use the calculator tool.")]
        tools = [{
            "type": "function",
            "function": {
                "name": "calculator",
                "description": "Calculate a math expression",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {"type": "string", "description": "Math expression"}
                    },
                    "required": ["expression"],
                },
            },
        }]
        response, tool_calls = provider.chat(messages, tools=tools)
        # Model may or may not call the tool; either is acceptable
        assert response is not None


class TestAnthropicProvider:
    @pytest.mark.skipif(not _has_api_key("anthropic"), reason="ANTHROPIC_API_KEY not set")
    def test_chat(self, anthropic_settings):
        provider = create_provider(anthropic_settings)
        messages = [Message(role=Role.USER, content="Say hello in one word")]
        response, tool_calls = provider.chat(messages)
        assert response, "Expected non-empty response"
        assert "hello" in response.lower() or "hi" in response.lower()

    @pytest.mark.skipif(not _has_api_key("anthropic"), reason="ANTHROPIC_API_KEY not set")
    def test_tool_calling(self, anthropic_settings):
        provider = create_provider(anthropic_settings)
        messages = [Message(role=Role.USER, content="What is 2+2? Use the calculator tool.")]
        tools = [{
            "name": "calculator",
            "description": "Calculate a math expression",
            "input_schema": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Math expression"}
                },
                "required": ["expression"],
            },
        }]
        response, tool_calls = provider.chat(messages, tools=tools)
        assert response is not None


class TestGeminiProvider:
    @pytest.mark.skipif(not _has_api_key("gemini"), reason="GEMINI_API_KEY not set")
    def test_chat(self, gemini_settings):
        provider = create_provider(gemini_settings)
        messages = [Message(role=Role.USER, content="Say hello in one word")]
        response, tool_calls = provider.chat(messages)
        assert response, "Expected non-empty response"
        assert "hello" in response.lower() or "hi" in response.lower()

    @pytest.mark.skipif(not _has_api_key("gemini"), reason="GEMINI_API_KEY not set")
    def test_tool_calling(self, gemini_settings):
        provider = create_provider(gemini_settings)
        messages = [Message(role=Role.USER, content="What is 2+2? Use the calculator tool.")]
        tools = [{
            "function_declarations": [{
                "name": "calculator",
                "description": "Calculate a math expression",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "expression": {"type": "string", "description": "Math expression"}
                    },
                    "required": ["expression"],
                },
            }],
        }]
        response, tool_calls = provider.chat(messages, tools=tools)
        assert response is not None


class TestFullFlow:
    @pytest.mark.skipif(not _has_api_key("openai"), reason="OPENAI_API_KEY not set")
    def test_chat_with_tool_execution(self, openai_settings):
        from ai_cli.domain.use_cases.chat import ChatUseCase
        from ai_cli.domain.use_cases.tool_execution import ToolExecutionUseCase
        from ai_cli.infrastructure.persistence.history_store import JSONHistoryStore
        from ai_cli.interface.tools.read_file import ReadFileTool
        from ai_cli.interface.tools.bash import BashTool

        provider = create_provider(openai_settings)
        repo = JSONHistoryStore(history_dir=str(Path.cwd() / "chat_history"))
        tools = {"read": ReadFileTool(), "bash": BashTool()}

        chat_uc = ChatUseCase(provider=provider, repository=repo, system_prompt="You are a helpful assistant.")
        tool_uc = ToolExecutionUseCase(tools=tools)

        tools_schema = [{
            "type": "function",
            "function": {
                "name": "read",
                "description": "Read a file",
                "parameters": {
                    "type": "object",
                    "properties": {"file_path": {"type": "string"}},
                    "required": ["file_path"],
                },
            },
        }]

        conv = chat_uc.execute(
            user_input="Tell me what file 'requirements.txt' contains. Use the read tool.",
            tools_schema=tools_schema,
        )

        for msg in conv.messages:
            if msg.role == Role.ASSISTANT and msg.tool_call_id and msg.metadata.get("arguments"):
                from ai_cli.domain.entities.tool_call import ToolCall
                tc = ToolCall(id=msg.tool_call_id, name=msg.tool_name or "", arguments=msg.metadata["arguments"])
                result = tool_uc.execute(tc)
                conv.add_message(Message(role=Role.TOOL, content=result, tool_call_id=tc.id, tool_name=tc.name))

        if any(m.role == Role.TOOL for m in conv.messages):
            final_response, _ = provider.chat(messages=conv.messages, tools=tools_schema)
            assert final_response, "Expected final response after tool execution"
