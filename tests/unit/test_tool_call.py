from ai_cli.domain.entities.tool_call import ToolCall


def test_tool_call_creation():
    tc = ToolCall(id="call_1", name="read", arguments={"file_path": "test.txt"})
    assert tc.id == "call_1"
    assert tc.name == "read"
    assert tc.arguments["file_path"] == "test.txt"


def test_tool_call_roundtrip():
    original = ToolCall(id="c1", name="bash", arguments={"command": "ls"})
    d = original.to_dict()
    restored = ToolCall.from_dict(d)
    assert restored.id == "c1"
    assert restored.name == "bash"
    assert restored.arguments["command"] == "ls"


def test_tool_call_native_default():
    tc = ToolCall(id="c1", name="test", arguments={})
    assert tc.native is None


def test_tool_call_native_not_serialized():
    tc = ToolCall(id="c1", name="test", arguments={}, native={"secret": "data"})
    d = tc.to_dict()
    assert "native" not in d
