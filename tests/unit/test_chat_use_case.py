from unittest.mock import MagicMock

from ai_cli.domain.entities.message import Message, Role
from ai_cli.domain.entities.tool_call import ToolCall
from ai_cli.domain.use_cases.chat import ChatUseCase


def test_chat_use_case_basic():
    provider = MagicMock()
    provider.chat.return_value = ("Hello, world!", None)
    repo = MagicMock()

    uc = ChatUseCase(provider=provider, repository=repo)
    conv = uc.execute(user_input="Hi")

    assert conv.messages[0].content == "Hi"
    assert conv.messages[1].content == "Hello, world!"
    assert conv.messages[1].role == Role.ASSISTANT
    repo.save.assert_called_once()


def test_chat_use_case_with_tools():
    provider = MagicMock()
    tc = ToolCall(id="tc1", name="read", arguments={"file_path": "x.txt"})
    provider.chat.return_value = ("", [tc])
    repo = MagicMock()

    uc = ChatUseCase(provider=provider, repository=repo)
    conv = uc.execute(user_input="Read x.txt", tools_schema=[{"type": "function", "function": {"name": "read"}}])

    assert provider.chat.call_args[1]["tools"] is not None


def test_chat_use_case_system_prompt():
    provider = MagicMock()
    provider.chat.return_value = ("OK", None)
    repo = MagicMock()

    uc = ChatUseCase(provider=provider, repository=repo, system_prompt="Be helpful")
    conv = uc.execute(user_input="Hi")

    assert conv.messages[0].role == Role.SYSTEM
    assert conv.messages[0].content == "Be helpful"


def test_chat_use_case_forwards_native_data():
    provider = MagicMock()
    tc = ToolCall(id="tc1", name="read", arguments={"file_path": "x.txt"}, native="gemini_content_object")
    provider.chat.return_value = ("", [tc])
    repo = MagicMock()

    uc = ChatUseCase(provider=provider, repository=repo)
    conv = uc.execute(user_input="read x.txt", tools_schema=[])

    tool_msg = conv.messages[1]
    assert tool_msg.role == Role.ASSISTANT
    assert tool_msg.tool_call_id == "tc1"
    assert tool_msg.metadata.get("_native") == "gemini_content_object"


def test_chat_use_case_no_native_without_data():
    provider = MagicMock()
    tc = ToolCall(id="tc1", name="read", arguments={"file_path": "x.txt"})
    provider.chat.return_value = ("", [tc])
    repo = MagicMock()

    uc = ChatUseCase(provider=provider, repository=repo)
    conv = uc.execute(user_input="read x.txt", tools_schema=[])

    tool_msg = conv.messages[1]
    assert "_native" not in tool_msg.metadata
