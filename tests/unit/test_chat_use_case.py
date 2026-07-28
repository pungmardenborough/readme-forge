from unittest.mock import MagicMock

from ai_cli.domain.entities.message import Role
from ai_cli.domain.entities.tool_call import ToolCall
from ai_cli.domain.use_cases.chat import ChatUseCase


def _mock_tool(name: str, result: str = "ok"):
    tool = MagicMock()
    tool.name = name
    tool.execute.return_value = result
    type(tool).name = property(lambda _: name)
    return tool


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
    uc.execute(
        user_input="Read x.txt",
        tools_schema=[{"type": "function", "function": {"name": "read"}}],
        tools={"read": _mock_tool("read")},
    )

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
    conv = uc.execute(user_input="read x.txt", tools_schema=[], tools={})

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
    conv = uc.execute(user_input="read x.txt", tools_schema=[], tools={})

    tool_msg = conv.messages[1]
    assert "_native" not in tool_msg.metadata


def test_chat_use_case_executes_tool():
    provider = MagicMock()
    tc = ToolCall(id="c1", name="mock_tool", arguments={"input": "test"})
    provider.chat.side_effect = [
        ("", [tc]),
        ("done", None),
    ]
    repo = MagicMock()
    mock = _mock_tool("mock_tool", "executed")

    uc = ChatUseCase(provider=provider, repository=repo)
    conv = uc.execute(user_input="run tool", tools_schema=[], tools={"mock_tool": mock})

    mock.execute.assert_called_once_with({"input": "test"})
    assert any(m.role == Role.TOOL for m in conv.messages)
    assert any("done" in m.content for m in conv.messages if m.role == Role.ASSISTANT)


def test_chat_use_case_unknown_tool():
    provider = MagicMock()
    tc = ToolCall(id="c1", name="nonexistent", arguments={})
    provider.chat.side_effect = [
        ("", [tc]),
        ("error noted", None),
    ]
    repo = MagicMock()

    uc = ChatUseCase(provider=provider, repository=repo)
    conv = uc.execute(user_input="do it", tools_schema=[], tools={})

    # Should include error message in TOOL result
    tool_msgs = [m for m in conv.messages if m.role == Role.TOOL]
    assert len(tool_msgs) == 1
    assert "unknown" in tool_msgs[0].content.lower()


def test_chat_use_case_max_depth():
    provider = MagicMock()
    tc = ToolCall(id="c1", name="mock_tool", arguments={})
    provider.chat.return_value = ("", [tc])
    repo = MagicMock()
    mock = _mock_tool("mock_tool", "ok")

    uc = ChatUseCase(provider=provider, repository=repo)
    uc.execute(user_input="loop", tools_schema=[], tools={"mock_tool": mock})

    assert provider.chat.call_count <= ChatUseCase.MAX_TOOL_DEPTH + 1
